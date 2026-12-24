# Direction of the letters, 2026-12-24

`correspDesc/@type` says whether a letter is by Stefan Zweig (`fromZweig`) or to him (`toZweig`). In the Konvolut files an import had set `toZweig` on many letters by Zweig, and some records carried no value, so that the page printed "unbekannt" for a sender the record names. The operator approved on 2026-12-24 that the clear cases are corrected and all others stay as they are.

`set_direction.py` reads the GND number of Stefan Zweig, or the number of his index entry, in the names of `correspAction`. As sender he gives `fromZweig`, as recipient `toZweig`. The script changes the start tag of `correspDesc` and nothing else.

`direction_log.csv` holds one row per changed record with the old and the new value. `open_cases.csv` holds every record it left untouched, for the decision of the operator:

- letters between third parties, for which neither value is right
- pieces without a recipient, among them memoranda and declarations
- `SZDKOR.reichner-herbert.B.41` in the Konvolut of Richard Friedenthal, because its facsimile also stands as `SZDKOR.unidentified.105`, where the writer is unknown
- `SZDKOR.meyer-richard.1`, a letter to Zweig whose sender has empty name elements. With `toZweig` the page prints date and address in place of the sender, so the name has to be entered first

The correspondence index `SZDKOR.xml` follows the sender wherever Zweig is named and was not changed.

## Letters between third parties

On the commission of the operator of 2026-12-24 a third value is prepared, `thirdParty`. With `--third-party` the script sets it where sender and recipient are both identified and neither is Zweig. A firm counts as identified also where its signatory is not. Letters by unknown writers stay open, because the writer could be Zweig.

The option is not applied yet. The production stylesheets know only the two old values and would print "unbekannt" as the sender of all these letters, so the data and the frontend state described in the [plan](../../knowledge/plan.md#pending-frontend-release) go out together. The index `SZDKOR.xml` keeps its two values, because its headings are grouped by them.

## Run

```bash
python scripts/richtung_2026_12_24/set_direction.py            # dry run
python scripts/richtung_2026_12_24/set_direction.py --apply
python scripts/richtung_2026_12_24/set_direction.py --verify   # exit 1 on a contradiction
python scripts/richtung_2026_12_24/set_direction.py --third-party --apply   # with the frontend release
```

`test_set_direction.py` checks the rules, `python -m pytest scripts/richtung_2026_12_24`.

The rule relies on the names in the record. Where these are wrong, the direction is wrong as well, so a corrected sender or recipient calls for a new run.
