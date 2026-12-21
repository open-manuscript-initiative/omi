import { DatabaseSync } from 'node:sqlite';
import { createHash } from 'node:crypto';
import { isMainThread, parentPort, workerData } from 'node:worker_threads';

export const sha = bytes => createHash('sha256').update(bytes).digest('hex');

export function connect(path, initial) {
  const db = new DatabaseSync(path);
  db.exec('PRAGMA busy_timeout=10000');
  if (initial) {
    db.exec(`CREATE TABLE head (id INTEGER PRIMARY KEY, rev INTEGER, digest TEXT, data BLOB);
      CREATE TABLE candidates (name TEXT PRIMARY KEY, data BLOB);`);
    db.prepare('INSERT INTO head VALUES (1, 1, ?, ?)').run(sha(initial), initial);
  }
  return {
    close: () => db.close(),
    read() {
      const row = db.prepare('SELECT * FROM head WHERE id=1').get();
      return { revision: String(row.rev), digest: row.digest, bytes: Buffer.from(row.data) };
    },
    retained(name) {
      return Buffer.from(db.prepare('SELECT data FROM candidates WHERE name=?').get(name).data);
    },
    write(name, { ifMatch, remoteSha256, bytes }) {
      // Retain every attempted candidate even if its precondition fails.
      db.exec('BEGIN IMMEDIATE');
      try {
        db.prepare('INSERT INTO candidates VALUES (?, ?)').run(name, bytes);
        const result = db.prepare(`UPDATE head SET rev=rev+1, digest=?, data=?
          WHERE id=1 AND CAST(rev AS TEXT)=? AND digest=?`).run(sha(bytes), bytes, ifMatch, remoteSha256);
        db.exec('COMMIT');
        return result.changes === 1 ? 'written' : 'conflict';
      } catch (error) {
        db.exec('ROLLBACK');
        throw error;
      }
    },
  };
}

if (!isMainThread) {
  const { path, name, bytes } = workerData;
  const store = connect(path);
  const seen = store.read();
  parentPort.postMessage({ revision: seen.revision, digest: seen.digest });
  parentPort.once('message', () => {
    try {
      parentPort.postMessage(store.write(name, {
        bytes, ifMatch: seen.revision, remoteSha256: seen.digest,
      }));
    } finally { store.close(); }
  });
}
