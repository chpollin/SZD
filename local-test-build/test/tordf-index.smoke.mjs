import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import assert from 'node:assert/strict';
import { JSDOM } from 'jsdom';
import { dataRoot } from '../harness.mjs';
import { rdfCurrentDir } from './paths.mjs';

// The RDF of the person index and of the works against their TEI. The result page of the search takes
// names, GND numbers and life dates of a person from this RDF, so a lost surname leaves a hit without a name.
const xml = (path) => new JSDOM(readFileSync(path, 'utf8'), { contentType: 'text/xml' }).window.document;
const squash = (text) => text.replace(/\s+/g, ' ').trim();
const child = (node, name) => [...node.children].filter((e) => e.localName === name);
const texts = (node, name) => child(node, name).map((e) => squash(e.textContent));
const about = (document, pid) => new Map([...document.documentElement.children].filter((e) => (e.getAttribute('rdf:about') || '').startsWith(`https://gams.uni-graz.at/${pid}#`))
  .map((e) => [e.getAttribute('rdf:about').split('#')[1], e]));

const agents = about(xml(resolve(rdfCurrentDir, 'SZDPER.raw.xml')), 'o:szd.personen');
const persons = [...xml(resolve(dataRoot, 'data/Index/Person/SZDPER.xml')).getElementsByTagName('person')];
const surnames = new Map();
let forenames = 0;
let dates = 0;
for (const person of persons) {
  const id = person.getAttribute('xml:id');
  const agent = agents.get(id);
  assert.ok(agent && agent.localName === 'Agent', id + ': no szd:Agent');
  const main = child(person, 'persName').find((name) => name.getAttribute('type') !== 'variant');
  const name = texts(main, 'name');
  const expected = name.length ? { name, surname: [], forename: [] } : { name, surname: texts(main, 'surname'), forename: texts(main, 'forename').filter(Boolean) };
  for (const part of ['name', 'surname', 'forename']) { assert.deepEqual(texts(agent, part), expected[part], `${id}: szd:${part}`); }
  assert.ok(expected.name.concat(expected.surname, expected.forename).some(Boolean), id + ': no name');
  const gnd = main.getAttribute('ref');
  assert.deepEqual(child(agent, 'gnd').map((e) => e.getAttribute('rdf:resource')), gnd === null ? [] : gnd.split(/[\s;,]+/).filter((token) => token.startsWith('http')), id + ': szd:gnd');
  for (const date of ['birth', 'death']) {
    const when = child(person, date).filter((e) => e.hasAttribute('when')).map((e) => squash(e.getAttribute('when')));
    assert.deepEqual(texts(agent, date), when, `${id}: szd:${date}`);
    dates += when.length;
  }
  if (expected.surname[0]) { surnames.set(id, expected.surname[0]); }
  forenames += expected.forename.length;
}
assert.equal(agents.size, persons.length, 'persons in the RDF');
assert.ok(dates > persons.length / 2, 'the index lost its life dates');
assert.ok(surnames.size > persons.length / 2 && forenames > persons.length / 2, 'the index lost its surnames or forenames');
console.log(`PASS SZDPER: ${persons.length} persons with name, GND and life dates as in the index`);

const works = about(xml(resolve(rdfCurrentDir, 'SZDMSK.raw.xml')), 'o:szd.werke');
let authors = 0;
const entries = [...xml(resolve(dataRoot, 'data/Work/SZDMSK.xml')).getElementsByTagName('biblFull')];
for (const entry of entries) {
  const id = entry.getAttribute('xml:id');
  const work = works.get(id);
  assert.ok(work, id + ': not in the RDF');
  const named = [...entry.getElementsByTagName('author')].filter((a) => !a.hasAttribute('type')).map((a) => (a.getAttribute('ref') || '').match(/SZDPER\.\d+/)?.[0]).filter(Boolean);
  const linked = child(work, 'author').map((e) => e.getAttribute('rdf:resource').split('#')[1]);
  assert.deepEqual([...new Set(linked)].sort(), [...new Set(named)].sort(), id + ': szd:author');
  assert.ok(linked.every((person) => surnames.has(person)), id + ': author without a surname in the RDF');
  authors += linked.length;
}
assert.ok(authors, 'no author of a work checked');
console.log(`PASS SZDMSK: ${entries.length} works, ${authors} authors link a person whose surname is in the RDF`);
