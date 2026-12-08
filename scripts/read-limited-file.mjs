import { createReadStream } from 'node:fs';

export async function limitedFile(path, limit) {
  const chunks = [];
  let size = 0;
  for await (const chunk of createReadStream(path)) {
    size += chunk.length;
    if (size > limit) throw new Error('INPUT_LIMIT');
    chunks.push(chunk);
  }
  return Buffer.concat(chunks, size);
}
