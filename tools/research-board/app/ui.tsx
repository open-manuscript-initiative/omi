import { useEffect, useRef, type ReactNode } from 'react';
import {
  X,
  Check,
  Circle,
  CircleCheck,
  CircleX,
  CircleDashed,
  CircleAlert,
  Bug,
  Wrench,
  NotebookPen,
  CodeXml,
  ListChecks,
  Feather,
  Image as ImageIcon,
  PenTool,
  Sigma,
  DraftingCompass,
  Boxes,
  FlaskConical,
  GitPullRequest,
  BookOpen,
  LayoutGrid,
  History,
  BookMarked,
  FileText,
  GitMerge,
  ClipboardCheck,
  ChevronDown,
  Minus,
  SquareCheckBig,
  TriangleAlert,
  ClipboardList,
  Beaker,
  Hammer,
} from 'lucide-react';
import { tint } from './Art';
import { featured, seed } from './seed';
import { priorities, type Item, type Row, type Kind, type Evidence } from './model';
export const titles = {
  task: 'Feladat',
  module: 'Modul',
  test: 'Teszt',
  pr: 'PR',
  doc: 'Dokumentum',
  log: 'Esemény',
};
export const pages = {
  task: 'Áttekintés',
  module: 'Modulok',
  test: 'Tesztek',
  pr: 'PR-ellenőrzés',
  doc: 'Dokumentáció',
  log: 'Változásnapló',
};
export const mainTitle = {
  ...pages,
  task: 'Kutatási modulok',
  module: 'Moduljegyzék',
  test: 'Tesztek és bizonyítékok',
};
export const glyphs = {
  task: LayoutGrid,
  module: Boxes,
  test: FlaskConical,
  pr: GitPullRequest,
  doc: BookOpen,
  log: History,
};
export type Page = keyof typeof pages;
export const plus = {
  task: 'Új feladat',
  module: 'Új modul',
  test: 'Új teszt',
  pr: 'PR felvétele',
  doc: 'Új dokumentum',
};
export const labelOf = (title: string) =>
  title === 'Paleográfia és kézírás-felismerés' ? 'Paleográfia és HTR' : title;
export const fmt = (s: string, time = false) =>
  s
    ? new Intl.DateTimeFormat('hu-HU', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        ...(time ? { hour: '2-digit', minute: '2-digit' } : {}),
        timeZone: 'Europe/Budapest',
      }).format(new Date(s))
    : '–';
