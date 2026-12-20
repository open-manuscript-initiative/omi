import { useState } from 'react';
import {
  ChevronRight,
  Pencil,
  Plus,
  Check,
  ClipboardCheck,
  History,
  GitPullRequest,
  TriangleAlert,
} from 'lucide-react';
import {
  Badge,
  Priority,
  Meta,
  Dialog,
  LinkOut,
  Measurement,
  events,
  HistoryList,
  ModuleIcon,
  fmt,
  plus,
  pages,
  titles,
  labelOf,
} from './ui';
import {
  ci,
  checklist,
  ciRuns,
  regression,
  relates,
  states,
  type Row,
  type Kind,
  type Item,
} from './model';
import type { Save } from './edit';
export function Detail({
  item: x,
  items,
  close,
  open,
  edit,
  create,
  measure,
  save,
  back,
}: {
  item: Row;
  items: Row[];
  close: () => void;
  open: (x: Row) => void;
  edit: () => void;
  create: (k: Kind, x: Row) => void;
  measure: () => void;
  save: Save;
  back?: () => void;
}) {
  const [err, setErr] = useState(''),
    [busy, wait] = useState(false),
    [tab, setTab] = useState('Adatlap');
  const module = items.find((i) => i.id === x.mod)!,
    mod = x.kind === 'module',
    test = x.kind === 'test',
    task = x.kind === 'task',
    pr = x.kind === 'pr';
  const children = items.filter(
    (i) =>
      i.id !== x.id &&
      (mod
        ? relates(i, x.id, items)
        : pr
          ? i.pr === x.id || i.id === x.task
          : i.task === x.id || i.id === x.pr || i.id === x.task),
  );
  const local = async (patch: Partial<Item>) => {
    wait(true);
    setErr('');
    try {
      await save({ ...x, ...patch }, x.rev);
    } catch (e) {
      setErr((e as Error).message);
    } finally {
      wait(false);
    }
  };
  const toggle = (i: number) => local({ checks: x.checks.map((v, n) => (n === i ? !v : v)) });
  const links = (k: Kind) => {
    const group = children.filter((i) => i.kind === k);
    return (
      <section className="related" key={k}>
        <div className="between">
          <h3>
            {k === 'task' ? 'Feladatok' : k === 'pr' ? 'PR-ek' : pages[k]} ({group.length})
          </h3>
          {(mod || pr || task) && !(pr && k === 'pr') && (
            <button className="textBtn" onClick={() => create(k, x)}>
              <Plus size={16} />
              {plus[k]}
            </button>
          )}
        </div>
        {group.length ? (
          group.map((i) => (
            <button key={i.id} className="linked" onClick={() => open(i)}>
              <span>
                {i.kind === 'pr' ? '#' + i.num + ' · ' : ''}
                {i.title}
              </span>
              <Badge s={i.status} />
              <ChevronRight size={16} />
            </button>
          ))
        ) : (
          <div className="sub">Nincs kapcsolódó bejegyzés.</div>
        )}
      </section>
    );
  };
  const hasProblem = pr && (ci(x) !== 'Sikeres' || children.some((i) => i.status === 'Sikertelen'));
  return (
    <Dialog drawer title={titles[x.kind] + ' részletei'} close={close}>
      <div className="pad">
        {back && (
          <button className="textBtn back" onClick={back}>
            Vissza az előző adatlapra
          </button>
        )}
        <div className="between">
          {!mod ? (
            <button className="textBtn" onClick={() => open(module)}>
              <ModuleIcon id={module.id} />
              {labelOf(module.title)}
            </button>
          ) : (
            <span className="flex">
              <ModuleIcon id={x.id} />
              {x.category}
            </span>
          )}
          <button className="btn compact" onClick={edit}>
            <Pencil size={15} />
            Szerkesztés
          </button>
        </div>
        <h2 className="itemTitle">
          {pr ? '#' + x.num + ' · ' : ''}
          {x.title}
        </h2>
        <div className="flex wrap">
          <Badge s={x.status} />
          {task && <Priority p={x.priority} />}
          {!mod && <span className="sub">{x.category}</span>}
          {regression(x) && <span className="tag">Regresszió</span>}
        </div>
        <div className="tabs drawerTabs">
          {['Adatlap', mod ? 'Munka és tesztek' : 'Kapcsolatok', 'Napló'].map((n) => (
            <button key={n} className={n === tab ? 'active' : ''} onClick={() => setTab(n)}>
              {n}
            </button>
          ))}
        </div>
        {err && (
          <p className="err" role="alert">
            {err}
          </p>
        )}
        {tab === 'Napló' ? (
          <HistoryList items={events([x])} />
        ) : tab !== 'Adatlap' ? (
          <>
            {(mod
              ? ['task', 'test', 'pr', 'doc']
              : pr
                ? ['task', 'test', 'doc']
                : task
                  ? ['test', 'pr', 'doc']
                  : (['task', 'pr'] as Kind[])
            ).map((k) => links(k as Kind))}
          </>
        ) : (
          <>
            {task && (
              <div className="statusSwitch">
                {states.map((s) => (
                  <button
                    key={s}
                    onClick={() => local({ status: s })}
                    className={s === x.status ? 'active' : ''}
                    disabled={busy || s === x.status}
                  >
                    {s}
                  </button>
                ))}
              </div>
            )}
            {x.next && (
              <div className="notice">
                <b>Következő lépés</b>
                <p>{x.next}</p>
              </div>
            )}
            {x.body && (
              <Meta name={mod ? 'Célok' : test ? 'Tesztlépések vagy parancs' : 'Leírás'}>
                {x.body}
              </Meta>
            )}
            {x.gap && <Meta name="Hiányosságok és ismert hibák">{x.gap}</Meta>}
            {x.spec && (
              <Meta
                name={test ? 'Elvárt eredmény' : mod ? 'Specifikáció' : 'Elfogadási feltételek'}
              >
                {x.spec}
              </Meta>
            )}
            {x.deps && <Meta name="Függőségek">{x.deps}</Meta>}
            <div className="facts">
              {x.version && <Meta name="Verzió">{x.version}</Meta>}
              {x.sha && (
                <Meta name="Commit">
                  <span title={x.sha}>{x.sha.slice(0, 12)}</span>
                </Meta>
              )}
              {x.owner && <Meta name="Felelős">{x.owner}</Meta>}
              {x.date && <Meta name="Határidő">{fmt(x.date)}</Meta>}
              <Meta name="Frissítve">{fmt(x.updated)}</Meta>
            </div>
            {x.link && (
              <LinkOut href={x.link}>
                {pr ? 'PR megtekintése a GitHubon' : 'Forrás megnyitása'}
              </LinkOut>
            )}
            {x.note && <Meta name="Megjegyzés">{x.note}</Meta>}
            {pr && (
              <section className="review">
                <div className="between">
                  <h3>PR-ellenőrzőlista</h3>
                  <span>
                    {x.checks.filter(Boolean).length} / {x.checks.length}
                  </span>
                </div>
                {hasProblem && (
                  <p className="alert">Van ellenőrizendő futás vagy sikertelen kapcsolódó tétel.</p>
                )}
                {checklist.map((c, i) => (
                  <label className="line" key={c}>
                    <input
                      disabled={busy}
                      type="checkbox"
                      checked={x.checks[i]}
                      onChange={() => toggle(i)}
                    />
                    {c}
                  </label>
                ))}
                <p className="sub">
                  A jelölések a saját ellenőrzésedet dokumentálják. Nem hagyják jóvá és nem
                  olvasztják be a PR-t.
                </p>
              </section>
            )}
            {(test || pr) && (
              <section className="runs">
                <div className="between">
                  <h3>{pr ? 'CI/CD-futások' : 'Teszteredmények'}</h3>
                  <button className="btn primary compact" onClick={measure}>
                    <Plus size={16} />
                    Eredmény rögzítése
                  </button>
                </div>
                {pr && (
                  <p className="sub">
                    Az összesítés a megadott commithoz tartozó legutóbbi rögzített futást használja
                    munkafolyamatonként. A fő CI sikere önmagában nem igazolja az éles telepítést.
                  </p>
                )}
                {x.runs.length ? (
                  [...x.runs].reverse().map((r, i) => <Measurement key={i} r={r} />)
                ) : (
                  <p className="sub">
                    Még nincs eredmény.{' '}
                    {test
                      ? 'Végezd el a próbát a megadott környezetben, majd rögzítsd a tapasztalatokat.'
                      : ''}
                  </p>
                )}
              </section>
            )}
            {mod && (
              <section className="quick">
                {(['task', 'test', 'pr', 'doc'] as Kind[]).map((k) => (
                  <button key={k} className="btn" onClick={() => create(k, x)}>
                    <Plus size={16} />
                    {plus[k]}
                  </button>
                ))}
              </section>
            )}
            {task && links('test')}
            {children.filter((y) => y.kind === 'pr' || y.kind === 'task').length > 0 && !mod && (
              <div className="related">
                {children
                  .filter((y) => y.kind === 'pr' || y.kind === 'task')
                  .map((y) => (
                    <button key={y.id} className="linked" onClick={() => open(y)}>
                      <span>
                        {y.kind === 'pr' ? '#' + y.num + ' · ' : ''}
                        {y.title}
                      </span>
                      <Badge s={y.status} />
                      <ChevronRight size={16} />
                    </button>
                  ))}
              </div>
            )}
          </>
        )}
      </div>
    </Dialog>
  );
}
