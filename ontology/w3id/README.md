# Request for the namespaces `nachlass` and `grounds` at w3id.org

The two folders hold the redirect files for `ids/nachlass/` and `ids/grounds/` in [perma-id/w3id.org](https://github.com/perma-id/w3id.org). The operator files the request. Until it is merged, neither namespace resolves.

`https://w3id.org/nachlass` and `https://w3id.org/grounds` answer with the documentation page, and with the Turtle file when a client asks for `text/turtle`. A version IRI leads to the current file, because older versions are not published as files of their own.

On 2026-12-28 both names were free, the four target addresses answered with the right media type, and the checker of w3id.org reported no problem for the two folders. The rules were tried against sample requests by script, not on an Apache server.

## Filing the request

1. Fork `perma-id/w3id.org` on GitHub.
2. In the fork, choose Add file, Create new file, enter the path `ids/nachlass/.htaccess` and paste the content of [nachlass/.htaccess](nachlass/.htaccess). Do the same for `ids/grounds/.htaccess` with [grounds/.htaccess](grounds/.htaccess).
3. Open the pull request with the title and text below.

Title: `nachlass, grounds: add redirects for two ontologies`

Text:

> This adds `/nachlass/` and `/grounds/`, the namespaces of two published OWL ontologies, both under CC BY 4.0.
>
> - `nachlass` is the Nachlass Ontology, an extension of Records in Contexts (RiC-O) for literary and personal archives.
> - `grounds` is an assertion vocabulary on W3C PROV-O for the evidence, state and review of statements. The Nachlass Ontology refers to it, and it applies to statements about any resource.
>
> Both IRIs redirect with 303 to the Turtle file or to the HTML documentation. The targets are live. Both directories hold only an `.htaccess`, and I maintain both.
>
> - [x] Please squash my commits when merging.

w3id.org asks projects to claim one top-level directory. If the maintainers decline `grounds` for this reason or because the word is generic, the namespace has to change before anyone else uses it. `https://w3id.org/nachlass/grounds#` would then be the nearest choice.
