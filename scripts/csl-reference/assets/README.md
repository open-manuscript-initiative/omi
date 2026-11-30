# CSL reference assets

These are unmodified upstream CSL files, distributed under Creative Commons
Attribution-ShareAlike 3.0 (https://creativecommons.org/licenses/by-sa/3.0/).
The original contributor/author and rights metadata are retained in each file.
They are test/reference assets only, not a normative OMI specification or the
website's runtime dependencies.

| File | Upstream project | Git blob SHA |
|---|---|---|
| apa.csl | https://github.com/citation-style-language/styles | d663d1e1b728c5fbc70dea233e1c0d09121e8909 |
| chicago-author-date.csl | https://github.com/citation-style-language/styles | 78652be4c1a2b5d7c47d5b74ffb7dcd94a67ed30 |
| modern-language-association.csl | https://github.com/citation-style-language/styles | 233c13d8a6964849cb07803b857a564bfa331674 |
| chicago-notes-bibliography.csl | https://github.com/citation-style-language/styles | af4289099035133f51975bf133f235e85daf0eef |
| locales-en-US.xml | https://github.com/citation-style-language/locales | 0d74676be4376660f43f2fdb4bf7cade9cf15fe6 |
| locales-hu-HU.xml | https://github.com/citation-style-language/locales | 599f7206df060256c9409f9d60e4d038f559b7ab |
| locales-de-DE.xml | https://github.com/citation-style-language/locales | 87ec7f698f0137f69f08ce2005cff8baef2d7933 |

The separately installed citeproc npm package (2.4.63) is distributed under
CPAL-1.0 OR AGPL-1.0 according to upstream package metadata. Its license is
independent of these style assets and OMI's own source. No processor source
is vendored here. The lockfile uses the published package integrity; the
entry is also recorded by the upstream Citation.js project.

Only trusted local CSL files should be supplied. The reference runner is not
a sandbox for arbitrary third-party styles, does not fetch remote resources,
and does not perform full CSL schema validation.

Input XML is parsed with a bounded namespace-aware Python XML parser before
serialization to the processor. Malformed markup, DTDs, CDATA and processing
instructions are rejected; legal comments are omitted by the XML serializer.
