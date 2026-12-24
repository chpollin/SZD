# Person index and GND corrections of 2026-12-23

`apply_register.py` writes the index entries, GND numbers and corrections the operator confirmed on 2026-12-23. Every number was read at the German National Library (DNB) that day. The values stand in the script as a fixed table, the script itself reads nothing from the network.

| Rule | File | Change |
| --- | --- | --- |
| `add-gnd` | `data/Index/Person/SZDPER.xml` | Nine entries receive the number their letters already carry, so page and RDF resolve the sender. |
| `new-person` | `data/Index/Person/SZDPER.xml` | `SZDPER.2330` to `SZDPER.2336` for persons whom records name by GND without an entry in the index. Life dates come from the DNB record. `SZDPER.2336` is the jurist Hugo Wolf, `SZDPER.1531` stays the composer. |
| `index-fix` | `data/Index/Person/SZDPER.xml` | `SZDPER.1849` is Jaume Brossa, the sender of a letter of 1906, and carried the number and forename of the artist Joan Brossa, born 1919. `SZDPER.680` Johann VI. carried the number of Johann IV. `SZDPER.203` Cahn carried a number the DNB redirects. |
| `record-fix` | `data/Correspondence/SZDKOR.xml`, `data/Library/SZDBIB.xml` | Records with a number the DNB does not hold, redirects or assigns to someone else take the number of the index entry. |
| `title` | `data/Autograph/SZDAUT.xml` | "Autographensammmlung" in the header title. |

The DNB spells the forename of `SZDPER.2195` Sarnetzki "Detmar". The entry keeps the spelling of the archive.

## Run

```bash
python scripts/register_2026_12_23/apply_register.py            # dry run
python scripts/register_2026_12_23/apply_register.py --apply
python scripts/register_2026_12_23/apply_register.py --verify
```

A place that holds neither the old nor the new value stops the run before anything is written. An applied run appends one row per change to `register_log.csv`. A change of the correspondence index also changes the timeline lanes, so `scripts/lebenskalender_lanes/build_lanes.py` runs afterwards.
