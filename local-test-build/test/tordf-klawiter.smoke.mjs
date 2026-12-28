import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import assert from 'node:assert/strict';
import { JSDOM } from 'jsdom';
import { dataRoot } from '../harness.mjs';
import { rdfCurrentDir } from './paths.mjs';

// The search data of the Klawiter bibliography: every publication, and every entry from which no
// publication was read, is in the RDF with the text the full text search indexes.
const rdf = readFileSync(resolve(rdfCurrentDir, 'SZDKLA.raw.xml'), 'utf8');
const tei = readFileSync(resolve(dataRoot, 'data/Klawiter/SZDKLA.xml'), 'utf8');
const ids = (text, pattern) => new Set([...text.matchAll(pattern)].map((m) => m[1]));

const publications = ids(tei, /<biblStruct[^>]*xml:id="(SZDKLA\.[\d.]+)"/g);
assert.ok(publications.size > 6000);
assert.deepEqual(ids(rdf, /<szd:Manifestation rdf:about="[^"#]*#([^"]+)"/g), publications);

const describing = ids(tei, /<relation name="describes" active="#([^"]+)"/g);
const parse = (xml) => new JSDOM(`<r>${xml}</r>`, { contentType: 'text/xml' }).window.document.documentElement;
const rest = [...tei.matchAll(/<bibl type="wikiPage"[^>]*xml:id="(src-wiki-\d+)"[\s\S]*?<\/bibl>/g)].filter(([, id]) => !describing.has(id));
const found = new Map([...rdf.matchAll(/<rdf:Description rdf:about="[^"#]*#(src-wiki-\d+)">[\s\S]*?<\/rdf:Description>/g)].map(([xml, id]) => [id, xml]));
let withText = 0;
for (const [xml, id] of rest) {
  // the white space of XPath, which keeps a no-break space
  const quote = parse(/<quote[\s\S]*?<\/quote>/.exec(xml)?.[0] ?? '').textContent.replace(/[ \t\r\n]+/g, ' ').trim();
  if (!quote) { continue; }
  withText += 1;
  assert.ok(found.has(id), id + ' is missing in the search data');
  const content = parse(/<gams:textualContent>([\s\S]*?)<\/gams:textualContent>/.exec(found.get(id))[1]).textContent;
  assert.ok(content.includes(quote.normalize()), id + ': its text is not indexed');
}
assert.ok(withText > 300);
assert.ok([...found.keys()].every((id) => !describing.has(id)), 'an entry with publications is found through them');
console.log(`OK Klawiter search data: ${publications.size} publications and ${found.size} entries without one`);