const statusColors: Record<string, string> = {
  Nyitott: 'blue',
  Fut: 'blue',
  Folyamatban: 'blue',
  'Fejlesztés alatt': 'blue',
  Sikeres: 'green',
  Naprakész: 'green',
  Elérhető: 'green',
  Beolvasztva: 'purple',
  Lezárt: 'gray',
  Sikertelen: 'red',
  Javított: 'green',
  Akadályozott: 'gold',
  'Ellenőrzésre vár': 'gold',
  'Tesztelés alatt': 'gold',
  Frissítendő: 'gold',
  Megszakítva: 'gold',
};
export function Badge({ s }: { s: string }) {
  const c = statusColors[s] || 'gray',
    Icon =
      c === 'red'
        ? CircleX
        : s === 'Beolvasztva'
          ? GitMerge
          : c === 'gold'
            ? CircleAlert
            : c === 'green' || s === 'Lezárt'
              ? CircleCheck
              : c === 'blue'
                ? Circle
                : CircleDashed;
  return (
    <span className={'badge ' + c}>
      <Icon size={14} strokeWidth={2.2} />
      {s}
    </span>
  );
}
export function Priority({ p }: { p: string }) {
  return (
    <span className={'priority p' + priorities.indexOf(p)}>
      <span aria-hidden="true">
        <i />
        <i />
        <i />
      </span>
      {p}
    </span>
  );
}
export function ModuleIcon({ id }: { id: string }) {
  const Icon = [DraftingCompass, Feather, ImageIcon, PenTool, Sigma][featured.indexOf(id)] || Boxes;
  return (
    <span className="modIcon" style={tint(id)}>
      <Icon size={17} />
    </span>
  );
}
export function TypeIcon({ x }: { x: Item }) {
  const [Icon, c] =
    x.kind === 'module'
      ? ([Boxes, 'gray'] as const)
      : x.kind === 'pr'
        ? ([GitPullRequest, 'purple'] as const)
        : x.kind === 'test'
          ? x.category === 'Kézi'
            ? ([ClipboardCheck, 'blue'] as const)
            : ([FlaskConical, 'purple'] as const)
          : x.kind === 'doc'
            ? ([BookMarked, 'gold'] as const)
            : x.category === 'Hiba'
              ? ([Bug, 'red'] as const)
              : x.category === 'Fejlesztés'
                ? ([CodeXml, 'blue'] as const)
                : x.category === 'Dokumentáció'
                  ? ([FileText, 'purple'] as const)
                  : x.category === 'Hiányosság'
                    ? ([ListChecks, 'gold'] as const)
                    : x.category === 'Regresszió'
                      ? ([TriangleAlert, 'red'] as const)
                      : ([ClipboardCheck, 'gray'] as const);
  return (
    <span className={'typeIcon ' + c} title={x.category}>
      <Icon size={18} />
    </span>
  );
}
export function Select({
  value,
  onChange,
  options,
  label,
  empty,
  required = false,
}: {
  value: string;
  onChange: (v: string) => void;
  options: (string | string[])[];
  label: string;
  empty?: string;
  required?: boolean;
}) {
  return (
    <span className="selectBox">
      <select
        required={required}
        aria-label={label}
        value={value}
        onChange={(e) => onChange(e.target.value)}
      >
        {empty !== undefined && <option value="">{empty}</option>}
        {options.map((o) => {
          const [key, label] = typeof o === 'string' ? [o, o] : o;
          return (
            <option value={key} key={key}>
              {label}
            </option>
          );
        })}
      </select>
      <ChevronDown size={16} />
    </span>
  );
}
export function Dialog({
  title,
  close,
  children,
  drawer = false,
  small = false,
}: {
  title: string;
  close: () => void;
  children: ReactNode;
  drawer?: boolean;
  small?: boolean;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const el = ref.current!;
    el.showModal();
    return () => el.close();
  }, []);
  return (
    <dialog
      ref={ref}
      aria-label={title}
      className={drawer ? 'drawer' : small ? 'small' : ''}
      onCancel={(e) => {
        e.preventDefault();
        close();
      }}
      onClick={(e) => {
        if (e.target === ref.current) {
          const r = e.currentTarget.getBoundingClientRect();
          if (e.clientX < r.x || e.clientX > r.right || e.clientY < r.y || e.clientY > r.bottom)
            close();
        }
      }}
    >
      <div className="dialogBody">
        <div className="dialogHead">
          <strong>{title}</strong>
          <button className="icon" aria-label="Bezárás" onClick={close}>
            <X size={20} />
          </button>
        </div>
        {children}
      </div>
    </dialog>
  );
}
export function LinkOut({ href, children }: { href: string; children: ReactNode }) {
  return (
    <a className="link" href={href} target="_blank" rel="noopener noreferrer">
      {children}
    </a>
  );
}
export function Meta({ name, children }: { name: string; children: ReactNode }) {
  return (
    <div className="meta">
      <span>{name}</span>
      <div>{children || 'Nincs megadva'}</div>
    </div>
  );
}
export function Measurement({ r }: { r: Evidence }) {
  return (
    <div className="measurement">
      <div className="between">
        <b>{r.title}</b>
        <Badge s={r.result} />
      </div>
      <div className="sub">
        {fmt(r.date)} · {r.env} · {r.version}
      </div>
      <p>{r.body}</p>
      {r.link && <LinkOut href={r.link}>Bizonyíték megnyitása</LinkOut>}
    </div>
  );
}
export function events(items: Row[]) {
  return items
    .flatMap((x) => [
      ...x.log.map((e) => ({ ...e, x })),
      ...(x.rev === 0 || x.log.at(-1)?.action !== 'Létrehozás'
        ? [
            {
              x,
              at:
                x.kind === 'pr'
                  ? seed.find((i) => i.id === x.id)?.updated || x.updated
                  : x.kind === 'test' && seed.find((i) => i.id === x.id)?.runs.length
                    ? x.runs[0].date
                    : '2026-12-20T11:00:00Z',
              action:
                x.kind === 'pr'
                  ? 'Beolvasztás'
                  : x.kind === 'test' && seed.find((i) => i.id === x.id)?.runs.length
                    ? 'Korábbi mérés'
                    : 'Nyilvántartásba vétel',
              detail:
                x.kind === 'pr'
                  ? 'GitHub · #' + x.num
                  : x.kind === 'test' && seed.find((i) => i.id === x.id)?.runs.length
                    ? 'A PR-ban közölt eredmény'
                    : 'Kezdő adatok',
              before: '',
              after: x.log.at(-1)?.before || x.status,
            },
          ]
        : []),
    ])
    .sort((a, b) => Date.parse(b.at) - Date.parse(a.at));
}
export function HistoryList({
  items,
  open,
}: {
  items: ReturnType<typeof events>;
  open?: (x: Row) => void;
}) {
  return (
    <div className="events">
      {items.map(({ x, at, detail, before, after, action }, i) => (
        <div className="event" key={i}>
          <History size={17} />
          <div>
            <div className="sub">
              {fmt(at, at.length > 10)} · {titles[x.kind]}
            </div>
            {open && (
              <button className="textTitle" onClick={() => open(x)}>
                {x.title}
              </button>
            )}
            <div>
              {action} · {detail}
            </div>
            <div className="flex">
              {before && before !== after && (
                <>
                  <Badge s={before} />
                  <span className="sub">helyett</span>
                </>
              )}
              <Badge s={after} />
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}
