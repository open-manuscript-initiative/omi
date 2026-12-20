import { update, type Row, type Item } from './model';
import { merge } from './seed';
const key = 'omi.kutatas.v1';
function stored(): Row[] {
  return JSON.parse(localStorage.getItem(key) || '[]');
}
export async function loadData() {
  return merge(stored());
}
export async function persist(value: Item, rev: number): Promise<Row> {
  const save = () => {
    const rows = stored(),
      row = update(merge(rows), value, rev);
    localStorage.setItem(key, JSON.stringify([...rows.filter((r) => r.id !== row.id), row]));
    return row;
  };
  return navigator.locks ? navigator.locks.request(key, save) : save();
}
export function download(name: string, data: string, type: string) {
  const url = URL.createObjectURL(new Blob([data], { type })),
    a = document.createElement('a');
  a.href = url;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 2000);
}
export function csv(rows: string[][]) {
  return (
    '\ufeff' +
    rows
      .map((line) =>
        line
          .map((v) => '"' + (/^[=+@\-\s]/.test(v) ? "'" : '') + v.replaceAll('"', '""') + '"')
          .join(';'),
      )
      .join('\r\n')
  );
}
