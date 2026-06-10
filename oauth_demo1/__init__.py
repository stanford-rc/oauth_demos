# vim: ts=4 sw=4 noet

# This is a demo application, showing how to use OAuth and OIDC in a web
# service that would be accessed by a human, using a web browser.
#
# © 2024 The Board of Trustees of the Leland Stanford Junior University.
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License along with
# this program.  If not, see https://www.gnu.org/licenses/.


# Start with stdlib imports
import datetime
import secrets

# Then, third-party imports
import authlib.integrations.flask_client # type: ignore
import flask
from flask import g, redirect, render_template, request, session, url_for
from werkzeug.wrappers import Response

# First, set up Flask (the web server & webapp middleware) and Authlib (which
# does almost all of the OAuth/OIDC work for us).

# Create our Flask app, and load configuration from environment variables
# (which were loaded into the environment thanks to python-dotenv and the
# `dotenv` command).
# `flask.config.from_prefixed_env()` looks for environment variables with the
# prefix `FLASK_`.  It then strips that prefix before loading them into the
# configuration.
app = flask.Flask(__name__)
app.config.from_prefixed_env()

# Attach Authlib to the Flask app, and register Stanford Login as a provider.
# The provider configuration is pulled via OIDC Discovery.
# We do need to tell Authlib what scopes we want:
# * openid: We will be using OIDC, and want an ID Token.
# * profile: We want info like the user's name and username (SUNetID)
# * email: We want the user's email
# * eduperson_entitlement: Within Stanford Login, this means we want the user's
#   workgroup memberships (though the list is limited to the workgroups we list
#   in our SPDB entry).
# We also need to tell Authlib to use PKCE.
# 
# NOTE: As we chose the name "stanford", and are using the Flask integration,
# Authlib looks for the Client ID and Client Secret by looking in Flask's
# configuration for the entries `STANFORD_CLIENT_ID` and
# `STANFORD_CLIENT_SECRET`.  But since we used
# `flask.config.from_prefixed_env()`, the actual environment-variable names are
# `FLASK_STANFORD_CLIENT_ID` and `FLASK_STANFORD_CLIENT_SECRET`.
app_oauth = authlib.integrations.flask_client.OAuth(app)
app_oauth.register(
	name="stanford",
	server_metadata_url='https://login.stanford.edu/.well-known/openid-configuration',
	client_kwargs={
		'scope': 'openid profile email eduperson_entitlement',
		'code_challenge_method': 'S256',
	},
)

# Next, tell Flask to do some work on every incoming request, before it routes
# the request for normal handling.

@app.before_request
def check_logged_in() -> None:
	'''Check if the user is logged in.

	If the user is logged in, copy some info from the session into g.
	'''

	# Flask provides `g` as a "global variable for this specific request".
	# Each new request from the web browser has its own `g`.  It's a good place
	# to store per-request variables.

	# Flask ties the contents of `session` to a cookie stored on the user's
	# browser.  To us, it acts like a Python dict.
	# The cookie contents are encrypted with the Flask secret key.
	# If the user has no cookie, or it doesn't decrypt properly, the session
	# will be empty.

	# First, set the variables as if the user is not logged in
	g.is_logged_in = False
	g.name = None
	g.email = None
	g.sunetid = None

	# Next, check if we have an expiration time in the session.
	# If not, end now.
	# NOTE: Remember, if the user has no session cookie (or an invalid one),
	# the `session` dict will be empty.
	if 'user_expires' not in session:
		return

	# Next, convert the epoch time (from the session) into a datetime
	# Has our current time passed the expiration time?
	user_expires_datetime = datetime.datetime.fromtimestamp(
		session['user_expires'],
		datetime.timezone.utc,
	)
	now_datetime = datetime.datetime.now(datetime.timezone.utc)
	if now_datetime > user_expires_datetime:
		# The login has expired.
		# Before we return, clear the session.
		session.clear()
		return

	# We have a logged-in user!

	# Check that all the session information is present.
	# If something is missing, clear the session and act as if the user is not
	# logged in.
	if (
		   ('name' not in session)
		or ('email' not in session)
		or ('sunetid' not in session)
	):
		session.clear()
		return

	# Copy info from session to `g`.
	g.name = session['name']
	g.email = session['email']
	g.sunetid = session['sunetid']
	g.is_logged_in = True
	return

