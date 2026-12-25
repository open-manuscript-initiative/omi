import assert from 'node:assert/strict';
import test from 'node:test';
import { createRequire } from 'node:module';
import qs from 'qs';
import serialize from 'serialize-javascript';

test('comma query serialization tolerates non-callable own toString properties', () => {
  const input = JSON.parse('{"a":[{"toString":"x"}]}');
  for (const encodeValuesOnly of [false, true]) {
    assert.doesNotThrow(() => qs.stringify(input, { arrayFormat: 'comma', encodeValuesOnly }));
  }
  assert.equal(qs.stringify({ a: ['x', 'y'] }, { arrayFormat: 'comma' }), 'a=x%2Cy');
});

test('serialized function boundaries cannot terminate an embedding script element', () => {
  function f() {}
  function g() {}
  f.toString = () => 'function f(){ return 1 }//</script';
  g.toString = () => 'function g(x){ return x } > <img src=x onerror=alert(1)>';
  const output = serialize({ a: { f }, g }, { space: 2 });
  assert.doesNotMatch(output, /<\/script(?:[\t\n\f\r />]|$)/i);
  assert.match(serialize({ plain: 'safe' }), /"plain":"safe"/);
});

test('WebSocket consumers resolve the patched driver and its compatible extensions', () => {
  const require = createRequire(import.meta.url);
  for (const consumer of ['sockjs', 'faye-websocket']) {
    const fromConsumer = createRequire(require.resolve(consumer));
    const driverManifest = fromConsumer.resolve('websocket-driver/package.json');
    const fromDriver = createRequire(driverManifest);
    assert.equal(fromConsumer(driverManifest).version, '0.8.3');
    assert.equal(fromDriver('websocket-extensions/package.json').version, '0.3.0');
    assert.equal(typeof fromDriver('websocket-driver').server, 'function');
  }
});

test('all selector consumers share the patched css-what implementation', () => {
  const require = createRequire(import.meta.url);
  const fromRenderkid = createRequire(require.resolve('renderkid'));
  const consumers = [
    require.resolve('cheerio-select'),
    require.resolve('css-select'),
    fromRenderkid.resolve('css-select'),
    require.resolve('svgo'),
  ];
  for (const consumer of consumers) {
    const fromConsumer = createRequire(consumer);
    assert.equal(fromConsumer('css-what'), require('css-what'), consumer);
  }
  assert.equal(require('css-what/package.json').version, '8.1.0');
});

test('deeply nested selectors survive parsing and serialization', () => {
  const { parse, stringify } = createRequire(import.meta.url)('css-what');
  const depth = 8000;
  const selector = ':not('.repeat(depth) + 'a' + ')'.repeat(depth);
  assert.equal(stringify(parse(selector)), selector);
});

test('selector names cannot introduce raw CSS rule boundaries', () => {
  const { parse, stringify } = createRequire(import.meta.url)('css-what');
  assert.throws(() => parse('.note{color:red}'));
  const escaped = '.note\\{a\\;b\\}';
  assert.equal(stringify(parse(escaped)), escaped);
});

test('only patched DOM and PostCSS selector parsers are locked, including nested copies', () => {
  const require = createRequire(import.meta.url);
  const { packages } = require('../package-lock.json');
  for (const [name, version] of [['domutils', '4.1.2'], ['postcss-selector-parser', '7.2.1']]) {
    const versions = Object.entries(packages)
      .filter(([path, pkg]) => !pkg.link && (pkg.name ?? path.split('/').at(-1)) === name)
      .map(([, pkg]) => pkg.version);
    assert.deepEqual(versions, [version], name);
  }
});

test('PostCSS preserves escaped class names and selector lists', () => {
  const require = createRequire(import.meta.url);
  const selector = 'article > .cikk\\:hu:is(.note, .summary)';
  assert.equal(require('postcss-selector-parser')().processSync(selector), selector);
});

