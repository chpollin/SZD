# Person index and GND corrections of 2026-12-23 and 24

`apply_register.py` writes the index entries, GND numbers and corrections the operator approved on 2026-12-23 and 2026-12-24. Every number was read at the German National Library (DNB). The approval covers the entry of a value and does not prove who a person is, see [Uncertain identifications](#uncertain-identifications). The values stand in the script as a fixed table, the script itself reads nothing from the network.

| Rule | File | Change |
| --- | --- | --- |
| `add-gnd` | `data/Index/Person/SZDPER.xml` | Nine entries receive the number their letters already carry, so page and RDF resolve the sender. |
| `new-person` | `data/Index/Person/SZDPER.xml` | `SZDPER.2330` to `SZDPER.2336` for persons whom records name by GND without an entry in the index. Life dates come from the DNB record. `SZDPER.2336` is the jurist Hugo Wolf, `SZDPER.1531` stays the composer. |
| `index-fix` | `data/Index/Person/SZDPER.xml` | `SZDPER.1849` is Jaume Brossa, the sender of a letter of 1906, and carried the number and forename of the artist Joan Brossa, born 1919. `SZDPER.680` Johann VI. carried the number of Johann IV. `SZDPER.203` Cahn carried a number the DNB redirects. |
| `record-fix` | `data/Correspondence/SZDKOR.xml`, `data/Library/SZDBIB.xml` | Records with a number the DNB does not hold, redirects or assigns to someone else take the number of the index entry. |
| `title` | `data/Autograph/SZDAUT.xml` | "Autographensammmlung" in the header title. |
| `record-fix`, `date` of 2026-12-24 | `SZDKOR.xml`, `SZDBIO.xml`, `SZDPER.xml`, Konvolut `lilien-ephraim-mose` | `SZDKOR.917` names the jurist Hugo Wolf, card 209 of the Konvolut has the number of Lilien instead of Otto Zarek, `SZDPER.828` Lilien died in 1925, and the German head line of `SZDBIO.5` has a date element. |

The DNB spells the forename of `SZDPER.2195` Sarnetzki "Detmar". The entry keeps the spelling of the archive.

## Uncertain identifications

The numbers of `SZDPER.1709`, `SZDPER.1817`, `SZDPER.1884`, `SZDPER.2331`, `SZDPER.2333` and of the sender of `SZDKOR.348` rest on name and period only. The [plan](../../knowledge/plan.md#person-index) keeps them open. If one proves wrong, the life dates taken from its record go with it.

## Run

```bash
python scripts/register_2026_12_23/apply_register.py            # dry run
python scripts/register_2026_12_23/apply_register.py --apply
python scripts/register_2026_12_23/apply_register.py --verify
```

A place that holds neither the old nor the new value stops the run before anything is written. An applied run appends one row per change to `register_log.csv`. A change of the correspondence index also changes the timeline lanes, so `scripts/lebenskalender_lanes/build_lanes.py` runs afterwards.
