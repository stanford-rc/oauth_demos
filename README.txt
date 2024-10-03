This is a repo containing four demos of doing OAuth 2.0 / OIDC.

The first demo implements a basic web service, something that a user would
access through a web browser.  It represents the most basic use case for
OAuth/OIDC:   This web service only cares about finding out some information
about the person logging in.  The demo does not care about the details of the
user logging in, but it could (for example, it could restrict access based on
workgroup membership).  Even though the demo is being run on your computer,
this is something that could be deployed to a web server.

This demo can be found in the branch `oauth-demo1`.

Demo 1 acts as an OAuth confidential client and an OIDC Relying Party.
Stanford Login is acting as the OIDC OpenID Provider: It's the Authorization
Server and the Resource Server (the 'resource' it's serving is information
about the Human).  The user uses Stanford Login to log in to the OAuth client
(the web service).

The second demo implements a client-side program, something the user would
download and run on their computer.  The program uses Globus Transfer to access
a collection of files, asks the user to select a file, and then downloads it.

This demo can be found in the branch `oauth-demo2`.

Demo 2 acts as an OAuth native client.  Globus Transfer is acting as a Resource
Server.  Globus Auth is acting as the Authorization Server.

The contents of this repository are © 2024 The Board of Trustees of the Leland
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

