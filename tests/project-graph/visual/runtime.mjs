import { sha256 } from '@noble/hashes/sha2.js';
import { bytesToHex } from '@noble/hashes/utils.js';

// Browser equivalents for the subset of Node APIs used by the JSON reviewers.
export const Buffer = { from: value => typeof value === 'string' ? new TextEncoder().encode(value) : new Uint8Array(value) };
export function createHash(name) {
  if (name !== 'sha256') throw new Error('Unsupported digest');
  return { update: data => ({ digest: encoding => {
    if (encoding !== 'hex') throw new Error('Unsupported encoding');
    return bytesToHex(sha256(Buffer.from(data)));
  } }) };
}
export function isDeepStrictEqual(a, b) {
  if (Object.is(a, b)) return true;
  if (!a || !b || typeof a !== 'object' || typeof b !== 'object' || Array.isArray(a) !== Array.isArray(b)) return false;
  const keys = Object.keys(a);
  return keys.length === Object.keys(b).length && keys.every(k => Object.hasOwn(b, k) && isDeepStrictEqual(a[k], b[k]));
}
