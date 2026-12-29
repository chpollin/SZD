---
title: Rendering architecture
project:
  name: Stefan Zweig Digital
  repository: https://github.com/chpollin/SZD  # the served files it describes are in https://zimlab.uni-graz.at/gams/projects/szd/gams-www
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: complete
language: en
created: 2026-06-15
updated: 2026-12-29
authors: [Christopher Pollin]
generated-with: Claude Code (Claude Opus 5.5)
related: [architecture, specification, search-architecture, correspondence-gallery-architecture, testing]
---

# Rendering architecture

Which stylesheet renders which page, how the central template library, the two languages, the frontend scripts and the styles work. Stylesheets, scripts, styles and assets named in code formatting without a link lie in gams-www (https://zimlab.uni-graz.at/gams/projects/szd/gams-www). The rendering pattern it builds on is described in [architecture](architecture.md#rendering-pattern), the search pages in [search-architecture](search-architecture.md) and the correspondence gallery in [correspondence-gallery-architecture](correspondence-gallery-architecture.md).

## Page types

| Stylesheet | Page type | Input |
|---|---|---|
| `szd-Werke.xsl` | grouped catalogue of works and personal documents, by category | TEI |
| `szd-Essays.xsl` | catalogue of the Aufsatzablage, by register sheet | TEI |
| `szd-Autographen.xsl` | catalogue of the autographs, alphabetical by author | TEI |
| `szd-Bibliothek.xsl` | catalogue of Zweig's library, alphabetical | TEI |
| `szd-Korrespondenzen.xsl` | correspondence overview by partner | TEI |
| `szd-Konvolut.xsl` | page of one Personen-Konvolut | TEI |
| `szd-Briefedition.xsl` | full-text letter edition, prototype (`mode=view:editionobject`) | TEI |
| `szd-Facsimiles.xsl` | IIIF image gallery as card grid | SPARQL result from Mulgara |
| `szd-Thema.xsl` | curated theme page with footnotes | TEI |
| `szd-Lebenskalender.xsl` | biography as vertical view, with a switchable multi-holding timeline | TEI (`listEvent`) |
| `szd-Glossar.xsl` | SKOS glossary | SKOS/RDF |
| `szd-Index.xsl` | the indexes of persons, repositories, organisations and works | TEI (`listPerson`, `listOrg`, `listBibl`) |
| `szd-Personenliste.xsl`, `szd-Standortliste.xsl`, `szd-Werkliste.xsl`, `szd-Organisationen.xsl` | include `szd-Index.xsl` for references set earlier in Cirilo | TEI |
| `szd-context.xsl` | start and static pages by `mode` (home, `about`, `imprint`, `miscellaneous`, `databasket`, `memory`) | context datastreams |
| `szd-Suche.xsl` | search results | SPARQL result from Blazegraph |
| `szd-klawiter.xsl` | Klawiter bibliography by category, see [Klawiter bibliography](#klawiter-bibliography) | TEI (`biblStruct` in the body, Klawiter's entries in `standOff`) |

The menu item of `mode=miscellaneous` reads "Aktuelles", in English "News". Its content comes from the datastream `MISCELLANEOUS` of `context:szd`, which `szd-context.xsl` renders through its template `TextPage`, as it does the texts of `about` and `imprint`. Images in this datastream and in theme pages load host-relatively, from the objects of the host the page runs on.

A gallery reads object metadata from Mulgara and can therefore show only what exists as an object metadatum, for instance the shelfmark at the end of the title, and never an `szd:` property of the RDF.

## The template library

`szd-Templates.xsl` includes six modules, and each of them opens with a comment on what it holds.

| Module | Contents |
|---|---|
| `szd-text.xsl` | values in the page language, names of persons, organisations and languages, the filing order, footnotes |
| `szd-prose.xsl` | running text from TEI, meaning paragraphs, headings, lists, links, images and highlighting |
| `szd-search.xsl` | links from a person, a repository or a work to the search for its holdings |
| `szd-header.xsl` | the headers of the pages, the view switch and the jump navigation |
| `szd-entry.xsl` | one entry of a list with heading line, data basket fields, image links, citation and permalink |
| `szd-metadata.xsl` | the metadata inside an entry |

### Text and prose

- `printEnDe`, `print_title_en_de` and `languageCode` (ISO 639-2 to a German or English name) choose and name languages.
- `fn:display-name` formats names uniformly, including a partner that is an `orgName` without `persName`. `fn:correspondents` lists the senders or recipients of a letter.
- `fn:filing-key` and `fn:filing-letter` give the filing order, see [Indexes](#indexes).
- `szd-prose.xsl` renders the text of the theme pages, the biography, the letter edition and the datastreams of `context:szd`. Before December 2026 each of these pages had rules of its own, which had drifted apart. A page that needs a different rendering writes its own rule, for instance `szd-Briefedition.xsl` for page breaks.

### Page headers

- `getStickyNavbar` renders the sticky page header with title, TEI and RDF buttons, glossary icon, the controls passed in `$Controls` (for instance a view switch) and the jump navigation by letters, digits, categories, years or glossary categories. The jump links carry the class `header-jump-link`, and the bar wraps onto further lines.
- `getNavbar` renders the plain header of theme pages, search and static pages. A theme page shows its datastream `TITELBILD`, on the English page `TITELBILD_EN`, where its TEI declares the image, and on `o:szd.thema.1`, which holds it without such an entry. `o:szd.thema.7` shows `TITELBILD` in both languages with the source of the woodcut below it. Every other theme page shows its title as heading.
- `getListViewSwitch` renders the view switch, see [View switch](#view-switch).
- `fn:first-names` and `LetterAnchor` place the invisible anchors the letters of the jump navigation lead to. The function runs once per page and collects the first name of every letter, so an entry only compares its own name.

### Entries

- `Entry` is the frame of every entry in the catalogues, the registers and the letter lists. It takes the parts of the heading line and the body as parameters and writes the `xml:id` as `id`, as the permalinks expect.
- `EntriesByName`, `EntriesWithoutName` and `Entries` render the lists of the catalogue pages.
- `AddData-Databasket` and `getLabelDatabasket` supply the data basket fields. A correspondence entry has no `author` in its TEI, so `data-author` takes its senders through `fn:correspondents`. A bundle of the correspondence index without letters to Zweig adds its recipient in brackets to the title, because these titles name no partner. `data-title` holds the first title of the TEI, `data-title-en` the English one where it exists. On a search page `AddData-Databasket` reads the hit, see [search-architecture](search-architecture.md#renderer).
- `getFooter` renders the footer of an entry with reference, citation (`Citation`), permalink (`https://stefanzweig.digital/{PID}#{xml:id}`) and PDF. `printPERMALINK` is the permalink button and `printPermalinkBox` the box it opens, with its copy button. The Lebenskalender and the galleries use the same pair.
- `ImageLink` leads to the Mirador viewer (`sdef:IIIF/getMirador`), `BundleLink` to the page of a Konvolut.

### Metadata lists

The templates `FillbiblFull_SZDMSK` (works, personal documents), `FillbiblFull_SZDBIB` (library), `FillbiblFull_SZDAUT` (autographs, with provenance and acquisition), `FillbiblFull_SZDKOR` and `FillbiblFull_SZDKOR-Konvolut` (correspondence) produce definition lists `dl.szd-metadata` and fix the order of the rows. `MetadataItem` writes one row, a `div.row` with `dt` for the label and `dd` for the value, and leaves the row out when the value is empty. The Bootstrap columns `col-12 col-sm-3` and `col-12 col-sm-9` set label and value side by side on wide screens and stack them on narrow ones, and a container query in `css/szd.css` stacks them also in a metadata area up to 30 rem wide.

Rows several holdings share are templates of their own (`MetadataLanguages`, `MetadataCorrespondents`, `MetadataWriting`, `MetadataHistory`, `MetadataLocation` and others). The holding templates decide order and presence of the other fields and keep their own rules for title, extent and dating.

### Entity resolution and search links

- `fn:person-id` and `fn:repository-id` resolve a reference against the indexes, loaded once from the `TEI_SOURCE` of `o:szd.personen` and `o:szd.standorte`. A GND is compared without surrounding blanks, scheme and trailing slash, as in `szd-TORDF.xsl`.
- `fn:query-href` builds every search URL, see [search-architecture](search-architecture.md#request-flow).
- `createPersonSearchHREF`, `LocationSearch` and `WorkSearch` render names, places and works as search links and accept an optional parameter `text` for the link text. `createPersonSearchHREF` accepts the parameter `Index` (default `o:szd.personen`), with which the organisation index links corporate bodies to the person search. A person without exactly one entry in the person index is printed as plain text, and `PersonSearch` puts a semicolon behind such a name when another person follows. `LocationSearch` likewise prints the name in the record without a link when its GND belongs to two entries of the location index. The rule for `t:name[@type='person']` in `szd-prose.xsl` does the same for a reference without `#`, as the news write them, and trusts a reference with `#`. `WorkSearch` queries `o:szd.werkindex#SZDWRK.n`.

## Two languages

1. The parameter `$locale` is passed through and evaluated in `<xsl:choose>` or in XPath conditionals.
2. Static interface labels are Cocoon i18n keys, `<i18n:text>key</i18n:text>`, which GAMS resolves on the server after the XSLT. The catalogue is in neither repository. Where it lacks a key, as for the English label of the biography block in the search results, the stylesheet sets the label by locale.
3. TEI content is chosen by `@xml:lang` through `printEnDe`, `print_title_en_de` and `fn:localized`.
4. The language switch (`languageButton` in `szd-static.xsl`) renders links with the class `language-link`. `js/szd.js` rewrites such a link on activation so that it keeps the current query parameters, filters and fragment and sets only the new `locale`. Context galleries keep their `sdef:Context/get` path, so a language change on the correspondence gallery in `mode=konvolut` stays on the gallery.

Every navigation link appends `?locale={$locale}`.

## Indexes

`szd-Index.xsl` renders the four indexes from one file. The `content` template branches on the list element, `listPerson` for persons, `listOrg` for repositories and organisations, which differ by PID (`o:szd.standorte` against `o:szd.organisation`), and `listBibl` with `bibl` entries for works.

The `content` template builds the sticky header with the title from the `titleStmt` in the page language, the letter jump bar and, for repositories and organisations, the switch between alphabet and country. `fn:register-name` gives the name an entry is sorted and grouped by, which is the `sortKey` of a work, the surname or name of a person and the untyped `orgName` in the page language or without language. Variants (`orgName[@type='variant']`) are ignored. Entries stand in letter groups under an `h2` whose `id` is the letter.

Letter groups and order follow German library filing (DIN 5007-1). `fn:filing-key` lower-cases the name, files umlauts and every other letter with a diacritic under the base letter (Ä as A, Č as C, Ø as O), ß as ss, Æ and Œ as AE and OE, and skips leading punctuation, so "…1914 und heute" files under 1. `fn:filing-letter` is the upper-cased first character of that key. The indexes group by the letter and sort by the key and then by the NFC name, both with the codepoint collation, because SaxonJS in the harness sorts with a language collation and the Saxon of GAMS by codepoint. The jump bar of `getStickyNavbar`, the anchors of `LetterAnchor`, the title groups of the facsimile gallery and the register keys of the Aufsatzablage use the same letter, so a jump link always finds its target. Groups outside the alphabet, such as work titles beginning with a digit, receive their own jump links after the letters. The catalogue lists keep their `lang="ger"` sort of the entries.

The match template in mode `entry` is the container of an entry, a `list-group-item` with the `xml:id` as `id`, and a heading line of title (`h3`) and a narrow column of authority links. The modes `title` and `links` supply both parts for a person, an organisation or a work.

- A person name links to the person search through `createPersonSearchHREF`, followed by the life years. The link column holds GND, Wikidata and Wikipedia.
- A repository name links to the repository search through `LocationSearch`. Place and country follow in brackets (`span.szd-place`) unless a name form already contains them. The link column holds GND and the website from `@corresp`.
- An organisation with `idno[@type='SZDSTA']` is also a repository, and its name links to the repository search for that entry. Every other body links to the person search with `o:szd.organisation#SZDORG.n`. Place and country follow as for repositories. The link column holds, for a repository, the pin `a.szd-repository-pin` to its entry in the repository index, then GND and the website. `idno[@type='SZDPER']` is a migration trace and is not shown.
- A work title links to the work search through `WorkSearch`, the link column holds GND.

## View switch

The grouped catalogue lists, the indexes of repositories and organisations and the correspondence gallery show the same entries grouped by different keys without reloading the page. The Aufsatzablage sets the alphabetical register against the category, works and personal documents the category with uniform title against the year, autographs the alphabet against the acquisition year, the library the alphabet against the publication year, and the two `listOrg` indexes the alphabet against the country. The server renders the default structure and the switch in the sticky header, and the script regroups and rebuilds the jump navigation for the chosen arrangement.

The page stylesheet writes every entry once and gives it the group keys of all modes. `data-view-<mode>` holds the heading of the entry in this mode, the optional `data-view-<mode>-key` the sort key behind it, `data-view-sub` and `data-view-sub-key` the second grouping level and `data-view-sort` the order within the lowest group. Groups are sorted by the key of their first entry in document order. All visible labels stay in the stylesheet.

`getListViewSwitch` renders the switch as a tab bar (`role="tablist"` with `role="tab"` buttons, `aria-selected`, `aria-controls` and a roving `tabindex`). It receives the list of modes and the default mode. Labels and the flat or nested character of a mode are defined there once for all pages. The parameters `hook`, `handler`, `idPrefix` and `panel` default to `list-viewswitch`, `setListView`, `list-view-` and `content`. The correspondence gallery passes `facsimiles-modeswitch`, `setFacsimilesView`, `facsimiles-view-` and `facsimiles-gallery`.

`js/list-views.js` finds the list through the class `list-views` and the bar through `list-viewswitch`. For another mode it rebuilds headings, subgroups and jump navigation and takes over the classes of the server-rendered structure. It restores the default mode from the remembered initial HTML, so switching back reproduces the server structure exactly. Without the attributes it hides the bar, and without JavaScript the default structure stays in place. Arrow keys, Home and End move between the tabs. The mode `land` groups flat by `country`, with entries without a country as the last group. As pattern for subgroups the script takes the first `h3` outside an entry, because index entries carry their own title as `h3`, and a rebuilt jump link loses the `title` of the copied letter link.

The order of the categories follows the document order of the TEI and is changed through the variable `kategorienReihenfolge` in `szd-entry.xsl`. The register key of the Aufsatzablage comes from the uniform title. Register sheets are titled "Register A" to "Register Y-Z", and their key is what follows "Register". Every other title takes `fn:filing-letter` of the title as key.

A further list needs only the attributes on its entries and the call of `getListViewSwitch`. [list-views.smoke.mjs](../local-test-build/test/list-views.smoke.mjs) and [extended-list-views.smoke.mjs](../local-test-build/test/extended-list-views.smoke.mjs) check the behaviour against the rendered pages.

## Lebenskalender

`szd-Lebenskalender.xsl` renders the vertical biography through `contentDefault`, grouped by the machine-readable date in the leading head line. `szd-static.xsl` adds `css/lebenskalender.css` to the head of this page while the timeline is switched off.

The rules for the running text of the events come from `szd-prose.xsl`. The multi-holding timeline is implemented in the template `contentTimeline`, the module `js/lebenskalender-timeline.js` and `css/lebenskalender-timeline.css`, and it reads the lane files described in [data](data.md#timeline-lane-files). It is switched off by the variable `timelineView` in `szd-static.xsl`, so every mode renders the vertical view and neither module nor lane files are loaded. With the switch on, `mode=timeline` and its older alias `mode=fancy` render the timeline. It shows life events, letters, personal documents and acquisitions of autographs as switchable lanes on a shared year scale, with filters for place, person and period and a density switch. Its filters live in the URL fragment behind the year or entry target, for instance `#y1933?from=1930&to=1935&lanes=biography`, because GAMS rejects further query parameters. The scale ends in 1950, later dated entries are held back and logged, and undated entries follow the dated groups per lane. Every visible entry stays in the DOM, and CSS `content-visibility` limits the layout work.

### Timeline internals

- `contentTimeline` renders the controls inside the shared page shell as `section#zl-app` and passes the scale through `Controls` to `getStickyNavbar`. The section carries the base URL of the lane files in `data-lane-base`, built from `$server` and `$gamsdev`.
- The fragment carries the keys `lanes`, `place`, `person`, `from`, `to` and `density`, while year and entry stay addressable as targets. A selection without any active lane survives a reload.
- The density buttons form a `role="group"` whose buttons carry `aria-pressed`, styled like the view tabs and handled by event delegation. The module defines `setLebenskalenderDensity` for existing calls.
- Within a year, periods and inferred dates come first, then year-only entries, then month and day dates in date order.
- Stylesheet, module, CSS and the five JSON files form one deliverable state and are deployed together.
- [lebenskalender-timeline.smoke.mjs](../local-test-build/test/lebenskalender-timeline.smoke.mjs) checks the view against the rendered page and the JSON files. While the switch is off, it checks that `mode=timeline` shows the plain biography in both languages without the application and its scripts.

## Klawiter bibliography

`szd-klawiter.xsl` renders `o:szd.klawiter`, which the menu "Index" links. It has no entry of its own in the top navigation (operator, 2026-12-28). The page follows the category tree of Klawiter's wiki. Because GAMS passes only `locale` and `mode` to the stylesheet, the chosen category travels in `mode`, as `kla.<genre>` for the subtypes of a genre and as `kla.<genre>.<subtype>.<language>` for a list of entries, with `0` for an empty part. Without such a mode the page lists the genres. A sidebar shows the tree with a live filter, a breadcrumb stands in the sticky header, and the jump bar appears only on a list of entries. One line above the content names Klawiter as the compiler and says that the data were reconstructed automatically and are not yet verified; it opens to the full text. It replaced a framed box, because the operator found that the box drew attention away from the data (2026-12-28). For the same reason the lists of the overview levels are separated by space alone, without rules between them.

Each publication is one entry in the frame of the other collections, the template `Entry` of `szd-entry.xsl` with `.szd-metadata`, because the operator expects the entries to open and look like those of works and autographs (2026-12-29). The heading line reads title | place and publisher | year. A contribution names its volume or journal there instead. One click opens everything that belongs to the publication, in the order fields read from the page, Klawiter's text below a wine rule, wiki page with revision and categories, citation and permalink. No content of the publication has to be opened a second time, only citation and permalink open a box in the footer, and nothing stands outside the entry, because the operator did not understand why Klawiter's text had to be opened a second time (2026-12-29). A title the reader has seen already is not repeated. The entries have no checkbox for the data basket (parameter `basket` of `Entry`), because the basket stores and groups by collection, repository and shelfmark, which a publication does not have.

A wiki page with several publications has its title as a heading, and one entry per publication below it, sorted by year. Where a publication has the title of the page, its heading line begins with place and publisher instead. Each entry shows the part of Klawiter's text that belongs to its publication. `fn:kla-parts` finds the parts through the `@source` references of the `biblStruct` to the `seg` elements of the quote. A part starts on the line of the first `seg` that only this publication refers to and ends where the next part starts, and a short heading above that line goes with it. The part of the last publication ends with its paragraph and the notes on printings below it. Text that belongs to no publication, such as an introduction or a list of translations at the end, stands in a last entry "Weiterer Text dieser Wiki-Seite", so that the entries together hold the whole text. On wiki page 54 two publications share one line, and both show it.

A page from which no publication was read is one entry with Klawiter's text alone, and a page without text says so. Entries without a category stand in a view of their own, `kla.uncategorised`. The stylesheet leaves out only wiki pages without publication and text whose title begins with `Fiction` or `Secondary Literature` and a slash or colon, because these repeat the name of a category. `szd-TORDF.xsl` leaves out the same pages. The stylesheet reads the category names `Symposia and`, `Historical Studies / Chinese` and `Collected Works` as the ones they stand for.

A permalink such as `#SZDKLA.3.1` or `#src-wiki-3` reaches the start page, which holds no entries. The start page therefore carries a list of the wiki pages of each view (`script#kla-places`), and `js/klawiter.js` leads on to the view that shows the entry. It goes to the method address `/sdef:TEI/get`, because GAMS answers the short address with 404 as soon as it has a query. Search hits take the same way.

The labels are literal German and English pairs, because the i18n catalogue of GAMS lies in no repository and has no keys for these fields. Languages without an ISO 639-1 code in the file have their German names in `$klaLanguages`. `szd-static.xsl` loads `css/klawiter.css` and `js/klawiter.js` on this page only. The stylesheet makes this page and its footer as wide as the navigation (80rem). On wide screens the sidebar begins at the left edge of the drawn logo and the entries end at the right edge of the TEI and RDF icons (operator, 2026-12-29), while title, path and jump bar stay centred as on the other pages. It also limits the lines of Klawiter's text to 75 characters. The script runs the filter of the sidebar and builds the footer with citation and permalink when an entry opens, from a single `template` element, because a footer rendered into every entry was a third of the page. The entry a permalink names is opened by `js/szd.js`, as on the other pages.

## Frontend

The frontend is plain JavaScript without a build step. jQuery remains because Bootstrap 4 needs it and reports the opening and closing of its panels only through jQuery events. Every script and stylesheet of the project opens with a comment that says what it does, which page uses it and which names the XSLT calls.

### Script loading

- On every page, in the `<head>` of `szd-static.xsl`, are jQuery and the Bootstrap bundle from `/lib`, which carries Popper 1, and the project scripts `databasket.js`, `buildquery.js`, `download_images_iiif_manifest.js`, `szd.js`, `facsimiles-konvolut.js` and `list-views.js`. All carry `defer` except jQuery and `databasket.js`, whose functions inline scripts call while the HTML is parsed. The Klawiter page adds `klawiter.js`.
- On the glossary and on pages with TEI figures (`$PID = 'o:szd.glossar' or //t:figure/t:graphic/@url`) the fancybox script and stylesheet come from `/lib/1.0/plugins/fancybox_v2.1.5/`. `initSzd` initialises an available fancybox with `type: 'image'`.
- The data basket at `mode=databasket` loads no library. Its template in `szd-context.xsl` renders the controls and the empty table, which `databasket.js` fills.
- For the IIIF image download, `download_images_iiif_manifest.js` loads the local `FileSaver.js` and `jszip.js` on demand.
- Only at `mode=memory` does `szd-context.xsl` load `memory.js` and `css/memory.css`, the memory game with Zweig's self-portraits from `img/memory/`.
- `cslink.js`, `gamsTemplate.js`, the Popper 2 file and nine icons and images were deleted on 2026-12-28. No stylesheet, no text datastream of `context:szd`, theme page or glossary named them. Images inside texts on GAMS are datastreams of their object and never come from `img/`.

### Collapsible entries and long registers

`szd.js` gives every link with `data-toggle="collapse"` the role `button` and `aria-expanded`, and opens it with the space bar as well. The rows of the four registers carry `content-visibility: auto` (`css/szd.css`), because a register holds up to two thousand of them. The detail lists stay without it, since their entries differ in height and the anchor targets would shift.

### Project scripts

- `js/databasket.js` keeps the data basket, a bookmark list for catalogue and edition objects in `localStorage` under the key `project = "szd"`. `add_DB` reads the `data-*` attributes of an entry, `keepCheckboxes` restores the checked state across pages, deduplication follows the object URI. On the basket page `showData` renders the table with the columns collection key, title, author, location, signature and URI. The English basket and its CSV show the English title where the entry stores one. An entry stored before 2026-12-23 keeps its old fields until it is added again. A filter field matches every word of the query against all columns, ignoring case, diacritics and German umlaut spellings, and the column heads sort ascending and descending with `aria-sort`. The CSV button downloads the entries shown as UTF-8 with BOM, semicolon-separated, with CRLF line ends and every field quoted, named `szd-datenkorb-YYYY-MM-DD.csv` (English `szd-databasket-…`). A value that would start a spreadsheet formula (`=`, `+`, `@`, tab, carriage return) gets a leading apostrophe. The PDF button opens the print dialog, and `css/print.css` prints title, date, collection key and table in landscape, without navigation, controls and the remove column. Removing an entry or clearing the basket renders the table anew on this page and keeps filter, sort order and focus. The checkboxes follow the stored entries whenever a page is shown, also after the back button, and when the browser refuses to store an entry the checkbox returns to its former state and a message appears beside it. The basket link and the checkbox of an entry show on small screens too. The pure helpers `basketToCsv`, `basketCsvName`, `filterBasket` and `sortBasket` are global so that the unit test can call them.
- `js/download_images_iiif_manifest.js` runs the IIIF image download. It reads `/archive/objects/<PID>/methods/sdef:IIIF/getManifest`, checks HTTP status, JSON and the canvas structure of the first sequence and takes every image of every canvas. At most four image requests run at a time. Image responses must be successful, non-empty and of type `image/*`, and the ZIP file is created only after every image has arrived, named after the PID without its `o:` or `context:` prefix and with dots as underscores (`szd_377_images.zip`), with numbered image files inside. The libraries load from the asset base in `data-asset-base`. Concurrent downloads share one loading run of the libraries, existing library globals are reused, and a failed library load can be retried. On an image error the run waits for pending requests and creates no ZIP file, and the loading indicator is reset in a `finally` block. Status and errors appear in an ARIA live region below the clicked button, in German or English. [iiif-download.smoke.mjs](../local-test-build/test/iiif-download.smoke.mjs) checks these runs with simulated network responses, libraries and downloads.
- In `js/szd.js`, `copy()` copies the permalink of the clicked box through the Clipboard API, falls back to a text selection where the API is missing or refused, keeps the focus on the button and confirms beside it. The script stops the carousel of the start page under reduced motion and while the keyboard focus is on it, keeps the collapse arrows in sync with their panels, rewrites the language links and offsets hash targets below the sticky header for jump links and `scrolldown()`.
- `js/buildquery.js` turns the full-text form into a GAMS query address. An empty search stays on the page and focuses the field.
- `js/list-views.js` runs the view switch of lists and indexes, `js/facsimiles-konvolut.js` that of the correspondence gallery. A grouping is built when a reader first asks for it.
- `js/memory.js` runs the memory game. Its cards are buttons, are shuffled in the document so that the tab order follows the view, and announce their state.

### Global functions

These functions are called from inline attributes or inline scripts of the generated HTML, or through a handler name passed to `getListViewSwitch`. Their names and signatures stay unchanged.

| Signature | Defined in | Caller |
|---|---|---|
| `copy(element)` | `js/szd.js` | copy buttons of the permalink boxes and gallery cards, called with the clicked element |
| `add_DB(input_id)` | `js/databasket.js` | data basket checkbox of an entry |
| `delet_DB(id)` | `js/databasket.js` | remove buttons that `databasket.js` itself creates |
| `clearData()`, `showData()` | `js/databasket.js` | data basket page in `szd-context.xsl` |
| `scrolldown(src)` | `js/szd.js` | in-page reference links of entries, for instance to an enclosure |
| `download_images_iiif_manifest(PID, source)` | `js/download_images_iiif_manifest.js` | image download buttons of entries and gallery cards, `source` is the clicked button |
| `build_zip_download(canvases, PID)`, `downloadImage(imageSrc)` | `js/download_images_iiif_manifest.js` | kept global beside the download function |
| `setListView(mode)` | `js/list-views.js` | default handler of `getListViewSwitch` |
| `setFacsimilesView(mode, updateHistory)` | `js/facsimiles-konvolut.js` | handler passed by the correspondence gallery |
| `setLebenskalenderDensity(value)` | `js/lebenskalender-timeline.js` | density switch of the timeline, unused while the timeline is off |

## CSS

- `css/szd.css` is the main theme. It declares the cascade layers `reset, legacy, base, tokens, layout, components, utilities`, imports the Bootstrap CSS into `legacy` and `css/tokens.css` for colours, focus ring and target size. It carries typography, the edition elements (`span.page` for `<pb>`, footnote counters), the loading overlay, the layout of page header, entries and cards, and the `.szd-metadata` definition lists. The web font Source Sans Pro loads locally as WOFF2 with an OpenType fallback and `font-display: swap`. Below 48 rem width or 30 rem height the page header scrolls away with the page, because it would cover up to two thirds of a small screen. The utility classes `.szd_color` (wine red) and `.szd_gold` (text gold) replace inline colours.
- The project colours are wine red and the brand gold `#c3a461`. The token `--szd-gold-text` is the brand gold itself, see [specification](specification.md#visible-design-2026-09-11-with-later-changes).
- `css/navbar.css` styles the top navigation, `css/lebenskalender.css` the vertical biography, one column on phones, `css/lebenskalender-timeline.css` the timeline, `css/cards-gallery.css` the card gallery, `css/klawiter.css` the Klawiter bibliography and `css/memory.css` the memory game. These files stand outside the cascade layers and therefore override `szd.css`.
- `css/print.css` is the print stylesheet, included with `media="print"`. Pages print on A4 without navigation, filters and sidebars.
- The data basket styles live in the components layer of `szd.css`, its print layout in `print.css`. The page sizes, A4 and the named page `databasket` (A4 landscape), are declared at the end of `szd.css`, because Chrome applied the A3 `@page` size of the Bootstrap import while the rule stood in `print.css`. Browsers without named pages print the basket upright.

## Asset releases and download origins

Links to project CSS and JavaScript are built with `fn:asset-url` in `szd-static.xsl`, which appends the release value `$asset-version`. How that value is maintained and cached is described in [deployment-architecture](deployment-architecture.md#asset-releases-and-cache-headers).

On the two production SZD aliases, the image downloader resolves raw `https://gams.uni-graz.at/o:szd.<id>/<datastream>` resources through the current origin. The public alias serves these paths directly, while the raw GAMS image responses lack CORS permission. External image services and staging addresses retain the manifest URL, including its query and fragment.