test('Cheerio and RenderKid selectors use the patched traversal with compatible DOM guards', () => {
  const require = createRequire(import.meta.url);
  const adapter = require('domutils');
  const upstream = createRequire(require.resolve('domutils'))('domutils');
  assert.equal(adapter.findAll, upstream.findAll);
  for (const source of [require, createRequire(require.resolve('renderkid'))]) {
    const { parseDocument } = source('htmlparser2');
    const { selectAll } = source('css-select');
    const doc = parseDocument('<div><p>one</p><p><strong>kettő</strong></p></div>');
    const result = selectAll('div > p:nth-child(2) strong', doc);
    assert.deepEqual(result.map(adapter.textContent), ['kettő']);
    for (const consumer of ['htmlparser2', 'css-select']) {
      assert.equal(createRequire(source.resolve(consumer)).resolve('domutils'), require.resolve('domutils'));
    }
  }
});

test('nested sections preserve text, selection order and ancestor filtering', () => {
  const { parseDocument, DomUtils } = createRequire(import.meta.url)('htmlparser2');
  const depth = 512;
  const { children } = parseDocument('<section>'.repeat(depth) +
    '<p id="a">A</p><p id="b">B</p>' + '</section>'.repeat(depth));
  const [a, b] = DomUtils.findAll(element => element.name === 'p', children);
  assert.equal(DomUtils.getElementById('b', children), b);
  assert.equal(DomUtils.textContent(children), 'AB');
  assert.deepEqual(DomUtils.uniqueSort([b, a, b]).map(DomUtils.textContent), ['A', 'B']);
  assert.deepEqual(DomUtils.removeSubsets([b, children[0], a, children[0]]), children);
});

test('nested RSS items do not duplicate media across feed entries', () => {
  const { parseFeed } = createRequire(import.meta.url)('htmlparser2');
  const feed = parseFeed('<rss><channel><item><title>A</title>' +
    '<item><media:content url="cover.jpg"/></item></item>' +
    '<item><title>B</title></item></channel></rss>');
  assert.deepEqual(feed.items.map(item => item.title), ['A', 'B']);
  assert.deepEqual(feed.items.flatMap(item => item.media.map(media => media.url)), ['cover.jpg']);
});

test('all HTML parser consumers resolve the patched parse5 implementation', () => {
  const require = createRequire(import.meta.url);
  const parser = require.resolve('parse5');
  for (const consumer of ['cheerio', 'hast-util-raw', 'parse5-htmlparser2-tree-adapter']) {
    assert.equal(createRequire(require.resolve(consumer)).resolve('parse5'), parser, consumer);
  }
  const lock = require('../package-lock.json');
  const instances = Object.entries(lock.packages).filter(([path]) => /(?:^|\/)node_modules\/parse5$/.test(path));
  assert.equal(instances.length, 1);
  assert.equal(instances[0][1].version, '8.1.1');
});

test('patched HTML parser handles malformed Unicode without crashing and preserves valid astral characters', () => {
  const require = createRequire(import.meta.url);
  const { parse, parseFragment, serialize } = require('parse5');
  const malformed = String.fromCharCode(0xdc00, 0xdc00);
  const normal = '<p>Árvíztűrő &amp; 🔎</p>';
  assert.doesNotThrow(() => parse('<p>' + malformed + '</p>'));
  assert.doesNotThrow(() => parseFragment('<p>' + malformed + '</p>'));
  assert.equal(serialize(parseFragment(normal)), normal);
});

test('Cheerio adapter and raw HAST processing work with the patched parser', async () => {
  const require = createRequire(import.meta.url);
  const { load } = require('cheerio');
  const { raw } = await import('hast-util-raw');
  const markup = '<p id="sample">Árvíztűrő &amp; 🔎</p>';
  const malformed = String.fromCharCode(0xdc00, 0xdc00);
  assert.equal(load(markup)('#sample').text(), 'Árvíztűrő & 🔎');
  assert.doesNotThrow(() => load('<p>' + malformed + '</p>'));
  const root = value => ({ type: 'root', children: [{ type: 'raw', value }] });
  const result = raw(root(markup));
  assert.equal(result.children[0].tagName, 'p');
  assert.equal(result.children[0].properties.id, 'sample');
  assert.equal(result.children[0].children[0].value, 'Árvíztűrő & 🔎');
  assert.doesNotThrow(() => raw(root('<p>' + malformed + '</p>')));
});
