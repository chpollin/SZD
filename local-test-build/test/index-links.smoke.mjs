import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import assert from 'node:assert/strict';
import { JSDOM } from 'jsdom';
import { buildDir } from './paths.mjs';

// The links that carry an identifier outside the catalogue entries, each against the TEI the page was
// built from: the search link of every index entry, the names in the biography and the locations in
// the theme pages. The biography also has to show every event once, with a date or a date range, under
// the heading of its year.
const read = (file, type = 'text/html') => new JSDOM(readFileSync(resolve(buildDir, file), 'utf8'), { contentType: type }).window.document;
const squash = (text) => text.replace(/\s+/g, ' ').trim();
const target = (a) => decodeURIComponent(a.getAttribute('href')).match(/query:(szd\.\w+)\/.*<https:\/\/gams\.uni-graz\.at\/([^>]+)>/)?.slice(1).join(' ');
const search = (query, pid, id) => `szd.${query} ${pid}#${id}`;

const indexes = [
  ['szd-Personenliste', 'person', 'o:szd.personen', 'person_search'],
  ['szd-Standortliste', 'org', 'o:szd.standorte', 'standort_search'],
  ['szd-Organisationen', 'org', 'o:szd.organisation', 'person_search'],
  ['szd-Werkliste', 'item', 'o:szd.werkindex', 'work_search']
];
for (const [page, , pid, query] of indexes) {
  const input = read(page + '.input.xml', 'text/xml');
  // a body that is also a repository is searched as a location
  const repository = new Map([...input.getElementsByTagName('idno')].filter((e) => e.getAttribute('type') === 'SZDSTA').map((e) => [e.parentNode.getAttribute('xml:id'), squash(e.textContent)]));
  const ids = [...readFileSync(resolve(buildDir, page + '.input.xml'), 'utf8').matchAll(/xml:id="(SZD(?:PER|STA|ORG|WRK)\.[^"]+)"/g)].map((m) => m[1]);
  for (const locale of ['de', 'en']) {
    const file = page + (locale === 'en' ? '.en' : '') + '.html';
    const document = read(file);
    for (const id of ids) {
      const link = document.getElementById(id)?.querySelector('h3 a');
      assert.ok(link, `${file} ${id}: no search link`);
      const expected = repository.has(id) ? search('standort_search', 'o:szd.standorte', repository.get(id)) : search(query, pid, id);
      assert.equal(target(link), expected, `${file} ${id}`);
      assert.ok(link.getAttribute('href').endsWith('&locale=' + locale), `${file} ${id}: language of the search link`);
    }
    console.log(`PASS ${file}: ${ids.length} entries link their own search`);
  }
}

const objects = { book: 'o:szd.bibliothek', work: 'o:szd.werke' };
const biography = read('szd-Lebenskalender.input.xml', 'text/xml');
const events = [...biography.getElementsByTagName('event')];
const ranges = events.filter((e) => e.getElementsByTagName('date')[0].hasAttribute('from'));
assert.ok(ranges.length, 'the biography holds no event with a date range');
// the page leaves out an event whose German heading has no date element, so none may
// lack it
const undated = events.filter((e) => ![...e.getElementsByTagName('span')].find((s) => s.getAttribute('xml:lang') === 'de')?.getElementsByTagName('date').length);
assert.deepEqual(undated.map((e) => e.getAttribute('xml:id')), [], 'events without a German date');
for (const locale of ['de', 'en']) {
  const file = 'szd-Lebenskalender' + (locale === 'en' ? '.en' : '') + '.html';
  const document = read(file);
  let links = 0;
  for (const event of events) {
    const id = event.getAttribute('xml:id');
    const shown = document.querySelectorAll(`.timeline li[id="${id}"]`);
    assert.equal(shown.length, 1, `${file} ${id}: shown ${shown.length} times`);
    let heading = shown[0];
    while (heading && !heading.classList.contains('timeline-year')) { heading = heading.previousElementSibling; }
    const date = [...event.getElementsByTagName('span')].find((s) => s.getAttribute('xml:lang') === 'de').getElementsByTagName('date')[0];
    assert.equal(squash(heading?.textContent || ''), (date.getAttribute('when') || date.getAttribute('from')).slice(0, 4), `${file} ${id}: year`);
    const texts = [...event.children].filter((e) => e.localName === 'ab' && e.getAttribute('xml:lang') === locale);
    const names = texts.flatMap((ab) => [...ab.getElementsByTagName('name')]).filter((n) => ['person', 'book', 'work'].includes(n.getAttribute('type')));
    const expected = names.map((name) => {
      const ref = name.getAttribute('ref');
      const type = name.getAttribute('type');
      return [type === 'person' ? search('person_search', 'o:szd.personen', ref.slice(1)) : `/${objects[type]}/sdef:TEI/get?locale=${locale}${ref}`, squash(name.textContent)];
    });
    const got = [...shown[0].querySelectorAll('.timeline-panel > :not(h3):not(.card-footer) a, .timeline-panel > a')]
      .map((a) => [target(a) || a.getAttribute('href'), squash(a.textContent)]).filter(([href]) => /^szd\.|^\/o:szd\.(bibliothek|werke)\//.test(href));
    assert.deepEqual(got, expected, `${file} ${id}`);
    links += got.length;
  }
  assert.equal(document.querySelectorAll('.timeline li:not(.timeline-year)').length, events.length, file + ': entries');
  console.log(`PASS ${file}: ${events.length} events, ${ranges.length} with a date range, ${links} links as in the TEI`);
}

// the language of a passage is that of the nearest xml:lang around it, a passage without one stands on both pages
const language = (node) => (node.nodeType === 1 && node.getAttribute('xml:lang')) || (node.parentNode ? language(node.parentNode) : null);
let themeLinks = 0;
for (const n of [1, 2, 3, 4, 5, 6, 7, 8]) {
  const tei = read(`szd-Thema${n}.input.xml`, 'text/xml');
  for (const locale of ['de', 'en']) {
    const file = `szd-Thema${n}` + (locale === 'en' ? '.en' : '') + '.html';
    const expected = [...tei.getElementsByTagName('name')].filter((e) => ['person', 'location'].includes(e.getAttribute('type')) && e.getAttribute('ref') && [null, locale].includes(language(e)))
      .map((e) => {
        const id = e.getAttribute('ref').split('#')[1];
        return [squash(e.textContent), id.startsWith('SZDSTA') ? search('standort_search', 'o:szd.standorte', id) : search('person_search', 'o:szd.personen', id)];
      });
    const got = [...read(file).querySelectorAll('a[href*="query:szd.person_search"], a[href*="query:szd.standort_search"]')].filter((a) => !a.closest('dl')); // the metadata of the shown objects come from the collections
    assert.deepEqual(got.map((a) => [squash(a.textContent), target(a)]), expected, file);
    themeLinks += got.length;
    console.log(`PASS ${file}: ${got.length} person and location links as in the TEI`);
  }
}
assert.ok(themeLinks, 'no person or location link on any theme page');
