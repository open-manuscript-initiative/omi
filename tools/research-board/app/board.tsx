'use client';
import { useEffect, useMemo, useRef, useState, Fragment } from 'react';
import {
  CircleQuestionMark,
  Plus,
  Download,
  ChevronRight,
  ChevronLeft,
  ChevronDown,
  ChevronsUpDown,
  Search,
  SlidersHorizontal,
  GitPullRequest,
  History,
  Check,
  BookOpen,
  FileDown,
  FileJson,
  Sun,
  Moon,
  RefreshCw,
  X,
  ClipboardList,
  ExternalLink,
  TriangleAlert,
  SquareCheck,
  Menu,
  ClipboardCheck,
  FlaskConical,
  SquarePen,
} from 'lucide-react';
import { Art, Brand, tint } from './Art';
import { seed, featured, guide, github } from './seed';
import {
  ci,
  withoutMeta,
  regression,
  blank,
  relates,
  statuses,
  categories,
  priorities,
  type Item,
  type Kind,
  type Row,
} from './model';
import { loadData, persist, csv, download } from './persistence';
import {
  pages,
  glyphs,
  mainTitle,
  fmt,
  plus,
  titles,
  Priority,
  ModuleIcon,
  Badge,
  TypeIcon,
  Dialog,
  Select,
  LinkOut,
  events,
  HistoryList,
  labelOf,
  type Page,
} from './ui';
import { Editor, Result } from './edit';
import { Detail } from './detail';
const links: Record<Page, string> = {
  task: 'attekintes',
  module: 'modulok',
  test: 'tesztek',
  pr: 'pr-ellenorzes',
  doc: 'dokumentacio',
  log: 'valtozasnaplo',
};
const clean = {
  query: '',
  mod: '',
  status: '',
  cat: '',
  priority: '',
  reg: false,
  version: '',
  result: '',
  kind: '',
};
const length = 12;
const normalize = (s: string) =>
  s
    .toLocaleLowerCase('hu')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '');
