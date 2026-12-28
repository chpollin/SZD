# proto

Local prototypes for decisions on the correspondence gallery and the biography. Nothing here is deployed, and the production code in `js/` and in the stylesheets stays untouched. The Konvolut prototypes belong to way 1 of the open decision in the [plan](../../knowledge/plan.md#operator-questions), described in [knowledge/correspondence-gallery-architecture.md](../../knowledge/correspondence-gallery-architecture.md#coupled-konvolut-view), grouping the correspondence gallery by the curated Personen-Konvolute `o:szd.korrespondenzen.<person>`.

## Coupled Konvolut view

- `facsimiles-konvolut-proto.js` hooks into the built preview page, adds a third button "Nach Konvolut (Erschließung)", rewrites the card images to IIIF derivatives and collapses groups with more than eight cards.
- `konvolut-map.json` is the assignment table, generated from the index `o:szd.korrespondenzen` and the DC titles of the Konvolut objects.
- `build-konvolut-map.py` regenerates the table and loads index and DC titles into `build/` when they are missing.
- `proto.smoke.mjs` checks the view in jsdom against the real `build/szd-Facsimiles.html`.

### Rebuilding

All steps run from `local-test-build/`.

1. `bash run.sh szd-Facsimiles build/szd-Facsimiles.input.xml de` builds the preview page.
2. `python proto/build-konvolut-map.py` loads index and DC titles into `build/` if needed and writes the table.
3. Hook the prototype script in behind the production script in `build/szd-Facsimiles.html` with
   `sed -i 's#js/facsimiles-konvolut.js"> </script>#&<script src="http://localhost:8080/local-test-build/proto/facsimiles-konvolut-proto.js"> </script>#' build/szd-Facsimiles.html`.
4. `node proto/proto.smoke.mjs` checks, `bash serve.sh` serves.

Then open `http://localhost:8080/local-test-build/build/szd-Facsimiles.html`.

### Limits

The assignment of piece to Konvolut runs through the person heading, because the index carries the reference only at Konvolut level. A piece with two partners appears in both Konvolute. A production version needs the Konvolut PID per piece in the gallery result.

Thumbnails and collapsing have since moved into the application code. The prototype respects the marker of already handled groups and adds no second expand button there. `proto.smoke.mjs` checks the interplay with the current gallery script, `test/konvolut.smoke.mjs` the regular views.

## Lebenskalender

`lebenskalender-proto.html` is a second, independent prototype, an alternative presentation of `o:szd.lebenskalender` that reads the TEI datastream directly (`build/lebenskalender.xml`, obtained with `run.sh szd-Lebenskalender <TEI_SOURCE URL>`, which stores the datastream as `build/szd-Lebenskalender.input.xml`, copied from there under this name). Compared with the production page it adds a fixed year scale with event density and jump, a place filter from the head of the entries, a compact and full-text switch and a language change without reload. `lebenskalender.smoke.mjs` checks parsing, filters and language change in jsdom. It is opened at `http://localhost:8080/local-test-build/proto/lebenskalender-proto.html`.

`lebenskalender-szd-template.html` and `build-lebenskalender-szd.py` produce the same view inside the real page shell of stefanzweig.digital (navbar and footer of the live page, stylesheets through `<base>`) for the documentation site of the data repository (`docs/lebenskalender/index.html`). The generator prints the target path before writing, check it before it runs.
