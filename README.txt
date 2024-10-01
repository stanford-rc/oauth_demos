This is a repo containing three demos of doing OAuth 2.0 / OIDC.

The first demo shows the most basic use case for OAuth/OIDC: The demo
implements a web service meant for Humans.  It can be found in the branch
`oauth-demo1`.

Demo 1 acts as an OAuth client and an OIDC Relying Party.  Stanford Login is
acting as the OIDC OpenID Provider: It's the Authorization Server and the
Resource Server (the 'resource' it's serving is information about the Human).
The user uses Stanford Login to log in to the OAuth client (the web service).

Demo 2 and Demo 3 are forthcoming.
