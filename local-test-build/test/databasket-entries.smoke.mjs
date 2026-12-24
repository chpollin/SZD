// The data attributes the data basket stores, on the correspondence index and one Konvolut in
// both languages, checked against the TEI each page was built from. The basket shows an entry
// without the heading of the page, so the entry itself has to name both correspondents. A hit on
// a search page stores the titles of its catalogue page, a hit of the correspondence index all fields.
// The location is a name everywhere, on a catalogue page the one of the record, on a search page the
// one of the repository index, because a hit names only the index entry.
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { JSDOM } from 'jsdom';
import assert from 'node:assert/strict';
import { buildDir } from './paths.mjs';
import { dataRoot } from '../harness.mjs';

// A parsed page is released only once the event loop turns, so each one waits for a turn. Without
// it the pages pile up and Node runs out of heap.
const load = async (path, options) => {
	await new Promise((done) => setImmediate(done));
	return new JSDOM(readFileSync(path, 'utf8'), options).window.document;
};
const loadTei = (page) => load(resolve(buildDir, page + '.input.xml'), { contentType: 'text/xml' });
const loadPage = (file) => load(resolve(buildDir, file));

const text = (node) => (node ? node.textContent.replace(/\s+/g, ' ').trim() : '');
const named = (action) => [...action.children].filter((e) => ['persName', 'name', 'orgName'].includes(e.localName) && text(e));
// surname, or the whole name where the TEI does not divide it
const key = (name) => text(name.getElementsByTagName('surname')[0]) || text(name);

for (const page of ['szd-Korrespondenzen', 'szd-Konvolut']) {
	const tei = await loadTei(page);
	const records = [...tei.getElementsByTagName('biblFull')];
	for (const file of [page + '.html', page + '.en.html']) {
		const document = await loadPage(file);
		let bundlesToOthers = 0;
		for (const record of records) {
			const id = record.getAttribute('xml:id');
			const { author = '', title = '', titleEn = '' } = document.getElementById(id).dataset;
			assert.equal(document.getElementById(id).dataset.location.trim(), text(record.getElementsByTagName('repository')[0]), `${file} ${id}: location`);
			const actions = [...record.getElementsByTagName('correspAction')];
			const senders = actions.filter((a) => a.getAttribute('type') === 'sent').flatMap(named);
			assert.equal(author !== '', senders.length > 0, `${file} ${id}: author "${author}" for ${senders.length} named sender(s)`);
			for (const sender of senders.filter((s) => s.localName !== 'orgName')) {
				assert.ok(author.includes(key(sender)), `${file} ${id}: sender ${key(sender)} missing in "${author}"`);
			}
			const titles = [...record.getElementsByTagName('titleStmt')[0].children].filter((e) => e.localName === 'title');
			const english = titles.find((t) => t.getAttribute('xml:lang') === 'en' && !t.getAttribute('type'));
			assert.ok(title.startsWith(text(titles[0])), `${file} ${id}: title "${title}"`);
			assert.ok(titleEn.startsWith(text(english)), `${file} ${id}: English title "${titleEn}"`);
			const toZweig = [...record.getElementsByTagName('correspDesc')].some((d) => d.getAttribute('type') === 'toZweig');
			if (page === 'szd-Korrespondenzen' && !toZweig) {
				bundlesToOthers++;
				for (const recipient of actions.filter((a) => a.getAttribute('type') === 'received').flatMap(named)) {
					const added = [title.slice(text(titles[0]).length), titleEn.slice(text(english).length)];
					assert.ok(added.every((part) => part.includes(key(recipient))), `${file} ${id}: recipient ${key(recipient)} missing in "${title}" or "${titleEn}"`);
				}
			}
		}
		if (page === 'szd-Korrespondenzen') { assert.ok(bundlesToOthers > 0, 'the index holds bundles Zweig wrote'); }
		console.log(`OK ${file}: ${records.length} entries`);
	}
}

// location and shelfmark of an autograph stand in its provenance, not in an msIdentifier
{
	const page = 'szd-Autographen';
	const tei = await loadTei(page);
	for (const file of [page + '.html', page + '.en.html']) {
		const document = await loadPage(file);
		let located = 0;
		for (const record of tei.getElementsByTagName('biblFull')) {
			const id = record.getAttribute('xml:id');
			const current = [...record.getElementsByTagName('provenance')].filter((p) => !p.hasAttribute('type'));
			const first = (name) => text(current.flatMap((p) => [...p.children].filter((c) => c.localName === 'span')).flatMap((span) => [...span.children].filter((c) => c.localName === name))[0]);
			const { location, signature } = document.getElementById(id).dataset;
			assert.deepEqual([location.trim(), signature], [first('orgName'), first('idno') || id], `${file} ${id}: location and shelfmark`);
			located += first('orgName') !== '';
		}
		assert.ok(located > 0, file + ': the autographs name a location');
		console.log(`OK ${file}: ${located} locations`);
	}
}

