import { useState, type FormEvent } from 'react';
import { Check, FileText, Plus } from 'lucide-react';
import {
  categories,
  checklist,
  priorities,
  statuses,
  prLink,
  validDate,
  type Row,
  type Item,
  type Evidence,
} from './model';
import { probes, evaluate } from './probes';
import { Dialog, Select, plus, titles, Badge } from './ui';
export type Save = (x: Item, rev: number) => Promise<void>;
export function Editor({
  data,
  initial,
  rev,
  close,
  save,
}: {
  data: Row[];
  initial: Item;
  rev: number;
  close: () => void;
  save: Save;
}) {
  const [x, set] = useState(initial),
    [err, error] = useState(''),
    [busy, wait] = useState(false);
  const { kind: k } = x,
    mod = k === 'module',
    pr = k === 'pr',
    test = k === 'test',
    task = k === 'task',
    exists = data.some((y) => y.id === x.id);
  const modify = (patch: Partial<Item>) => set({ ...x, ...patch });
  function input(
    key: keyof Item,
    name: string,
    lines = 0,
    hint = '',
    required = false,
    type = 'text',
  ) {
    const props = {
      value: String(x[key]),
      placeholder: hint,
      required,
      maxLength: lines ? 6000 : type === 'url' ? 1500 : 240,
      onChange: (e: { target: { value: string } }) => modify({ [key]: e.target.value }),
    };
    return (
      <label className={lines ? 'wide' : ''}>
        {name}
        {required ? ' *' : ''}
        {lines ? <textarea rows={lines} {...props} /> : <input {...props} type={type} />}
      </label>
    );
  }
  const apply = async (e: FormEvent) => {
    e.preventDefault();
    wait(true);
    error('');
    try {
      if (!mod && !x.mod) throw Error('Válassz modult.');
      if (x.date && !validDate(x.date)) throw Error('A határidőt ÉÉÉÉ-HH-NN alakban add meg.');
      if (!x.title.trim()) throw Error('Adj meg egy megnevezést.');
      if (pr && !/^[1-9]\d{0,8}$/.test(x.num)) throw Error('A PR száma pozitív egész szám legyen.');
      if (x.link && !pr && !/^https?:\/\//i.test(x.link))
        throw Error('Adj meg egy http vagy https hivatkozást.');
      await save(
        pr
          ? {
              ...x,
              link: prLink(x),
              checks: exists && x.sha !== initial.sha ? checklist.map(() => false) : x.checks,
            }
          : x,
        rev,
      );
    } catch (e) {
      error((e as Error).message);
      wait(false);
    }
  };
  const sorted = data
    .filter((y) => y.kind === 'module')
    .sort((a, b) => a.title.localeCompare(b.title, 'hu'));
  const opts = (kind: string) =>
    data
      .filter((y) => y.kind === kind && (kind === 'pr' || y.mod === x.mod))
      .map((y) => [y.id, (kind === 'pr' ? y.category + ' #' + y.num + ' · ' : '') + y.title]);
  const changeModule = (mod: string) =>
    modify({ mod, version: data.find((y) => y.id === mod)?.version || '', task: '', pr: '' });
  return (
    <Dialog title={exists ? titles[k] + ' szerkesztése' : plus[k]} close={close}>
      <form noValidate onSubmit={apply}>
        <div className="pad formgrid">
          <div className="wide">
            {input(
              'title',
              mod
                ? 'Modul neve'
                : task
                  ? 'Feladat neve'
                  : test
                    ? 'Teszt neve'
                    : pr
                      ? 'PR címe'
                      : 'Cím',
              0,
              '',
              true,
            )}
          </div>
          {!mod && (
            <label className="wide">
              Modul *
              <Select
                value={x.mod}
                label="Modul"
                options={sorted.map((y) => [y.id, y.title])}
                onChange={changeModule}
                empty="Válassz modult"
                required
              />
            </label>
          )}
          <label>
            {pr ? 'GitHub-tár' : 'Típus'}
            <Select
              label="Típus"
              value={x.category}
              options={categories[k]}
              onChange={(category) => modify({ category })}
            />
          </label>
          {!test && (
            <label>
              Állapot
              <Select
                label="Állapot"
                value={x.status}
                options={statuses[k]}
                onChange={(status) => modify({ status })}
              />
            </label>
          )}
          {task && (
            <label>
              Prioritás
              <Select
                label="Prioritás"
                value={x.priority}
                options={priorities}
                onChange={(priority) => modify({ priority: priority as Item['priority'] })}
              />
            </label>
          )}
          {input('version', 'Verzió', 0, 'Pl. 0.3.0')}
          {pr && (
            <>
              {input('num', 'PR száma', 0, '1588', true)}
              {input('sha', 'Commitazonosító')}
              {exists && initial.sha !== x.sha && (
                <p className="wide notice">
                  A verzióváltás törli az ellenőrzőlista jelöléseit. Az előző futások megmaradnak a
                  naplóban.
                </p>
              )}
            </>
          )}
          {!mod && (
            <>
              {input('owner', 'Felelős')}
              {input('date', 'Határidő', 0, 'ÉÉÉÉ-HH-NN')}
            </>
          )}
          {(test || pr || k === 'doc') && (
            <label className="wide">
              Kapcsolódó feladat
              <Select
                label="Kapcsolódó feladat"
                options={opts('task')}
                value={x.task}
                onChange={(task) =>
                  modify({ task, pr: pr ? '' : data.find((y) => y.id === task)?.pr || x.pr })
                }
                empty="Nincs hozzárendelve"
              />
            </label>
          )}
          {!mod && !pr && (
            <label className="wide">
              Kapcsolódó PR
              <Select
                label="Kapcsolódó PR"
                options={opts('pr')}
                value={x.pr}
                onChange={(pr) => modify({ pr })}
                empty="Nincs hozzárendelve"
              />
            </label>
          )}
          {(task || test) && (
            <label className="line wide">
              <input
                type="checkbox"
                checked={x.reg}
                onChange={(e) => modify({ reg: e.target.checked })}
              />
              Regresszió követése
            </label>
          )}
          {input(
            'body',
            mod
              ? 'Célok'
              : test
                ? 'Tesztlépések vagy parancs'
                : k === 'doc'
                  ? 'Szükséges frissítés'
                  : 'Leírás',
            3,
          )}
          {mod && input('gap', 'Hiányosságok és ismert hibák', 2)}
          {input(
            'spec',
            test ? 'Elvárt eredmény' : mod ? 'Specifikáció' : 'Elfogadási feltételek',
            2,
          )}
          {!test && input('deps', 'Függőségek', 2)}
          {input('next', 'Következő lépés', 2)}
          {!pr && (
            <div className="wide">
              {input('link', 'Forrás vagy hivatkozás', 0, 'https://…', false, 'url')}
            </div>
          )}
          {input('note', 'Megjegyzés', 2)}
        </div>
        <Actions busy={busy} err={err} close={close} />
      </form>
    </Dialog>
  );
}
function Actions({ busy, err, close }: { busy: boolean; err: string; close: () => void }) {
  return (
    <div className="actions">
      {err && (
        <div className="err" role="alert">
          {err}
        </div>
      )}
      <button type="button" className="btn" onClick={close}>
        Mégse
      </button>
      <button className="btn primary" disabled={busy}>
        <Check size={17} />
        {busy ? 'Mentés…' : 'Mentés'}
      </button>
    </div>
  );
}
export function Result({ item: x, close, save }: { item: Row; close: () => void; save: Save }) {
  const isPR = x.kind === 'pr',
    probe = probes[x.id];
  const [guided, guide] = useState(!!probe),
    [values, valuesSet] = useState<string[]>(probe?.labels.map(() => '') || []);
  const computed = guided && probe ? evaluate(probe, values) : null;
  const [err, error] = useState(''),
    [busy, wait] = useState(false);
  const [r, set] = useState<Evidence>({
    title: isPR ? 'Studio CI/CD' : x.title,
    version: x.sha.slice(0, 7) || x.version,
    env: isPR ? 'GitHub Actions' : '',
    date: new Date().toLocaleDateString('sv-SE', { timeZone: 'Europe/Budapest' }),
    result: 'Sikeres',
    link: '',
    body: '',
  });
  const apply = async (e: FormEvent) => {
    e.preventDefault();
    wait(true);
    try {
      if (!validDate(r.date)) throw Error('A dátumot ÉÉÉÉ-HH-NN alakban add meg.');
      if (r.link && !/^https?:\/\//i.test(r.link))
        throw Error('A bizonyítékhoz adj meg http vagy https hivatkozást.');
      if (guided && !computed)
        throw Error('Ellenőrizd a megadott értékeket, vagy válts kézi rögzítésre.');
      if (!r.title.trim() || (!computed && !r.body.trim()) || !r.version.trim() || !r.env.trim())
        throw Error('Töltsd ki a mérés adatait.');
      const entry = computed
        ? { ...r, result: computed.result, body: computed.text + (r.body ? '\n' + r.body : '') }
        : r;
      await save({ ...x, runs: [...x.runs, entry], status: isPR ? x.status : entry.result }, x.rev);
    } catch (e) {
      error((e as Error).message);
      wait(false);
    }
  };
  return (
    <Dialog title={isPR ? 'CI/CD-futás rögzítése' : 'Teszteredmény rögzítése'} close={close}>
      <form noValidate onSubmit={apply}>
        <div className="pad formgrid">
          <h3 className="wide">{x.title}</h3>
          {isPR && (
            <label className="wide">
              Munkafolyamat neve *
              <input
                required
                maxLength={240}
                list="flows"
                value={r.title}
                onChange={(e) => set({ ...r, title: e.target.value })}
              />
              <datalist id="flows">
                {Array.from(new Set(x.runs.map((v) => v.title))).map((v) => (
                  <option key={v}>{v}</option>
                ))}
              </datalist>
              <small>
                Add meg a PR aktuális commitazonosítóját a verzió mezőben. A korábbi futások
                megmaradnak.
              </small>
            </label>
          )}
          {probe && (
            <div className="wide">
              <label className="line">
                <input type="checkbox" checked={guided} onChange={(e) => guide(e.target.checked)} />
                Kiértékelés a mért adatokból
              </label>
              {guided && (
                <div className="notice guide">
                  <p>{probe.description}</p>
                  {probe.labels.map((label, i) => {
                    const change = (v: string) =>
                      valuesSet(values.map((old, j) => (j === i ? v : old)));
                    return (
                      <label key={label}>
                        {label} *
                        {probe.method === 'yes' ? (
                          <Select
                            required
                            label={label}
                            options={['Igen', 'Nem']}
                            empty="Válassz"
                            value={values[i]}
                            onChange={change}
                          />
                        ) : (
                          <input
                            required
                            inputMode="decimal"
                            maxLength={24}
                            value={values[i]}
                            onChange={(e) => change(e.target.value)}
                          />
                        )}
                      </label>
                    );
                  })}
                  <p>{probe.expected}</p>
                  {computed && (
                    <div className="between">
                      <b>Kiértékelés</b>
                      <Badge s={computed.result} />
                    </div>
                  )}
                </div>
              )}
            </div>
          )}
          {!guided && (
            <label>
              Eredmény
              <Select
                label="Eredmény"
                options={
                  isPR
                    ? ['Sikeres', 'Sikertelen', 'Akadályozott', 'Fut', 'Megszakítva']
                    : statuses.test.slice(1)
                }
                value={r.result}
                onChange={(v) => set({ ...r, result: v as Evidence['result'] })}
              />
            </label>
          )}
          <label>
            Dátum *
            <input
              type="text"
              placeholder="ÉÉÉÉ-HH-NN"
              maxLength={10}
              required
              value={r.date}
              onChange={(e) => set({ ...r, date: e.target.value })}
            />
          </label>
          <label>
            Verzió vagy commit *
            <input
              required
              maxLength={240}
              value={r.version}
              onChange={(e) => set({ ...r, version: e.target.value })}
            />
          </label>
          <label>
            Környezet *
            <input
              required
              maxLength={240}
              placeholder="Pl. Windows 11, Firefox"
              value={r.env}
              onChange={(e) => set({ ...r, env: e.target.value })}
            />
          </label>
          <label className="wide">
            {guided ? 'További megfigyelés' : 'Megfigyelt eredmény és bizonyíték *'}
            <textarea
              rows={guided ? 2 : 4}
              maxLength={guided ? 5000 : 6000}
              required={!guided}
              placeholder="Mért értékek, eltérés, naplórészlet…"
              value={r.body}
              onChange={(e) => set({ ...r, body: e.target.value })}
            />
          </label>
          <label className="wide">
            Jegyzőkönyv vagy futás hivatkozása
            <input
              type="url"
              maxLength={1500}
              placeholder="https://…"
              value={r.link}
              onChange={(e) => set({ ...r, link: e.target.value })}
            />
          </label>
          <p className="sub wide">
            A mentett mérés megmarad. Helyesbítéshez rögzíts új eredményt. A kapcsolódó feladat
            állapota külön módosítható.
          </p>
        </div>
        <Actions busy={busy} err={err} close={close} />
      </form>
    </Dialog>
  );
}