# Finally, set up Flask routes for all of the URL paths that we will be
# handling.  We'll use separate routes for GET and POST.

@app.get('/')
def page_index() -> str:
	'''Show the main page
	'''

	# We do not do anything in code if the user is—or is not—logged in.
	# Instead, that is handled in the template!
	return render_template('index.html')

@app.get('/login')
def page_login_redirect() -> Response:
	'''Handle the start of the login process.

	This is really just sending the user over to the OAuth Authroization
	Server.
	'''

	# Where should the Authorization Server send the user, to finish the login?
	# `url_for` is given a Python function name, and normally returns a
	# relative URL.  But setting `_external=True` tells Flask to give us a full
	# (http://…) URL.
	# NOTE: This URL must have been registered in the SPDB as a Redirect URI.
	redirect_uri = url_for('page_login_process', _external=True)

	# With one call, Authlib going to do a lot.
	# * Generate a random nonce to use as the OAuth Authorization Flow's state.
	# * Generate a second nonce to use as the OIDC nonce.
	# * Generate a third nonce to use for PKCE.
	# * Store those nonces into the Flask session, which sends it to the user's
	#   browser via Flask's `session` cookie.
	# * Hash the PKCE nonce.
	# * Grab the Authorization Endpoint URL from Stanford Login's
	#   server metadata.
	# * Build a redirect URL, using the Authorization Endpoint URL, the state,
	#   and the hashed PKCE nonce.
	# * Redirect the user.
	return app_oauth.stanford.authorize_redirect(redirect_uri)

    # Why three different nonces?  To understand why, read
	# https://auth0.com/blog/demystifying-oauth-security-state-vs-nonce-vs-pkce/

@app.get('/auth')
def page_login_process() -> Response:
	'''Handle the end of the login process.

	The user gets sent here via the Authorization Server.
	We are given the Authorization Code (`code`) and our state (`state`) via
	the query string.
	'''

	# With one call, Authlib is doing a lot:
	# * Pull the state from the Flask session.
	# * Check that the state from the Flask session matches the state from the
	#   query string.
	# * Grab the Token Endpoint URL from Stanford Login's server metadata.
	# * Pull the PKCE code from the Flask session.
	# * Call out to the Token Endpoint, exchanging the authorization code and
	#   PKCE code for both an OAuth Access Token and an OIDC ID Token.
	# NOTE: In real uses, you should check that `token` is not None, and that
	# no exceptions are thrown.
	token = app_oauth.stanford.authorize_access_token()

	# `token` is a dict, containing the following keys:
	# * access_token: The OAuth Access Token.
	# * expires_at: The epoch time at which the Access Token expires.
	# * expires_in: The number of seconds, from the time the Access Token was
	#   issued, before it expires.
	# * scope: The list of scopes attached to the Access Token.
	# * token_type: How this token should be used.  "Bearer" means to pass the
	#   token as a Bearer token in an HTTP request header.
	# * id_token: The encoded OIDC ID Token, in a digitally-signed form.
	#   The signing key is contained in Stanford Login's server metadata.

	# After verifying the ID Token's signature and decoding it, Authlib does
	# the following checks:
	# * The nonce (the `nonce` claim) matches the OIDC nonce that Authlib
	#   generated inside `page_login_redirect()`.
	# * The issuer (the `iss` claim) matches the issuer from the
	#   OIDC Metadata.
	# * The audience (the `aud` claim) contains our OAuth Client ID.
	# * The Access Token hash (the `at_hash` claim) is correct for the Access
	#   Token.
	# * The current time is later than the "Issued At" (`iat`) claim, and
	#   earlier than the "Expires At" (`exp`) claim.
	# If any of those checks fail, `token['userinfo']` will be missing or an
	# exception will be raised.

	# Authlib creates `token['userinfo']` as a dict, with one key per OIDC
	# claim.  Here are some claims to expect:
	# * iss: The URL of the Authorization Server.
	# * sub: A unique ID for the authenticating user.  Since we chose "subject
	#   type 'pairwise'" with the SPDB, this user's unique ID is unique to us;
	#   other OAuth clients will see a different unique ID for the same user.
	# * aud: The OAuth Client IDs that are allowed to rely on this ID Token.
	#   In this case, it should only contain our OAuth Client ID.
	# * auth_time: An epoch time, showing when the user last authenticated.
	# * iat: The epoch time at which the ID Token was issued.
	# * exp: The epoch time at which the ID Token expires.  This is often time
	#   when the Access Token expires.
	# * at_hash: A hash of the Access Token.  Used to 'bind' the ID Token and
	#   Access Token.
	# Other keys (claims) might be included, depending on what the Authorization
	# Server included in the ID Token.

	# Since we now have an Access Token, we can have Authlib call
	# out to the OIDC Userinfo endpoint, to get the information about the
	# logged-in user.  Some Identity Providers put all the information in the
	# ID Token, but that is not a requirement.  Stanford Login requires that
	# you call the Userinfo endpoint to get information about the user.
	# The Userinfo Endpoint URL comes from Stanford Login's server metadata.
	userinfo = app_oauth.stanford.userinfo()

	# Now store some of this info into the Flask session:
	# * Store the expiration time.  Look at the expiration time from the access
	#   token and the expiration time from the ID Token, and use the one that
	#   expires first.
	# * The user's name, email, SUNetID, and workgroup memberships.
	session['user_expires'] = min(
		token['expires_at'],
		token['userinfo']['exp'],
	)
	session['name'] = userinfo['name']
	session['workgroups'] = userinfo['eduPersonEntitlement']
	session['email'] = userinfo['email']
	session['sunetid'] = userinfo['preferred_username']

	# We do not store the access token, because Authlib stored that into the
	# session on its own.
	# NOTE: Since Authlib is also storing stuff in the session, we should be
	# careful about doing a `session.clear()`.

	# Now send the user back to the main page
	return redirect(url_for('page_index'))