// the repository that holds the item, also where the provenance names an earlier or later owner
for (const page of ['szd-Bibliothek', 'szd-Werke', 'szd-Lebensdokumente', 'szd-Essays']) {
	const tei = await loadTei(page);
	const held = new Map([...tei.getElementsByTagName('biblFull')].map((r) => [r.getAttribute('xml:id'), text(r.getElementsByTagName('repository')[0])]));
	for (const file of [page + '.html', page + '.en.html']) {
		const entries = [...(await loadPage(file)).querySelectorAll('.db_entry[data-location]')];
		assert.ok(entries.length, file + ': no entries');
		for (const entry of entries) { assert.equal(entry.dataset.location.trim(), held.get(entry.id), `${file} ${entry.id}: location`); }
		console.log(`OK ${file}: ${entries.length} locations`);
	}
}

const repositories = new Map([...(await load(resolve(dataRoot, 'data/Index/Location/SZDSTA.xml'), { contentType: 'text/xml' }))
	.getElementsByTagName('org')].map((org) => [org.getAttribute('xml:id'), [...org.getElementsByTagName('orgName')]]));
const repositoryName = (id, locale) => {
	const names = repositories.get(id) || [];
	return text(names.find((name) => name.getAttribute('xml:lang') === locale) || names[0]);
};
const catalogues = { SZDKOR: 'szd-Korrespondenzen', SZDMSK: 'szd-Werke', SZDLEB: 'szd-Lebensdokumente', SZDAUT: 'szd-Autographen', SZDBIB: 'szd-Bibliothek' };
const datasets = new Map();
const catalogueEntry = async (page, id) => {
	if (!datasets.has(page)) {
		const document = await loadPage(page + '.html');
		datasets.set(page, new Map([...document.querySelectorAll('.db_entry')].map((e) => [e.id, { ...e.dataset }])));
	}
	return datasets.get(page).get(id);
};
for (const file of ['szd-Suche.html', 'szd-Suche.en.html', 'szd-Suche-Volltext.html', 'szd-Suche-Volltext.en.html']) {
	const document = await loadPage(file);
	const hits = readFileSync(resolve(buildDir, file.replace(/(\.en)?\.html$/, '.input.xml')), 'utf8');
	const locations = new Map();
	for (const [, uri, id] of hits.matchAll(/<result>(?:(?!<\/result>)[\s\S])*?<re uri="([^"]+)"(?:(?!<\/result>)[\s\S])*?<lo uri="[^"]*#([^"]+)"/g)) {
		if (!locations.has(uri)) { locations.set(uri, id); }
	}
	assert.ok(locations.size > 0, file + ': the hit list names locations');
	let bundles = 0;
	for (const entry of document.querySelectorAll('.db_entry')) {
		const catalogue = catalogues[entry.id.split('.')[0]];
		const stored = { ...entry.dataset };
		if (catalogue === 'szd-Korrespondenzen') {
			bundles++;
			assert.deepEqual(stored, await catalogueEntry(catalogue, entry.id), `${file} ${entry.id}`);
		} else if (catalogue) {
			assert.equal(stored.location.trim(), repositoryName(locations.get(stored.uri), file.endsWith('.en.html') ? 'en' : 'de'), `${file} ${entry.id}: location`);
			if (file.endsWith('.en.html')) { continue; }
			// both hit lists were queried in German, so only the German pages mark the right
			// title, and they are older than some English titles of the TEI
			const { title, titleEn } = await catalogueEntry(catalogue, entry.id);
			const expected = titleEn && hits.includes(`>${titleEn}</t>`) ? titleEn : undefined;
			assert.deepEqual([stored.title, stored.titleEn], [title, expected], `${file} ${entry.id}: titles`);
		}
	}
	assert.ok(bundles > 0, file + ': the hit list holds a hit of the correspondence index');
	console.log(`OK ${file}: ${document.querySelectorAll('.db_entry').length} hits`);
}
