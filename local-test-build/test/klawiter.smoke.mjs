// The sidebar filter and the footer template of the Klawiter bibliography (js/klawiter.js), on the
// rendered category page and in jsdom.
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { resolve } from 'node:path';
import { JSDOM } from 'jsdom';
import { root, dataRoot } from '../harness.mjs';
import { buildDir } from './paths.mjs';

for (const locale of ['', '.en']) {
  const html = readFileSync(resolve(buildDir, 'szd-klawiter.kla.fiction.volumes.german' + locale + '.html'), 'utf8');
  const dom = new JSDOM(html, { runScripts: 'outside-only', url: 'https://gams.uni-graz.at/o:szd.klawiter/sdef:TEI/get' });
  const { window } = dom, { document } = window;
  window.matchMedia = () => ({ matches: true, addEventListener() {} });
  window.eval(readFileSync(resolve(root, 'js/klawiter.js'), 'utf8'));
  document.dispatchEvent(new window.Event('DOMContentLoaded'));
  assert.ok(document.querySelector('.kla-sidebar-mobile').open, 'sidebar open on a wide screen');

  const tree = document.querySelector('.kla-tree');
  const input = document.querySelector('.kla-sidebar-filter');
  const links = () => [...tree.querySelectorAll('a')].filter(a => !a.closest('[hidden]'));
  const all = links().length;
  const openBefore = tree.querySelectorAll('details[open]').length;
  const filter = (text) => { input.value = text; input.dispatchEvent(new window.Event('input')); };
  filter(locale ? 'Italian' : 'Italienisch');
  assert.ok(links().length > 1 && links().length < all / 4, 'a language leaves its links only');
  assert.ok(links().every(a => /Italian|Italienisch/.test(a.textContent)));
  assert.ok(links().every(a => [...tree.querySelectorAll('details')].filter(d => d.contains(a)).every(d => d.open)), 'groups of a hit are open');
  filter('xyzxyz');
  assert.equal(links().length, 0);
  filter('');
  assert.equal(links().length, all, 'an empty query shows everything');
  assert.equal(tree.querySelectorAll('details[open]').length, openBefore, 'and restores the open groups');

  const entry = document.querySelector('.entry[id^="SZDKLA."]');
  assert.ok(entry.querySelector('.kla-foot').href.endsWith('#' + entry.id), 'without the script the permalink is a plain link');
  entry.open = true;
  entry.dispatchEvent(new window.Event('toggle'));
  const footer = entry.querySelector('.card-footer');
  assert.ok(footer && !entry.querySelector('.kla-foot'), 'the footer replaces the plain permalink');
  assert.ok(!/KLA(ID|REF|TITLE|IMPRINT)/.test(footer.outerHTML), 'no placeholder left');
  assert.ok(footer.querySelector('.permalink-box').textContent.includes('https://stefanzweig.digital/o:szd.klawiter#' + entry.id));
  assert.equal(footer.querySelector('.kla-cite a').getAttribute('href'), `https://stefanzweig.digital/o:szd.klawiter/sdef:TEI/get?locale=${locale ? 'en' : 'de'}#${entry.id}`);
  for (const button of footer.querySelectorAll('[data-target]')) assert.ok(document.getElementById(button.dataset.target.slice(1)), button.dataset.target);

  // The fragment of a publication opens its box and no other.
  const other = [...document.querySelectorAll('.kla-head ~ .kla-box[id]')].pop();
  window.location.hash = other.id;
  window.dispatchEvent(new window.Event('hashchange'));
  assert.deepEqual([...document.querySelectorAll('.kla-box[open]')].map(e => e.id), [entry.id, other.id]);

  // Everything of a publication stands in its box: nothing in it opens again, and it ends with the text of Klawiter.
  for (const block of document.querySelectorAll('.kla-block')) {
    const boxes = [...block.querySelectorAll('details')];
    assert.ok(boxes.every(b => b.matches('.kla-box') && b.querySelector('dl > :last-child').matches('.kla-f-source')), block.id);
    assert.equal(boxes.length === 1, !block.querySelector('.kla-head'), block.id + ' has a title of its own above several boxes only');
    for (const box of boxes) {
      const title = box.querySelector('.kla-f-title dd')?.textContent.trim();
      assert.notEqual(title, box.querySelector('summary :is(h3, h4)').textContent.trim(), box.id + ' repeats its title');
    }
  }
  const ids = [...document.querySelectorAll('[id]')].map(e => e.id);
  assert.equal(new Set(ids).size, ids.length, 'ids are unique');
}
// An entry from which no publication was read is shown with Klawiter's text, and an entry without a
// category is reachable: the start page counts as many as its view shows.
const klawiterModes = readdirSync(buildDir).map(f => /^szd-klawiter(\..+?)(?<!\.en)\.html$/.exec(f)?.[1]).filter(Boolean);
const page = (mode) => new JSDOM(readFileSync(resolve(buildDir, `szd-klawiter${mode}.html`), 'utf8')).window.document;
const symposia = [...page('.kla.symposia-and-exhibitions.0.0').querySelectorAll('.kla-block')];
const bare = symposia.filter(b => !b.querySelector('[id^="SZDKLA."]'));
assert.ok(bare.length > 30, 'symposia without a publication are shown');
assert.ok(bare.every(b => b.querySelector('h3').textContent.trim() && b.querySelector('.kla-f-source dd').textContent.trim()), 'each with title and text or a note');
// The text of a wiki page is divided among its publications, and the parts together are the whole text.
// Wiki page 54 names two publications in one line, so both show it.
const tei = new JSDOM(readFileSync(resolve(dataRoot, 'data/Klawiter/SZDKLA.xml'), 'utf8'), { contentType: 'text/xml' }).window.document;
const squash = (text) => text.replace(/\s+/g, '');
const wiki = new Map([...tei.querySelectorAll('bibl[type="wikiPage"]')].map(b => [b.getAttribute('xml:id'), squash(b.querySelector('quote')?.textContent || '')]));
let divided = 0;
for (const mode of klawiterModes) {
  for (const block of page(mode).querySelectorAll('.kla-block')) {
    const parts = [...block.querySelectorAll('.kla-quote')].map(q => squash(q.textContent));
    let rest = wiki.get(block.id);
    for (const part of new Set(parts)) {
      assert.ok(part && rest.includes(part), `${block.id}: "${part.slice(0, 60)}"`);
      rest = rest.replace(part, () => '');
    }
    assert.equal(rest, '', block.id + ' loses text');
    if (parts.length > 1) divided++;
    if (parts.length !== new Set(parts).size) assert.equal(block.id, 'src-wiki-54');
  }
}
assert.ok(divided > 50, 'pages with several publications are among them');
const count = page('').querySelector('.kla-genres a[href*="mode=kla.uncategorised&"]').parentElement.querySelector('.kla-count').textContent;
assert.equal(parseInt(count, 10), page('.kla.uncategorised').querySelectorAll('.kla-block').length);
// A permalink names the entry only, and the start page leads on to the view that shows it.
const start = page('');
const places = JSON.parse(start.getElementById('kla-places').textContent);
const shown = Object.values(places).flatMap(pages => pages.split(' '));
assert.equal(new Set(shown).size, shown.length, 'every entry has one view');
for (const view of ['fiction.volumes.german', 'secondary-literature.authors.french', 'symposia-and-exhibitions.0.0', 'uncategorised']) {
  const list = page('.kla.' + view);
  for (const id of places[view].split(' ')) assert.ok(list.getElementById('src-wiki-' + id), `${view} shows ${id}`);
}
const lead = (url) => {
  const dom = new JSDOM(start.documentElement.outerHTML, { runScripts: 'outside-only', url });
  // jsdom cannot navigate, so the script gets a window whose location records the target
  const { window } = dom;
  let target = null;
  const location = { href: url, hash: new URL(url).hash, replace(href) { target = href; } };
  window.matchMedia = () => ({ matches: true, addEventListener() {} });
  window.eval(`(function (location, realWindow) { const window = new Proxy(realWindow, { get: (w, k) => k === 'location' ? location : typeof w[k] === 'function' && k !== 'URL' ? w[k].bind(w) : w[k] });${readFileSync(resolve(root, 'js/klawiter.js'), 'utf8')}})`)(location, window);
  window.document.dispatchEvent(new window.Event('DOMContentLoaded'));
  return target;
};
const own = page('.kla.fiction.volumes.german').querySelector('.entry[id^="SZDKLA."]').id;
const base = 'https://stefanzweig.digital/o:szd.klawiter';
const ownView = Object.keys(places).find(view => places[view].split(' ').includes(own.split('.')[1]));
assert.equal(lead(`${base}/sdef:TEI/get?locale=en#${own}`), `${base}/sdef:TEI/get?locale=en&mode=kla.${ownView}#${own}`);
assert.equal(lead(base), null, 'without a fragment the start page stays');
assert.equal(lead(base + '#SZDKLA.999999.1'), null, 'and with an unknown one');
// The source often labels an issue itself ("No. 16", "Vol. 9"), the page labels it once.
const authors = page('.kla.secondary-literature.authors.french').querySelector('.kla-block').parentElement.textContent;
assert.ok(/, Nr\. \d/.test(authors), 'issues are labelled');
assert.ok(!/Nr\.\s+(No|Vol)\./.test(authors), 'no label is doubled');
console.log('OK Klawiter sidebar filter, entry footer and entries without publication, both languages');