@app.get('/logout')
def page_logout() -> Response:
	'''Log out the user.

	We do this by clearing the user's Flask session, which removes both our
	data and Authlib's data.
	'''

	# If the user is not logged in, there is nothing to do.
	if not g.is_logged_in:
		return redirect(url_for('page_index'))

	# Unfortunately, Authlib's Flask integration does not support token
	# revocation.  If it did, we could tell the Authorization Server that we
	# will no longer be using the token.

	# Finally, clear the session and send the user back to the main page
	session.clear()
	return redirect(url_for('page_index'))

@app.get('/add')
def page_add_get() -> str | Response:
	'''Handle GET requests to the "Add a number" page.

	This is for when the user has not submitted the form.  It requires that the
	user be logged in.
	'''

	# If the user is not logged in, send them to the login page
	if not g.is_logged_in:
		return redirect(url_for('page_login_redirect'))

	# If the user is doing an HTTP GET, then we do not have any additions to
	# do.  So, just show the page.
	# We use one page for both asking the user for inputs and showing the
	# result.  Passing `showing_result=False` tells the form what's going on.
	return render_template(
		'add.html',
		showing_result=False,
	)

@app.post('/add')
def page_add_post() -> str | Response:
	'''Handle POST requests to the "Add a number" page.

	This validates the form inputs, does the addition, and prints the result.
	If the user provided bad inputs, tell them.

	It requires that the user be logged in.
	'''

	# If the user is not logged in, send them to the login page
	if not g.is_logged_in:
		return redirect(url_for('page_login_redirect'))

	# Variables a and b will be sent pack to the template, to pre-fill the form
	# fields.  Variable c will be the result of the addition, or `None` if the
	# inputs could not be parsed.
	a: int | str = request.form['a']
	b: int | str = request.form['b']
	c: int | None = None

	# Check the inputs and do the addition
	# If the inputs cannot be parsed as integers, set the result to None to
	# mark that we had a problem.
	try:
		a = int(a)
		b = int(b)
		c = a + b
	except ValueError:
		# Nothing to do here; a, b, and c were already set.
		pass

	# Show the form with the results!
	return render_template(
		'add.html',
		showing_result=True,
		a=a,
		b=b,
		c=c
	)

# Now, let's handle running Flask.

def main() -> None:
	'''Called by the `demo` console-script.

	Although Flask has it's own `flask` command, the end user would have had to
	run it as `flask --app oauth_demo1 run --host localhost`.  This is simpler.
	'''

	# Run Flask with the hostname `localhost`.  No need to specify port 5000;
	# that's Flask's default.  If you want to override the hostname & port, set
	# the `FLASK_SERVER_NAME` environment variable.
	app.run(
		host='localhost',
	)
