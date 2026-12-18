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
