# OAuth Demo #1: A Simple web application for Humans

This is a demo application, showing how to use OAuth and OIDC in a web service
that would be accessed by a human, using a web browser.

The demo shows:

* How to register an OAuth Client / OIDC Relying Party using Stanford Login's
  SPDB.

* How to use OAuth to authenticate the user with Stanford Login, using the
  OAuth Authorization Code flow.

* How to extract the user's information from a combination of the OIDC ID Token
  and the OIDC Userinfo endpoint.

Authlib handles all of the verification checks.  Comments throughout the code
talk about the checks that Authlib is doing for us.

# Requirements

To use this demo, you will need the following:

* Python 3.12 or later

* Flask 2.3.x, which will act as our web application middleware.  We will also
  use Flask's basic web server (good for development use only!).

* Authlib 1.3.x, which will handle most of the OAuth/OIDC work for us.

* Requests, used to fetch Stanford Login's OIDC configuration

* OAuth credentials from the SPDB

To get your OAuth credentials, go to [the SPDB](https://spdb.stanford.edu), go
to "Manage OpenID RP Configurations", select "Add new RP configuration", and
configure as follows:

* **Client Nickname**: This can be whatever you want.

* **Application Type**: Select `native`

* **Subject Type**: Select `pairwise`

* **Token Endpoint Auth**: Select `client_secret_basic`

* **Grant Type**: Un-check `refresh_token`

* **Scopes**: Select `profile`, `email`, and `eduperson_entitlement`

* **Disable**: Leave un-checked

* **Login URL**: Leave blank

* **Information URL**: Leave blank

* **Privacy Statement URL**: Leave blank

* **Redirect URIs**: Add the URI `http://localhost:5000/auth`
  NOTE: On macOS, the operating system uses port 5000 for something, so you
  might need to pick a different port.

* **Contact Email**: Enter a mailing list email

* **Owning Workgroup(s)**: Enter at least one workgroup

* **Description**: Leave this blank

* **Disbale PKCE?**: Leave un-checked

* **Send these workgroup(s)**: Enter at least one workgroup

Once you submit the form, it will give you your Client ID.  Make a note of it.

When you actually create the configuration file, you should also grab the
Client Secret from the SPDB:  Use the "Create Client Secret" button to generate
a new secret.  **WARNING:** Generating a client secret will disable all
previously-generated secrets for this client.

# Installation

Start with a checkout or download of this branch.

Use these two commands to create a venv, upgrade pip, and then install
dependencies.  Run the commands from inside the Git working directory.

```
python3.12 -m venv --upgrade-deps .
./bin/pip install .
```

(The above command assumes Python 3.12; your Python command may be different.)

If you have not already done so, go to [the SPDB](https://spdb.stanford.edu)
and create your OpenID RP configuration, using the guidance from the previous
section.  Make a note of your Client ID and Client Secret.

Generate 32 bytes (256 bits) of randomness.  This randomness will be used as
Flask's secret key: When the app writes to the Flask session, that data are
encrypted and stored in a browser cookie.  If you have the `openssl` command,
running `openssl rand -base64 32` will get you the random data you need.

In the Git checkout, create the file `.env` and put in three environment
variables:

* `FLASK_SECRET_KEY`: This will be the 32 bytes of randomness you generated.

* `FLASK_STANFORD_CLIENT_ID`: This will be the OAuth Client ID from the SPDB.

* `FLASK_STANFORD_CLIENT_SECRET`: This will be the OAuth Client Secret from the
  SPDB.

Here is an example `.env` file:

```
FLASK_SECRET_KEY="d5VVVIVfx2fchGkMceFhePwYnv59TE84Itp6ll61NhE="
FLASK_STANFORD_CLIENT_ID="n-5192b4e5a469bf"
FLASK_STANFORD_CLIENT_SECRET="MPHbdnrJdqNmLEbDWAFB/czxf2g1qxl6ai6akwnz/pE"
```

(The example Client ID and Client Secret are not real.)

The application has now been installed and is ready to use.

# Running

This assumes you have installed and configured everything as described above.

There are three commands you will use.  All three are in the venv's `bin`
directory

* `bin/dotenv` loads the `.env` entries into your environment

* `bin/demo` runs Flask

So, to run the demo, `cd` into the venv directory and run the command
`./bin/dotenv run ./bin/demo`.  If the command works, you should see output
like this:

```
 * Serving Flask app 'oauth_demo1'
 * Debug mode: off
WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on http://localhost:5000
Press CTRL+C to quit
```

If you want to run the server on a different port, set the `FLASK_SERVER_NAME`
environment variable to the host & port you want to use.  For example,
`localhost:5001`.

Browsing to [http://localhost:5000](http://localhost:5000) (or
[http://localhost:5001](http://localhost:5001), etc.) should take you to the
"Hello!" message, and prompt you to log in.

Clicking "Please log in" should take you to Stanford Login.  *If you get an
"Internal Server Error"*, the most likely cause is you did not set the
`FLASK_SECRET_KEY` environment variable correctly.  *If you get an error from
Stanford Login*, you either did not set the `FLASK_STANFORD_CLIENT_ID`
environment variable correctly, or your entry in the SPBD is incorrect.

Remember, *changes in the SPDB take up to 15 minutes to be picked up by
Stanford Login*.

Once you finish logging in, you should be sent back to the main page, which
should say "Welcome".  *If you get an error at this point*, you likely did not
set the `FLASK_STANFORD_CLIENT_SECRET` environment variable correctly.

To stop the server, look at the top of the server messages, and follow the
stated instructions.  For example, in the above example output, you would stop
the server by holding the `Control` key and pressing `C`.

# Uninstalling

Since everything is installed into the Git working directory, you could
'uninstall' the demo by just deleting the entire Git working directory.

If you just want to uninstall the venv, delete these files/directories:

* `bin`

* `build`

* `include`

* `lib`

* `oauth_demo1.egg-info`

* `pyvenv.cfg`

(If some of the above files/directories are missing, that's OK.)

# Copyright/License

The contents of this branch are © 2024 The Board of Trustees of the Leland
Stanford Junior University.

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License along with
this program.  If not, see
[https://www.gnu.org/licenses/](https://www.gnu.org/licenses/).
