# Direction of the letters, 2026-12-24

`correspDesc/@type` says whether a letter is by Stefan Zweig (`fromZweig`) or to him (`toZweig`). In the Konvolut files an import had set `toZweig` on many letters by Zweig, and some records carried no value, so that the page printed "unbekannt" for a sender the record names. The operator approved on 2026-12-24 that the clear cases are corrected and all others stay as they are.

`set_direction.py` reads the GND number of Stefan Zweig in the names of `correspAction`. As sender he gives `fromZweig`, as recipient `toZweig`. The script changes the start tag of `correspDesc` and nothing else.

`direction_log.csv` holds one row per changed record with the old and the new value. `open_cases.csv` holds every record it left untouched, for the decision of the operator:

- letters between third parties, for which neither value is right
- pieces without a recipient, among them memoranda and declarations
- `SZDKOR.reichner-herbert.B.41` in the Konvolut of Richard Friedenthal, because its facsimile also stands as `SZDKOR.unidentified.105`, where the writer is unknown
- `SZDKOR.meyer-richard.1`, a letter to Zweig whose sender has empty name elements. With `toZweig` the page prints date and address in place of the sender, so the name has to be entered first

The correspondence index `SZDKOR.xml` follows the sender wherever Zweig is named and was not changed.

## Run

```bash
python scripts/richtung_2026_12_24/set_direction.py            # dry run
python scripts/richtung_2026_12_24/set_direction.py --apply
python scripts/richtung_2026_12_24/set_direction.py --verify   # exit 1 on a contradiction
```

The rule relies on the names in the record. Where these are wrong, the direction is wrong as well, so a corrected sender or recipient calls for a new run.
