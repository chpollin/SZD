# GND numbers and person references, 2026-12-24

On 2026-12-24 every GND number in the data was compared with its record at lobid.org, which serves the GND of the German National Library (DNB). The operator commissioned the research and the corrections. The archive was not asked, so only cases that the record itself and the GND record settle were changed.

`corrections.csv` holds one row per change with the text it replaces, `apply_gnd.py` writes them and reads nothing from the network.

| Rule | Change |
| --- | --- |
| `person-ref` | A person named without a number, or with `gnd/placeholder`, refers to the index entry. The reference is the GND number of the entry, or `#SZDPER.n` where the entry has none. |
| `wrong-gnd` | A number that belongs to someone else is replaced by the reference to the person named, or removed where the person has no number. The references to Alfred Zweig now name the brother `SZDPER.2319` instead of a businessman of the same name. Stefan Zweig's number stood at senders of several Konvolute, Herbert Reichner's at Heinrich Weisflog and Herbert Faerber, the number of the British Museum at the dealer David H. Lowenherz. |
| `redirect` | A number the DNB has merged into another record is replaced by the current one, at every place. |
| `one-person` | A reference that listed several index entries of one surname keeps the entry of the person named. |
| `role` | Sender and recipient as the facsimile shows them. An import had set Stefan Zweig as sender and the name of the Konvolut as recipient. The deduced place "Salzburg" leaves with a wrong sender. A record without facsimile follows the record of the same signature that has one. |
| `date` | A letter of the 20th century whose `@when` an import had set in the 21st, corrected from the two-digit year in the text of the element. |
| `reference` | White space around a reference. |
| `swapped-name` | Forename and surname in their right elements. |
| `firm` | A firm or administration stands as `orgName` with its number, and a person name made from parts of the firm's name is removed. |
| `title` | A title that contradicts the facsimile, and the generated titles "Stefan Zweig an X Y, [Date Unknown]", written anew from sender and recipient. |
| `facsimile`, `index-name` | The wrong PID of the card by Lini Tomaselli and the spelling of Mirko M. Ferenčak in the index. |
| `new-entry` | `SZDPER.2337` to `SZDPER.2348`, `SZDORG.68` to `SZDORG.77`, with the life dates or the place of the GND record. Persons without a certain record have an entry without number. The British Museum (`SZDORG.69`) stood as a name variant in the entry of David H. Lowenherz. |

The first five rules were applied first, the others on the same day after a reading of the facsimiles. A later row may replace the text an earlier row wrote for the same record.

Two persons in one role stand in two `correspAction` elements, because pages and RDF read one `persName` per element.

## Review

An independent review compared every row with the record, with other records of the same facsimile and with the GND record. Rows whose person was right but whose role as sender or recipient contradicts the title were taken out and came back as `role` rows once the facsimiles had been read.

## Left open

The [plan](../../knowledge/plan.md#person-index) lists what the sources do not settle. Numbers beside "Unidentified" in `note[@type='participants']` stay. They probably name a second signatory whose name was lost in the export, for instance Ernst Lothar beside his brother Hans Müller-Einigen, so removing them could lose an identification.

## Run

```bash
python scripts/gnd_2026_12_24/apply_gnd.py            # dry run
python scripts/gnd_2026_12_24/apply_gnd.py --apply
python scripts/gnd_2026_12_24/apply_gnd.py --verify
```

A place that holds neither the old nor the new text stops the run before anything is written. An applied run appends one row per change to `gnd_log.csv`. Afterwards `scripts/lebenskalender_lanes/build_lanes.py` rebuilds the timeline.
