import { readFileSync, existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { JSDOM } from 'jsdom';
import { buildDir } from './paths.mjs';
import { dataRoot } from '../harness.mjs';

// Every person and location link of the catalogue pages against the reference in the TEI the page
// was built from. page-hygiene only asks whether a link names some index entry, so a link to the
// wrong person or a missing link passed. Here each entry has to link exactly the persons and
// locations its record references, in the order of the page, under the name the record gives.
// The address an entry stores in the data basket has to name the entry as well.
// The index lookup is done here, independent of the stylesheets.
//   node test/entity-links.smoke.mjs [<page> ...]   (default: every catalogue page, both languages)
const pages = process.argv.slice(2).length ? process.argv.slice(2)
  : ['szd-Korrespondenzen', 'szd-Konvolut', 'szd-Lebensdokumente', 'szd-Werke', 'szd-Essays', 'szd-Bibliothek', 'szd-Autographen'];

const attributes = (tag) => Object.fromEntries([...tag.matchAll(/([\w:]+)="([^"]*)"/g)].map((m) => [m[1], m[2]]));
const squash = (text) => text.replace(/\s+/g, ' ').trim();

// GND number -> ids of the index entries that carry it. The stylesheets compare by substring, which
// differs from equality only for a truncated number, and the data hold none.
function indexByGnd(file, element, name) {
  const xml = readFileSync(resolve(dataRoot, 'data/Index', file), 'utf8').replace(/<!--[\s\S]*?-->/g, '');
  const byGnd = new Map(); const ids = new Set();
  for (const [, head, body] of xml.matchAll(new RegExp(`<${element}\\b([^>]*xml:id="[^>]*)>([\\s\\S]*?)</${element}>`, 'g'))) {
    const id = attributes(head)['xml:id'];
    ids.add(id);
    for (const [tag] of body.matchAll(new RegExp(`<${name}\\b[^>]*>`, 'g'))) {
      for (const [, gnd] of (attributes(tag).ref || '').matchAll(/d-nb\.info\/gnd\/([^\s;,/]+)/g)) {
        byGnd.set(gnd, [...new Set([...(byGnd.get(gnd) || []), id])]);
      }
    }
  }
  return { byGnd, ids };
}
const persons = indexByGnd('Person/SZDPER.xml', 'person', 'persName');
const locations = indexByGnd('Location/SZDSTA.xml', 'org', 'orgName');

// The one index entry a reference means, or null where the page has to print the plain name.
function resolved(ref, { byGnd, ids }, pattern) {
  const named = ref.match(pattern) || [];
  const found = named.length ? named : [...ref.matchAll(/d-nb\.info\/gnd\/([^\s;,/]+)/g)].flatMap((m) => byGnd.get(m[1]) || []);
  return found.length === 1 && ids.has(found[0]) ? found[0] : null;
}

const child = (node, name) => [...(node?.children || [])].filter((e) => e.localName === name);
const path = (node, ...names) => names.reduce((nodes, name) => nodes.flatMap((n) => child(n, name)), [node]);
const typed = (node, value) => node.getAttribute('type') === value;
const role = (value) => (node) => (node.getAttribute('role') || '') === value;

// The elements whose persons a page links, in page order, by the collection of the record.
function personElements(record, collection) {
  const authors = path(record, 'fileDesc', 'titleStmt', 'author');
  const editors = path(record, 'fileDesc', 'titleStmt', 'editor');
  const terms = (type) => path(record, 'profileDesc', 'textClass', 'keywords', 'term').filter((t) => typed(t, type));
  if (collection === 'SZDBIB') {
    return [...['', 'composer'].flatMap((r) => authors.filter(role(r))), ...['', 'illustrator', 'translator'].flatMap((r) => editors.filter(role(r))),
      ...['preface', 'afterword'].flatMap((r) => authors.filter(role(r)))];
  }
  if (collection === 'SZDAUT') { return [...authors, ...terms('person_affected'), ...terms('person')]; }
  if (collection === 'SZDKOR') {
    const actions = (desc, type) => path(record, 'profileDesc', 'correspDesc').filter((d) => !desc || typed(d, desc))
      .flatMap((d) => child(d, 'correspAction')).filter((a) => typed(a, type));
    const names = (a) => child(a, 'persName').length + child(a, 'name').length;
    const [sent, received] = [actions('toZweig', 'sent'), actions('fromZweig', 'received')];
    if (sent.length && received.length) { return [...(sent.some(names) ? sent : []), ...actions('toZweig', 'received'), ...terms('person')]; }
// One direction: the page reads the sender from the names, whatever correspDesc/@type says, because
    // a letter between third parties has neither direction.
    const allSent = actions('', 'sent');
    const senders = allSent.some(names) ? allSent : [];
    return [...senders, ...actions('', 'received'), ...terms('person')];
  }
  return [...authors.filter((a) => !a.hasAttribute('type')), ...terms('person_affected'), ...editors.filter(role('contributor')), ...terms('person')];
}

function personReference(element) {
  const own = element.getAttribute('ref') || '';
  if (own.includes('SZDPER')) { return own; }
  const names = child(element, 'persName').filter((e) => e.hasAttribute('ref'));
  return (names.length ? names : child(element, 'name')).map((e) => e.getAttribute('ref') || '').join(' ');
}

function locationReferences(record, collection) {
  const msDesc = path(record, 'fileDesc', 'sourceDesc', 'msDesc');
  if (collection === 'SZDAUT') {
    return msDesc.flatMap((m) => path(m, 'history', 'provenance')).filter((p) => !p.hasAttribute('type'))
      .flatMap((p) => path(p, 'span', 'orgName')).map((o) => o.getAttribute('ref') || '');
  }
  return msDesc.flatMap((m) => path(m, 'msIdentifier', 'repository')).map((r) => r.getAttribute('ana') || r.getAttribute('ref') || '');
}

const searched = (entry, query) => [...entry.querySelectorAll(`.szd-metadata a[href*="query:szd.${query}"]`)].map((a) => ({
  target: decodeURIComponent(a.getAttribute('href')).match(/<https:\/\/gams\.uni-graz\.at\/([^>]+)>/)?.[1] || a.getAttribute('href'),
  locale: a.getAttribute('href').match(/;?locale=(\w+)$/)?.[1], text: squash(a.textContent)
}));

let failed = 0;
for (const page of pages) {
  for (const locale of ['de', 'en']) {
    const file = page + (locale === 'en' ? '.en' : '') + '.html';
    if (!existsSync(resolve(buildDir, file))) { failed++; console.log(`FAIL ${file}: not built`); continue; }
    const tei = new JSDOM(readFileSync(resolve(buildDir, page + '.input.xml'), 'utf8'), { contentType: 'text/xml' }).window;
    const { window } = new JSDOM(readFileSync(resolve(buildDir, file), 'utf8'));
    const findings = []; let people = 0; let places = 0; let plain = 0;
    const pid = [...tei.document.getElementsByTagName('idno')].find((e) => e.getAttribute('type') === 'PID').textContent.trim();
    const records = [...tei.document.getElementsByTagName('biblFull')];
    for (const record of records) {
      const id = record.getAttribute('xml:id');
      const collection = id.split('.')[0];
      const entry = window.document.getElementById(id);
      if (!entry) { findings.push(`${id}: not on the page`); continue; }
      const stored = (entry.hasAttribute('data-uri') ? entry : entry.querySelector('[data-uri]'))?.getAttribute('data-uri');
      const address = 'https://gams.uni-graz.at/' + pid + '#' + id;
      if (stored !== address) { findings.push(`${id}: the data basket stores ${stored}`); }
      const expected = personElements(record, collection).map((element) => ({ element, id: resolved(personReference(element), persons, /SZDPER\.\d+[a-z]?/g) }));
      const wanted = expected.filter((e) => e.id);
      plain += expected.length - wanted.length;
      const links = searched(entry, 'person_search');
      const [want, got] = [wanted.map((e) => 'o:szd.personen#' + e.id), links.map((l) => l.target)];
      if (want.join() !== got.join()) { findings.push(`${id}: persons ${got.join(', ') || 'none'} instead of ${want.join(', ') || 'none'}`); }
      else {
        wanted.forEach(({ element }, i) => {
          const surname = squash((element.getElementsByTagName('surname')[0] || element.getElementsByTagName('name')[0] || element).textContent);
          if (!links[i].text.includes(surname)) { findings.push(`${id}: "${links[i].text}" links ${got[i]}, the record names ${surname}`); }
        });
      }
      const wantPlaces = locationReferences(record, collection).map((ref) => resolved(ref, locations, /SZDSTA\.\d+/g)).filter(Boolean).map((sta) => 'o:szd.standorte#' + sta);
      const placeLinks = searched(entry, 'standort_search');
      const gotPlaces = placeLinks.map((l) => l.target);
      if (wantPlaces.join() !== gotPlaces.join()) { findings.push(`${id}: locations ${gotPlaces.join(', ') || 'none'} instead of ${wantPlaces.join(', ') || 'none'}`); }
      const foreign = [...links, ...placeLinks].find((l) => l.locale !== locale);
      if (foreign) { findings.push(`${id}: search link in language ${foreign.locale}`); }
      people += links.length; places += placeLinks.length;
    }
    window.close(); tei.close();
    await new Promise((done) => setImmediate(done)); // jsdom frees a closed window only after the event loop turns
    if (!people || !places) { findings.push(`only ${people} person and ${places} location links`); }
    if (findings.length) { failed++; console.log(`FAIL ${file}: ${findings.length} of ${records.length} entries\n    ` + findings.slice(0, 8).join('\n    ')); }
    else { console.log(`PASS ${file}: ${records.length} entries, ${people} person and ${places} location links as in the TEI, ${plain} names without a single index entry`); }
  }
}
process.exit(failed ? 1 : 0);
