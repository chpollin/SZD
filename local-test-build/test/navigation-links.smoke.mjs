import { readFileSync, readdirSync } from 'node:fs';
import { resolve } from 'node:path';
import assert from 'node:assert/strict';
import { JSDOM } from 'jsdom';
import { buildDir } from './paths.mjs';

// Menu and language links of every page against a fixed list. The list is written out here, because
// the menu exists only in szd-static.xsl and has no source to derive it from: whoever changes the
// menu changes this list.
const tei = (pid) => `/${pid}/sdef:TEI/get?locale=LL`;
const facsimiles = (pid) => `/${pid}/sdef:Context/get?locale=LL`;
const archive = (path) => `/archive/objects/${path}locale=LL`;
const menu = [
  tei('o:szd.werke'), tei('o:szd.aufsatzablage'), tei('o:szd.lebensdokumente'), tei('o:szd.korrespondenzen'),
  tei('o:szd.autographen'), tei('o:szd.bibliothek'),
  facsimiles('context:szd.facsimiles'), facsimiles('context:szd.facsimiles.aufsatz'), facsimiles('context:szd.facsimiles.lebensdokumente'), facsimiles('context:szd.facsimiles.korrespondenzen'),
  ...[8, 7, 6, 5, 4, 2, 3, 1].map((n) => tei('o:szd.thema.' + n)),
  tei('o:szd.lebenskalender'), tei('o:szd.klawiter'),
  tei('o:szd.personen'), tei('o:szd.standorte'), tei('o:szd.organisation'), tei('o:szd.werkindex'),
  'https://de.wikisource.org/wiki/Stefan_Zweig/Erstausgaben', tei('o:szd.klawiter'), archive('o:szd.glossar/methods/sdef:SKOS/get?'),
  archive('context:szd/methods/sdef:Context/get?mode=about&'), archive('context:szd/methods/sdef:Context/get?mode=miscellaneous&')
];
const files = readdirSync(buildDir).filter((name) => /\.html$/.test(name));
assert.ok(files.length, 'no pages in ' + buildDir);
let checked = 0;
const without = [];
for (const file of files) {
  const locale = /\.en\.html$/.test(file) ? 'en' : 'de';
  // only the head of the page is parsed, the menu stands before the content of pages of many megabytes
  const html = readFileSync(resolve(buildDir, file), 'utf8');
  const { document } = new JSDOM(html.slice(0, html.indexOf('</nav>') + 6)).window;
  const nav = document.querySelector('nav');
  if (!nav) { without.push(file); continue; }
  const local = (a) => a.getAttribute('href').replace(/^https:\/\/(gams|gams-staging|stefanzweig)\.(uni-graz\.at|digital)(?=\/)/, '');
  const links = [...nav.querySelectorAll('a.dropdown-item, li.nav-item > a.navtext:not(.dropdown-toggle)')].map(local);
  const start = links.indexOf(menu[0].replace('LL', locale));
  assert.ok(start >= 0, `${file}: the menu lacks ${menu[0].replace('LL', locale)}, it links ${links.join(' ')}`);
  assert.deepEqual(links.slice(start, start + menu.length), menu.map((href) => href.replace('LL', locale)), file + ': menu');
  // the switch stands twice, beside the menu button of narrow screens and in the menu itself
  const switches = [...nav.querySelectorAll('a.language-link')];
  assert.equal(switches.length, 4, file + ': language links');
  for (const languages of [switches.slice(0, 2), switches.slice(2)]) {
    assert.deepEqual(languages.map((a) => [a.textContent.trim(), a.getAttribute('hreflang')]), [['DE', 'de'], ['EN', 'en']], file + ': language links');
    const [german, english] = languages.map((a) => a.getAttribute('href'));
    assert.ok(/[?&]locale=de$/.test(german), `${file}: DE leads to ${german}`);
    assert.equal(english, german.replace(/locale=de$/, 'locale=en'), file + ': EN leads to another page');
    assert.equal(languages.find((a) => a.getAttribute('aria-current') === 'page')?.getAttribute('hreflang'), locale, file + ': current language');
  }
  checked++;
}
assert.ok(checked > files.length / 2, `only ${checked} of ${files.length} pages carry the menu`);
console.log(`PASS ${checked} pages: ${menu.length} menu links and both language links${without.length ? `; without menu: ${without.join(', ')}` : ''}`);