function route() {
  const [slug, id] = location.hash.slice(1).split('/');
  return { page: (Object.keys(links) as Page[]).find((k) => links[k] === slug) || 'task', id };
}
export default function Board() {
  const [items, setItems] = useState<Row[]>(seed),
    [ready, setReady] = useState(false),
    [error, setError] = useState(''),
    [page, setPage] = useState<Page>('task');
  const [menu, setMenu] = useState(false);
  const [stack, setStack] = useState<string[]>([]),
    [panel, setPanel] = useState(''),
    [draft, setDraft] = useState<Item | null>(null),
    [filter, setFilter] = useState(clean),
    [filters, setFilters] = useState(false);
  const [dependencies, setDependencies] = useState(false);
  const [sort, setSort] = useState(''),
    [desc, reverse] = useState(false),
    [num, paginate] = useState(0),
    [dark, setDark] = useState(false),
    [toast, say] = useState('');
  const list = useRef<HTMLElement>(null);
  const get = (id: string) => items.find((y) => y.id === id);
  const active = get(stack.at(-1) || '');
  const byMod = (x: Item) => labelOf(get(x.mod)?.title || '');
  const PR = (x: Row) =>
    x.kind === 'pr' ? x : get(x.pr) || items.find((y) => y.kind === 'pr' && y.task === x.id);
  const reset = () => {
    setFilter(clean);
    paginate(0);
    setFilters(false);
    setSort('');
    reverse(false);
  };
  const patch = (p: Partial<typeof clean>) => {
    setFilter((v) => ({ ...v, ...p }));
    paginate(0);
  };
  const sync = async () => {
    setError('');
    try {
      const rows = await loadData();
      setItems(rows);
      setReady(true);
    } catch {
      setReady(false);
      setError(
        'A mentett adatok nem elérhetők. Csak a kiinduló vagy a korábban betöltött adatok láthatók.',
      );
    }
  };
  useEffect(() => {
    try {
      setDark(localStorage.getItem('omi.tema') === 'sotet');
    } catch {}
    const navigate = () => {
      setMenu(false);
      const r = route();
      setPage(r.page);
      setStack(r.id ? [r.id] : []);
      setPanel('');
      reset();
      window.scrollTo(0, 0);
    };
    navigate();
    void sync();
    window.addEventListener('hashchange', navigate);
    return () => window.removeEventListener('hashchange', navigate);
  }, []);
  useEffect(() => {
    if (!toast) return;
    const t = setTimeout(() => say(''), 2800);
    return () => clearTimeout(t);
  }, [toast]);
  useEffect(() => {
    document.documentElement.classList.toggle('dark', dark);
  }, [dark]);
  const show = (keys: string[]) => {
    setStack(keys);
    history.replaceState(null, '', '#' + links[page] + (keys.length ? '/' + keys.at(-1) : ''));
  };
  const open = (x: Row) => show([...stack, x.id]);
  const go = (dest: Page) => {
    setMenu(false);
    if (page === dest) {
      reset();
      show([]);
      window.scrollTo(0, 0);
    } else location.hash = links[dest];
  };
  function create(k: Kind, base?: Row) {
    const x = blank(k, k === 'module' ? '' : base?.mod || filter.mod);
    if (k === 'module') x.mod = x.id;
    if (k !== 'module') x.version = get(x.mod)?.version || '';
    if (base) {
      if (base.kind === 'pr') x.pr = base.id;
      else if (base.kind === 'task' && k === 'pr') x.task = base.id;
      else if (base.kind === 'task' && k !== 'pr') {
        x.task = base.id;
        x.pr = base.pr;
        x.version = base.version;
        if (k === 'test') {
          x.title = base.title;
          x.body = base.next;
          x.reg = regression(base);
        }
      }
    }
    setDraft(x);
    setPanel('edit');
  }
  async function save(x: Item, rev: number) {
    if (!ready) throw Error('A mentéshez előbb töltsd be a tárolt adatokat.');
    let row: Row;
    try {
      row = await persist(withoutMeta(x), rev);
    } catch (e) {
      if (e instanceof SyntaxError || e instanceof TypeError || e instanceof DOMException)
        throw Error(
          'A mentés nem érhető el. Ellenőrizd a kapcsolatot és a rendelkezésre álló tárhelyet.',
        );
      throw e;
    }
    setItems((prev) => [row, ...prev.filter((y) => y.id !== row.id)]);
    const isNew = !get(row.id);
    if (isNew) show([...stack, row.id]);
    setPanel('');
    say('A módosítás mentve.');
  }
  const mods = items
    .filter((x) => x.kind === 'module')
    .sort((a, b) => a.title.localeCompare(b.title, 'hu'));
  const tasks = items.filter((i) => i.kind === 'task');
  const keys = Object.keys(pages) as Page[];
  const { mod, query, cat, priority, reg, version, status, result, kind } = filter;
  const chosen =
    Number(!!mod) +
    Number(!!cat) +
    Number(!!priority) +
    Number(reg) +
    Number(!!version) +
    Number(!!result) +
    Number(!!kind);
  const matches = (x: Row) =>
    !query ||
    normalize(
      [
        x.title,
        x.body,
        x.category,
        x.status,
        x.next,
        x.version,
        x.deps,
        x.gap,
        x.spec,
        x.note,
        x.sha,
        x.owner,
        byMod(x),
        PR(x) ? '#' + PR(x)!.num : '',
        ...x.runs.map((r) => r.env + ' ' + r.body + ' ' + r.title + ' ' + r.version),
      ].join(' '),
    ).includes(normalize(query.trim()));
  const baseList = items.filter(
    (x) =>
      (page === 'log' ? !kind || kind === x.kind : page === x.kind) &&
      relates(x, mod, items) &&
      (!cat || cat === x.category) &&
      (!priority || priority === x.priority) &&
      (!reg || regression(x)) &&
      (!version || x.version === version) &&
      (!result || ci(x) === result) &&
      matches(x),
  );
  const filtered = baseList.filter((x) => !status || x.status === status);
  const log =
    page === 'log'
      ? events(baseList).filter((e) => !status || e.after === status || e.before === status)
      : [];
  const value = (x: Row, key: string) =>
    key === 'mod'
      ? byMod(x)
      : key === 'priority'
        ? priorities.indexOf(x.priority)
        : key === 'pr'
          ? Number(PR(x)?.num || 0)
          : key === 'ci'
            ? ci(x)
            : key === 'runs'
              ? x.runs.length
              : key === 'checks'
                ? x.checks.filter(Boolean).length
                : key === 'open'
                  ? tasks.filter((t) => t.mod === x.id && t.status !== 'Lezárt').length
                  : String(x[key as keyof Row]);
  const sorted = sort
    ? [...filtered].sort(
        (a, b) =>
          String(value(a, sort)).localeCompare(String(value(b, sort)), 'hu', { numeric: true }) *
          (desc ? -1 : 1),
      )
    : filtered;
  const count = page === 'log' ? log.length : sorted.length;
  const current = Math.min(num, Math.max(0, Math.ceil(count / length) - 1)),
    start = current * length;
  const entries = sorted.slice(start, start + length);
  const tabs = page === 'log' ? statuses.task : statuses[page];
  const titlesRow: Record<Kind, string[][]> = {
    task: [
      ['title', 'Feladat'],
      ['mod', 'Modul'],
      ['status', 'Állapot'],
      ['priority', 'Prioritás'],
      ['pr', 'PR'],
      ['updated', 'Frissítve'],
    ],
    module: dependencies
      ? [
          ['title', 'Modul'],
          ['version', 'Verzió'],
          ['deps', 'Függőségek'],
          ['open', 'Aktív feladat'],
        ]
      : [
          ['title', 'Modul'],
          ['category', 'Típus'],
          ['version', 'Verzió'],
          ['status', 'Állapot'],
          ['open', 'Aktív feladat'],
        ],
    test: [
      ['title', 'Teszt'],
      ['mod', 'Modul'],
      ['category', 'Típus'],
      ['status', 'Eredmény'],
      ['runs', 'Mérések'],
      ['pr', 'PR'],
    ],
    pr: [
      ['title', 'Módosítás'],
      ['mod', 'Modul'],
      ['status', 'Állapot'],
      ['ci', 'CI/CD'],
      ['checks', 'Ellenőrzés'],
      ['updated', 'Frissítve'],
    ],
    doc: [
      ['title', 'Dokumentum'],
      ['mod', 'Modul'],
      ['category', 'Típus'],
      ['status', 'Állapot'],
      ['version', 'Verzió'],
    ],
  };
  const output = (x: Row, k: string) => {
    switch (k) {
      case 'title':
        return (
          <button className="rowTitle" onClick={() => open(x)}>
            {page === 'module' ? <ModuleIcon id={x.id} /> : <TypeIcon x={x} />}
            <span>
              {page === 'pr' ? <b className="prText">#{x.num} </b> : null}
              {x.title}
              {x.kind === 'test' && regression(x) && <em>Regresszió</em>}
            </span>
          </button>
        );
      case 'mod':
        return (
          <button className="modName" onClick={() => open(get(x.mod)!)}>
            <ModuleIcon id={x.mod} />
            {byMod(x)}
          </button>
        );
      case 'status':
        return <Badge s={x.status} />;
      case 'priority':
        return <Priority p={x.priority} />;
      case 'ci':
        return <Badge s={ci(x)} />;
      case 'pr':
        return PR(x) ? (
          <button className="prNum" onClick={() => open(PR(x)!)}>
            <GitPullRequest size={15} />#{PR(x)!.num}
          </button>
        ) : (
          '–'
        );
      case 'checks':
        return (
          <span className="checkCount">
            <i>
              <b style={{ width: (100 * x.checks.filter(Boolean).length) / 6 + '%' }} />
            </i>
            {x.checks.filter(Boolean).length}/6
          </span>
        );
      case 'updated':
        return <span className="date">{fmt(x.updated)}</span>;
      default:
        return <>{value(x, k) === '' ? '–' : value(x, k)}</>;
    }
  };
  function exportList() {
    const rows =
      page === 'log'
        ? [
            [
              'Időpont',
              'Bejegyzés',
              'Modul',
              'Művelet',
              'Változás',
              'Korábbi állapot',
              'Új állapot',
            ],
            ...log.map((e) => [
              fmt(e.at, true),
              e.x.title,
              byMod(e.x),
              e.action,
              e.detail,
              e.before,
              e.after,
            ]),
          ]
        : [
            [
              'Megnevezés',
              'Modul',
              'Típus',
              'Állapot',
              'Verzió',
              'Felelős',
              'Határidő',
              'Prioritás',
              'PR',
              'CI/CD',
              'Függőségek',
              'Leírás',
              'Következő lépés',
              'Hivatkozás',
              'Frissítve',
              'Eredmények',
            ],
            ...sorted.map((x) => [
              x.title,
              byMod(x),
              x.category,
              x.status,
              x.version,
              x.owner,
              x.date,
              x.kind === 'task' ? x.priority : '',
              PR(x)?.num || '',
              PR(x) ? ci(PR(x)!) : '',
              x.deps,
              x.body,
              x.next,
              x.link,
              fmt(x.updated),
              x.runs
                .map((r) => [r.date, r.version, r.result, r.body, r.link].join(' · '))
                .join('\n'),
            ]),
          ];
    download('omi-' + links[page] + '.csv', csv(rows), 'text/csv;charset=utf-8');
    setPanel('');
  }
  const disabled = !ready || !!error;
  const buttons = (
    <div className="flex commands">
      <button className="btn" onClick={() => setPanel('export')}>
        <Download size={17} />
        Exportálás
      </button>
      {page !== 'log' && (
        <button className="btn primary" disabled={disabled} onClick={() => create(page)}>
          <Plus size={19} />
          {plus[page]}
        </button>
      )}
    </div>
  );
  const placeholder =
    page === 'task' ? 'Feladat keresése…' : page === 'module' ? 'Modul keresése…' : 'Keresés…';
  const toolbar = (
    <div className="toolbar">
      {page === 'module' && (
        <button
          className={'btn compact depButton ' + (dependencies ? 'chosen' : '')}
          aria-pressed={dependencies}
          onClick={() => setDependencies(!dependencies)}
        >
          <GitPullRequest size={16} />
          Függőségek
        </button>
      )}
      <label className="search">
        <Search size={17} />
        <input
          aria-label={placeholder}
          placeholder={placeholder}
          value={query}
          onChange={(e) => patch({ query: e.target.value })}
        />
        {query && (
          <button aria-label="Keresés törlése" onClick={() => patch({ query: '' })}>
            <X size={15} />
          </button>
        )}
      </label>
      <button
        className={'btn compact ' + (filters || chosen ? 'chosen' : '')}
        aria-expanded={filters}
        onClick={() => setFilters(!filters)}
      >
        <SlidersHorizontal size={16} />
        Szűrők{chosen ? ' (' + chosen + ')' : ''}
      </button>
    </div>
  );
  return (
    <>
      <header className="top">
        <div className="frame bar">
          <a
            href="https://openmanuscript.org/hu/"
            target="_top"
            className="brand"
            title="Open Manuscript Initiative"
          >
            <Brand />
            <span>
              OMI <b>Studio</b>
            </span>
          </a>
          <nav className={menu ? 'menuOpen' : ''} id="navigation">
            {keys.map((p) => {
              const Icon = glyphs[p];
              return (
                <button
                  key={p}
                  aria-current={page === p ? 'page' : undefined}
                  onClick={() => go(p)}
                >
                  <Icon size={17} />
                  {pages[p]}
                </button>
              );
            })}
          </nav>
          <div className="tools">
            <button
              className="icon mobileNav"
              aria-label="Menü"
              aria-expanded={menu}
              aria-controls="navigation"
              onClick={() => setMenu(!menu)}
            >
              {menu ? <X /> : <Menu />}
            </button>
            <button
              className="icon"
              title={dark ? 'Világos téma' : 'Sötét téma'}
              aria-label={dark ? 'Világos téma' : 'Sötét téma'}
              onClick={() => {
                setDark(!dark);
                try {
                  localStorage.setItem('omi.tema', dark ? 'vilagos' : 'sotet');
                } catch {}
              }}
            >
              {dark ? <Sun /> : <Moon />}
            </button>
            <button
              className="icon"
              title="Súgó és adatforrások"
              aria-label="Súgó és adatforrások"
              onClick={() => setPanel('help')}
            >
              <CircleQuestionMark />
            </button>
          </div>
        </div>
      </header>
      <main className="frame">
        {error && (
          <div className="alert between">
            {error}
            <button className="textBtn" onClick={sync}>
              Újrapróbálás
            </button>
          </div>
        )}
        <div className="heading">
          <div>
            <h1>{mainTitle[page]}</h1>
            {page !== 'task' && (
              <p className="sub">
                {
                  {
                    module: 'A beépített kutatási modulok és a kapcsolódó szerkesztői eszközök.',
                    test: 'Kézi próbák, automatizált ellenőrzések és a mérések előzményei.',
                    pr: 'A GitHubon rögzített állapot és a saját ellenőrzőlistád külön követhető.',
                    doc: 'Útmutatók, specifikációk és a szükséges frissítések.',
                    log: 'A korábbi mérések, beolvasztások és a munkatérben végzett módosítások.',
                  }[page]
                }
              </p>
            )}
          </div>
          {buttons}
        </div>
        {page === 'task' && (
          <section aria-label="Kiemelt modulok" className="cards">
            {featured.map((id) => {
              const x = get(id)!,
                a = tasks.filter((y) => y.mod === id),
                active = a.filter((y) => y.status !== 'Lezárt').length;
              return (
                <button className="card" key={id} style={tint(id)} onClick={() => open(x)}>
                  <Art id={id} />
                  <div className="cardbottom">
                    <div>
                      <strong>{labelOf(x.title)}</strong>
                      <span>{active} aktív feladat</span>
                    </div>
                    <ChevronRight size={18} />
                  </div>
                </button>
              );
            })}
          </section>
        )}
        <section ref={list} className={'work ' + page}>
          <div className="worktop">
            {page === 'task' ? (
              <h2>Munkalista</h2>
            ) : (
              <h2>
                {page === 'log'
                  ? 'Események'
                  : page === 'pr'
                    ? 'Kódmódosítások'
                    : page === 'module'
                      ? 'Összes modul'
                      : pages[page]}{' '}
                <span className="counter">{count}</span>
              </h2>
            )}
            {toolbar}
          </div>
          {filters && (
            <div className="filters">
              {page !== 'module' && (
                <Select
                  label="Modul szűrése"
                  options={mods.map((x) => [x.id, x.title])}
                  value={mod}
                  onChange={(mod) => patch({ mod })}
                  empty="Minden modul"
                />
              )}
              {page === 'log' ? (
                <Select
                  label="Bejegyzés típusa"
                  options={keys.filter((k) => k !== 'log').map((k) => [k, titles[k]])}
                  value={kind}
                  onChange={(kind) => patch({ kind })}
                  empty="Minden bejegyzés"
                />
              ) : (
                <Select
                  label="Típus szűrése"
                  options={categories[page]}
                  value={cat}
                  onChange={(cat) => patch({ cat })}
                  empty={page === 'pr' ? 'Minden tár' : 'Minden típus'}
                />
              )}
              {page === 'task' && (
                <Select
                  label="Prioritás szűrése"
                  value={priority}
                  options={priorities}
                  onChange={(priority) => patch({ priority })}
                  empty="Minden prioritás"
                />
              )}
              {page === 'pr' ? (
                <Select
                  label="CI/CD szűrése"
                  value={result}
                  options={[
                    'Sikeres',
                    'Sikertelen',
                    'Akadályozott',
                    'Fut',
                    'Megszakítva',
                    'Nincs adat',
                  ]}
                  onChange={(result) => patch({ result })}
                  empty="Minden CI/CD-eredmény"
                />
              ) : (
                <Select
                  label="Verzió szűrése"
                  options={Array.from(
                    new Set(
                      items
                        .filter((x) => page === 'log' || x.kind === page)
                        .map((x) => x.version)
                        .filter(Boolean),
                    ),
                  )}
                  value={version}
                  onChange={(version) => patch({ version })}
                  empty="Minden verzió"
                />
              )}
              {['task', 'test', 'log'].includes(page) && (
                <label className="line">
                  <input
                    type="checkbox"
                    checked={reg}
                    onChange={(e) => patch({ reg: e.target.checked })}
                  />
                  Regressziók
                </label>
              )}
              <button className="textBtn" onClick={reset}>
                Alaphelyzet
              </button>
            </div>
          )}
          <div className="tabs">
            {['', ...tabs].map((s) => {
              const n =
                page === 'log'
                  ? events(baseList).filter((e) => !s || [e.before, e.after].includes(s)).length
                  : baseList.filter((x) => !s || x.status === s).length;
              return (
                <button
                  key={s}
                  onClick={() => patch({ status: s })}
                  className={status === s ? 'active' : ''}
                  aria-pressed={status === s}
                >
                  {s || 'Összes'}
                  <span className="counter">{n}</span>
                </button>
              );
            })}
          </div>
          {count === 0 ? (
            <div className="empty">
              <Search />
              <b>Nincs találat</b>
              <button className="textBtn" onClick={reset}>
                Szűrés és keresés törlése
              </button>
            </div>
          ) : page === 'log' ? (
            <HistoryList items={log.slice(start, start + length)} open={open} />
          ) : (
            <div className="tableBox">
              <table>
                <thead>
                  <tr>
                    {titlesRow[page].map(([key, title]) => (
                      <th
                        key={key}
                        className={'col-' + key}
                        aria-sort={sort === key ? (desc ? 'descending' : 'ascending') : 'none'}
                      >
                        <button
                          onClick={() => {
                            setSort(key);
                            reverse(key === sort ? !desc : key === 'updated');
                            paginate(0);
                          }}
                        >
                          {title}
                          {sort === key ? (
                            <ChevronDown
                              size={14}
                              style={{ transform: desc ? '' : 'rotate(180deg)' }}
                            />
                          ) : key === 'updated' || key === 'title' ? (
                            <ChevronsUpDown size={13} />
                          ) : null}
                        </button>
                      </th>
                    ))}
                    <th aria-label="Részletek" />
                  </tr>
                </thead>
                <tbody>
                  {entries.map((x) => (
                    <tr
                      key={x.id}
                      onClick={(e) => {
                        if (!(e.target as Element).closest('button')) open(x);
                      }}
                    >
                      {titlesRow[page].map(([key, title]) => (
                        <td className={'col-' + key} data-label={title} key={key}>
                          {output(x, key)}
                        </td>
                      ))}
                      <td className="col-end">
                        <button
                          className="icon"
                          aria-label={'Részletek · ' + x.title}
                          onClick={() => open(x)}
                        >
                          <ChevronRight size={17} />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          <div className="pager">
            <span>
              {count ? start + 1 : 0}–{Math.min(start + length, count)} / {count}{' '}
              {page === 'log' ? 'esemény' : 'bejegyzés'}
            </span>
            <div className="flex">
              <button
                aria-label="Előző oldal"
                className="icon"
                disabled={!current}
                onClick={() => {
                  paginate(current - 1);
                  list.current?.scrollIntoView();
                }}
              >
                <ChevronLeft size={17} />
              </button>
              <span>
                {current + 1} / {Math.max(1, Math.ceil(count / length))}
              </span>
              <button
                aria-label="Következő oldal"
                className="icon"
                disabled={start + length >= count}
                onClick={() => {
                  paginate(current + 1);
                  list.current?.scrollIntoView();
                }}
              >
                <ChevronRight size={17} />
              </button>
            </div>
          </div>
        </section>
        <footer>
          <span>Mentés ebben a böngészőben · GitHub-adatok 2026. dec. 20.</span>
          <button className="textBtn" onClick={() => setPanel('help')}>
            Források és adatkezelés
          </button>
        </footer>
      </main>
      {active && !panel && (
        <Detail
          key={active.id}
          item={active}
          items={items}
          open={open}
          back={stack.length > 1 ? () => show(stack.slice(0, -1)) : undefined}
          save={save}
          close={() => show([])}
          create={create}
          measure={() => setPanel('result')}
          edit={() => {
            setDraft(withoutMeta(active));
            setPanel('edit');
          }}
        />
      )}
      {panel === 'edit' && draft && (
        <Editor
          initial={draft}
          data={items}
          rev={get(draft.id)?.rev || 0}
          close={() => setPanel('')}
          save={save}
        />
      )}
      {panel === 'result' && active && (
        <Result item={active} close={() => setPanel('')} save={save} />
      )}
      {panel === 'export' && (
        <Dialog small title="Adatok exportálása" close={() => setPanel('')}>
          <div className="pad">
            <button className="exportOption" onClick={exportList}>
              <FileDown />
              <span>
                <b>Szűrt lista mentése CSV-ként</b>
                <small>{count} bejegyzés a jelenlegi sorrendben, minden oldalról.</small>
              </span>
            </button>
            <button
              className="exportOption"
              onClick={() => {
                download(
                  'omi-modulok.json',
                  JSON.stringify({ format: 'omi-kutatas-1', items }, null, 2),
                  'application/json',
                );
                setPanel('');
              }}
            >
              <FileJson />
              <span>
                <b>Teljes nyilvántartás mentése</b>
                <small>JSON-fájl az összes adatlappal, méréssel és előzménnyel.</small>
              </span>
            </button>
          </div>
        </Dialog>
      )}
      {panel === 'help' && (
        <Dialog title="Súgó és adatforrások" close={() => setPanel('')}>
          <div className="pad help">
            <h3>A munkalista használata</h3>
            <p>
              A modul adatlapján módosíthatod a célokat, verziókat és függőségeket. Az aktív
              feladatok közé a nyitott, sikertelen és javított tételek tartoznak. A javított feladat
              az ellenőrzés után külön lezárható.
            </p>
            <h3>Tesztek és PR-ek</h3>
            <p>
              A próbákat a Stúdióban vagy a helyi tesztkörnyezetben végezd el. A vezetett próbák az
              általad megadott méréseket értékelik ki. A teszt adatlapján rögzítheted az eredményt
              és a bizonyítékot. A sikertelen újramérés korábbi siker után automatikusan megjelenik
              a regressziók között.
            </p>
            <p>
              A PR-ellenőrzőlistát te vezeted. A CI/CD-adatok a kiválasztott PR-ek fő
              Studio-futásait tartalmazzák, a #1525 esetében a külön Tauri-futást is. Az új
              eredményeket kézzel adhatod hozzá.
            </p>
            <h3>Források és adatkezelés</h3>
            <p>
              A 2026. december 20-i összeállítás 20 beépített modult és 3 kapcsolódó szerkesztői
              eszközt követ. A verziók a modulra, a profilra vagy a jelzett Studio-kiadásra
              vonatkoznak. A forráskód állapota eltérhet a telepített verziótól.
            </p>
            <p>
              A munkalista javasolt ellenőrzéseket és dokumentált előzményeket tartalmaz. A kezdeti
              mérési dátumok a kapcsolódó PR beolvasztásának napját jelölik. A státuszok a helyi
              nyilvántartásban érvényesek.
            </p>
            <p>
              A változtatásokat a böngésző helyben tárolja. A böngészőadatok törlése előtt készíts
              exportot. A felület nem ír a GitHubra, nem indít futtatást és nem módosít éles
              szolgáltatást.
            </p>
            <div className="flex wrap">
              <LinkOut href={guide}>Magyar útmutató</LinkOut>
              <LinkOut href={github + '/blob/main/src/modules/catalog.ts'}>Modulkatalógus</LinkOut>
              <LinkOut href={github + '/pulls'}>Studio PR-ek</LinkOut>
            </div>
          </div>
        </Dialog>
      )}
      {toast && !active && !panel && (
        <div role="status" className="toast">
          <Check size={18} />
          {toast}
        </div>
      )}
    </>
  );
}
