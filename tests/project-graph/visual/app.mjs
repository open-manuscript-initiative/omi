import { reviewLinkedReceipt, receiptLimit, linkedFileLimit } from '../../../scripts/review-linked-project-receipt.mjs';
import { watchDecisions } from 'studio-autosave';
import { recoverDecisions, previousAnswers, compareDecisions, takeDecisions, groupDecisions, takeGroup, maxDecisionFiles } from '../../../scripts/reconcile-graph-decisions.mjs';
import { changeDecision, applyEdits, checkpointLimits, saveCheckpoint, resumeCheckpoint }
  from '../../../scripts/graph-review-checkpoint.mjs';
import { prepare, sample, decode, limit } from './review.mjs';

const $ = id => document.getElementById(id);
function el(tag, text, cls) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}
const names = new Map(Object.entries({
  birthDate: 'Születési idő', birthPlace: 'Születési hely', deathDate: 'Halálozás ideje',
  deathPlace: 'Halálozás helye', label: 'Megnevezés', alternateNames: 'Névváltozatok',
  givenName: 'Utónév', familyName: 'Családnév', sex: 'Nem', source: 'Forrás', notes: 'Jegyzet',
  certainty: 'Bizonyosság', startDate: 'Kezdet', endDate: 'Befejezés', place: 'Hely',
  kind: 'Típus', from: 'Kezdőpont', to: 'Végpont', directed: 'Irányítottság',
  externalId: 'Külső azonosító', gephi: 'Gephi', familyId: 'Családazonosító', pedigree: 'Leszármazás',
}));
const certainty = new Map([['documented', 'Dokumentált'], ['probable', 'Valószínű'], ['uncertain', 'Bizonytalan']]);
const sides = { base: 'Közös alap', local: 'Saját változat', remote: 'Másik változat' };
const groups = { nodes: 'Csomópont', edges: 'Kapcsolat', imports: 'Import' };
const label = row => row.record.label || row.record.fileName || row.id;
function title({ fields, group }) {
  const [field, index] = fields;
  if (!fields.length) return groups[group] + ' egésze';
  if (fields.length === 1) return names.get(field) ?? field;
  if (field === 'gephi') return fields.join(' · ');
  if (field === 'from') return 'Kapcsolat és végpontok';
  return (field === 'source' ? 'Forrássor' : 'Névváltozat') + ' · ' + (Number(index) + 1) + '.';
}
function display(value, field) {
  if (value === undefined) return '∅ Hiányzik';
  if (value === '') return '„” (üres)';
  if (field === 'certainty' && certainty.has(value)) return certainty.get(value);
  return typeof value === 'string' ? value : JSON.stringify(value, null, 2);
}
function highlight(node, base, current) {
  // Compare Unicode code points so supplementary characters are never split.
  if (base === current) {
    node.textContent = current;
    return;
  }
  const a = Array.from(base), b = Array.from(current);
  let start = 0, end = 0;
  while (start < Math.min(a.length, b.length) && a[start] === b[start]) start++;
  while (end < Math.min(a.length, b.length) - start && a.at(-1 - end) === b.at(-1 - end)) end++;
  const diff = b.slice(start, b.length - end).join('');
  node.append(b.slice(0, start).join(''), diff ? el('mark', diff) :
    el('del', a.slice(start, a.length - end).join('')), b.slice(b.length - end).join(''));
}
const errors = new Map(Object.entries({
  FILE_COUNT: 'Legfeljebb 8 döntésfájlt válassz.',
  INVALID_CHECKPOINT: 'A döntésfájl szerkezete vagy verziója nem megfelelő.',
  CHECKPOINT_DAMAGED: 'Az ellenőrzőösszeg eltér. A döntésfájl megváltozott vagy megsérült.',
  CHECKPOINT_LIMIT: 'A döntésfájl túl nagy.',
  SOURCE_MODE_MISMATCH: 'Eltér a forrássorok kezelése. Nyisd meg a három változatot az eredeti beállítással.',
  REVIEW_MISMATCH: 'Ez a döntésfájl másik összevetéshez készült. Ellenőrizd a három változatot és a sorrendjüket.',
  CONFLICT_MISMATCH: 'A mentett ütközések eltérnek a jelenlegiektől.',
  PARENT_CYCLE: 'A szülői kapcsolatok kört alkotnának.',
  DANGLING_EDGE: 'Egy kapcsolat hiányzó csomópontra mutatna.',
  DUPLICATE_RELATION: 'Ugyanaz a kapcsolat kétszer szerepelne.',
  INCOMPATIBLE_ENDPOINT: 'A kapcsolat végpontja nem megfelelő típusú.',
  NEW_ID_COLLISION: 'A két új bejegyzés azonos azonosítót használ.',
  RESOURCE_LIMIT: 'A fájl meghaladja a feldolgozási korlátot.',
  GRAPH_TARGET_REQUIRED: 'Egy beágyazott gráfot tartalmazó kutatási projekt szükséges.',
  UNREVIEWED_BYTES: 'A gráfon és az időbélyegen kívül a fájl tartalma vagy formázása is változott.',
  PROJECT_MISMATCH: 'Eltérő projektazonosítók.',
  UNRELATED_CHANGE: 'A gráfon kívül a projekt más része is megváltozott.',
}));
function problem(code) {
  const info = errors.get(code) ?? 'Az összevezetés nem ellenőrizhető.';
  return /^[A-Z_]+$/.test(code ?? '') ? info + ' (' + code + ')' : info;
}

let review, cursor, choices, past, future, output, previous;

let localSave;
function startAutosave(current) {
  localSave = undefined;
  $('autosave').textContent = '';
  $('inspectLocal').hidden = $('deleteLocal').hidden = true;
  if (!current.cards.length || current.cards.length > checkpointLimits.slots) return;
  const messages = {
    checking: 'Helyi mentés keresése…',
    ready: 'A döntéseket automatikusan mentjük ebben a böngészőben 7 napra.',
    saving: 'Helyi mentés folyamatban…',
    saved: 'Döntések mentve 7 napra ezen az eszközön.',
    pending: 'Van helyi mentés. A helyreállításig vagy törlésig az automatikus mentés szünetel.',
    changed: 'Másik ablakban változott a mentés. Mentsd fájlba a döntéseket, majd nyisd újra az összevetést.',
    failed: 'A helyi mentés nem érhető el. Mentsd fájlba a döntéseket.',
  };
  localSave = watchDecisions(Promise.resolve({
    scope: 'offline:' + current.context.reviewId, lines: current.context.sourceLines,
    encode: state => decode(saveCheckpoint(current.context, state)),
  }), ({ kind, time }) => {
    if (review !== current) return;
    $('autosave').textContent = messages[kind] + (time && ['pending', 'saved'].includes(kind)
      ? ' ' + new Date(time).toLocaleString('hu-HU') : '');
    $('inspectLocal').hidden = kind !== 'pending';
    $('deleteLocal').hidden = kind !== 'pending' && kind !== 'saved';
  });
}
function persist() {
  if (past.length || future.length || choices.some(Boolean))
    localSave?.save({ cursor, choices: choices.slice(), past: past.slice(), future: future.slice() });
}
$('deleteLocal').onclick = () => {
  if (confirm('Törlöd a helyi mentést és az előzményeit? A jelenlegi döntéseid megmaradnak. A következő módosítással új mentés indul.'))
    void localSave.discard();
};

function start(data, lines, demo) {
  activate(prepare(data, lines), demo);
}
function activate(next, demo, suggestions) {
  review = next;
  startAutosave(review);
  const lines = review.context.sourceLines;
  previous = suggestions;
  $('previousAnswers').hidden = !previous?.eligible;
  const tooMany = review.cards.length > checkpointLimits.slots;
  $('session').hidden = !review.cards.length;
  $('recover').disabled = $('refresh').disabled = $('checkpoint').disabled = $('resume').disabled = tooMany;
  $('hint').textContent = tooMany ? 'Döntésfájl legfeljebb 4096 ütközéshez készíthető.'
    : demo ? 'A mentett döntéseket a mintaprojekttel később is kipróbálhatod.'
    : 'A folytatáshoz őrizd meg mindhárom eredeti fájlt is.';
  $('saved').textContent = '';
  cursor = 0;
  choices = Array(review.cards.length).fill(null);
  past = [];
  future = [];
  $('project').textContent = (demo ? 'Mintaprojekt · ' : '') + review.title + (lines ? ' · Soronkénti források' : '');
  $('list').replaceChildren();
  review.cards.forEach((card, i) => {
    const button = el('button');
    button.append(el('i'), el('b', title(card)), el('small', label(card)));
    button.onclick = () => select(i);
    $('list').append(button);
  });
  render();
}

// A reset is a single undoable action. Store only changed slots.
function act(choice) {
  const action = changeDecision(choices, cursor, choice);
  if (!action.edits.length) return;
  future = [];
  if (past.length === checkpointLimits.actions) past.shift();
  apply(action, false);
}
function apply(action, undo) {
  if (!action) return;
  $('saved').textContent = '';
  applyEdits(choices, action, undo);
  (undo ? future : past).push(action);
  cursor = action.cursor;
  render();
}
$('undo').onclick = () => apply(past.pop(), true);
$('redo').onclick = () => apply(future.pop(), false);
$('clear').onclick = () => act(null);
$('reset').onclick = () => act('reset');
document.addEventListener('keydown', e => {
  if (document.querySelector('dialog[open]') || !(e.ctrlKey || e.metaKey) || e.altKey) return;
  const key = e.key.toLowerCase();
  if (key !== 'z' && key !== 'y') return;
  e.preventDefault();
  $(key === 'y' || e.shiftKey ? 'redo' : 'undo').click();
});
function select(i) {
  cursor = i;
  persist();
  comparison();
}
function comparison() {
  const card = review.cards[cursor];
  const next = choices.indexOf(null, cursor + 1);
  const target = next === -1 ? choices.indexOf(null) : next;
  $('next').disabled = target < 0 || target === cursor;
  $('next').onclick = () => select(target);
  $('clear').disabled = !choices[cursor];
  $('options').replaceChildren();
  if (!card) {
    $('field').textContent = 'Nincs ütközés';
    $('feedback').textContent = 'A változatok automatikusan összevezethetők.';
    $('entity').textContent = '';
    return;
  }
  Array.from($('list').children).forEach((button, i) => {
    button.setAttribute('aria-current', String(i === cursor));
    button.classList.toggle('done', !!choices[i]);
    button.firstChild.textContent = choices[i] ? '✓' : i + 1;
    button.title = choices[i] ? sides[choices[i]] : 'Nyitott';
  });
  const active = $('list').children[cursor];
  const bounds = $('list').getBoundingClientRect(), rect = active.getBoundingClientRect();
  if (rect.left < bounds.left || rect.right > bounds.right) $('list').scrollLeft += rect.left - bounds.left - 3;
  if (rect.top < bounds.top || rect.bottom > bounds.bottom) $('list').scrollTop += rect.top - bounds.top - 3;
  $('entity').textContent = label(card) + ' · ' + groups[card.group] + ' / ' + card.id;
  $('field').textContent = title(card);
  $('feedback').textContent = choices[cursor] ? 'Kiválasztva · ' + sides[choices[cursor]]
    : card.reason === 'delete-edit' ? 'Az egyik fél törölte, a másik módosította.' : 'Mindkét fél módosította ezt az értéket.';
  const values = card.values.map(x => display(x, card.fields[0]));
  if (values[1] === values[2])
    $('feedback').textContent += ' Az értékek megjelenítve azonosak. Ellenőrizd a JSON-formátumot.';
  for (const [i, side] of ['base', 'local', 'remote'].entries()) {
    const selected = choices[cursor] === side;
    const box = el('div', undefined, 'option ' + side + (selected ? ' selected' : ''));
    const value = el('div', undefined, 'value' + (values[i].length < 38 ? ' short' : ''));
    box.append(el('div', sides[side], 'tag'), value);
    if (!i) value.textContent = values[i];
    else {
      highlight(value, values[0], values[i]);
      const button = el('button', selected ? '✓ Kiválasztva' : card.values[i] === undefined
        ? 'Törlés elfogadása' : i === 1 ? 'Saját választása' : 'Másik választása');
      button.setAttribute('aria-pressed', String(selected));
      button.onclick = () => act(side);
      box.append(button);
    }
    $('options').append(box);
  }
}

function table(iterator) {
  const grid = el('table'), body = el('tbody'), head = grid.createTHead().insertRow();
  for (const name of ['Adat', 'Közös alap', 'Összevezetve', 'Döntés']) head.append(el('th', name));
  grid.append(body);
  const more = el('button', 'További változások');
  more.id = 'more';
  let row = iterator.next();
  if (row.done) return $('changes').append(el('p', 'A gráf adatai megegyeznek.'));
  function append() {
    for (let count = 0; count < 40 && !row.done; count++, row = iterator.next()) {
      const item = row.value;
      const { field, old, result, affected } = item;
      const tr = body.insertRow();
      const cell = tr.insertCell();
      cell.append(label(item), el('small', names.get(field) ?? field ?? groups[item.group]));
      const before = display(old, field), after = display(result, field);
      const oldCell = tr.insertCell(), newCell = tr.insertCell();
      oldCell.append(el('div', before));
      newCell.append(el('div', after));
      const selected = new Set(affected.map(i => choices[i]));
      const pending = selected.has(null);
      const status = pending ? 'Ideiglenes' : !affected.length ? 'Automatikus'
        : selected.size === 1 ? sides[choices[affected[0]]] : 'Vegyes';
      tr.insertCell().append(el('span', status, 'badge' + (pending ? ' pending' : '')));
    }
    more.hidden = row.done;
  }
  more.onclick = append;
  $('changes').append(grid, more);
  append();
}

function render() {
  persist();
  output = undefined;
  $('save').disabled = $('full').disabled = true;
  $('changes').replaceChildren();
  $('raw').textContent = '';
  const count = choices.filter(Boolean).length;
  const remaining = choices.length - count;
  $('counter').textContent = count + ' / ' + choices.length;
  $('progress').max = choices.length || 1;
  $('progress').value = choices.length ? count : 1;
  $('undo').disabled = !past.length;
  $('redo').disabled = !future.length;
  $('reset').disabled = !count;
  const focused = document.activeElement.closest('.option');
  comparison();
  if (focused) document.querySelector(focused.classList.contains('local') ? '.local button' : '.remote button')?.focus({ preventScroll: true });
  const status = $('status');
  try {
    const proposal = review.preview(choices);
    if (!proposal.bytes) throw new Error(proposal.code);
    table(proposal.changes);
    output = proposal.bytes;
    $('full').disabled = false;
    $('save').disabled = !!remaining;
    status.className = remaining ? '' : 'ready';
    status.textContent = remaining ? remaining + ' nyitott döntés. Ezeknél átmenetileg a másik változat látszik.'
      : 'Az összevezetés ellenőrzése sikerült. A másolat letölthető.';
  } catch (error) {
    status.className = 'error';
    status.textContent = problem(error.message) + ' Módosítsd a döntéseket az előnézethez.';
  }
}
$('full').onclick = () => {
  $('notice').textContent = $('status').textContent;
  $('raw').textContent = decode(output);
  $('json').showModal();
};
$('close').onclick = () => $('json').close();
function download(bytes, name) {
  const link = el('a');
  link.href = URL.createObjectURL(new Blob([bytes], { type: 'application/json' }));
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 30000);
}
$('save').onclick = () => {
  if (output && !choices.includes(null)) download(output, 'OMI-osszevezetett-projekt.json');
};
$('checkpoint').onclick = () => {
  try {
    const bytes = saveCheckpoint(review.context, { choices, cursor, past, future });
    download(bytes, 'OMI-dontesek.json');
    $('saved').className = '';
    $('saved').textContent = 'Döntésfájl letöltése elindítva. Az előzményeket kezeld bizalmasan.';
  } catch (error) {
    $('saved').className = 'error';
    $('saved').textContent = problem(error.message);
  }
};

$('saveCopy').onclick = () => {
  if (window.confirm('Ez a külön másolat a másik változat teljes tartalmát megőrzi, a bizalmas jegyzetekkel és az importált adatokkal együtt. Biztonságos helyre mented a döntések mellé?'))
    download(review.remoteCopy(), 'OMI-remote.json');
};

let replacement;
function clearRevision() {
  replacement = undefined;
  $('revisionSummary').textContent = $('revisionError').textContent = '';
  $('revisionAccept').disabled = true;
}
$('refresh').onclick = () => {
  clearRevision();
  $('revision').showModal();
};
$('revisionCancel').onclick = () => $('revision').close();
$('revision').onclose = () => {
  $('revisionFile').value = '';
  clearRevision();
};
$('revisionFile').onchange = async event => {
  clearRevision();
  const input = event.target;
  const file = input.files[0];
  if (!file) return;
  const current = review;
  const active = () => $('revision').open && review === current && input.files[0] === file;
  try {
    if (file.size > limit) throw new Error('RESOURCE_LIMIT');
    const bytes = new Uint8Array(await file.arrayBuffer());
    if (!active()) return;
    const next = current.refresh(bytes);
    if (next.context.reviewId === current.context.reviewId) {
      $('revisionSummary').textContent = 'A másik változat nem módosult.';
      return;
    }
    const suggestions = previousAnswers(current.cards, next.cards, choices);
    $('revisionSummary').textContent = 'Ütközések: ' + next.cards.length +
      ' · Átvehető korábbi válaszok: ' + suggestions.eligible +
      ' · Módosult vagy megszűnt kérdések: ' + suggestions.excluded;
    replacement = { next, suggestions, active };
    $('revisionAccept').disabled = false;
  } catch (error) {
    if (active()) $('revisionError').textContent = problem(error.code ?? error.message) +
      ' A korábbi összevetés maradt megnyitva.';
  }
};
$('revisionAccept').onclick = () => {
  if (!replacement?.active()) return;
  activate(replacement.next, false, replacement.suggestions);
  $('revision').close();
};

let candidate;
function clearCandidate() {
  candidate = undefined;
  $('recovered').hidden = true;
  $('fileNames').replaceChildren();
  $('groupInfo').hidden = true;
  selection = decisionDiff = undefined;
  $('proposals').replaceChildren();
  displayMode(false);
  $('accept').disabled = true;
  $('summary').hidden = true;
  $('resumeError').textContent = '';
}
$('resume').onclick = () => {
  clearCandidate();
  $('resumeFile').value = '';
  $('restore').showModal();
};
$('leave').onclick = () => $('restore').close();
$('restore').onclose = () => {
  $('resumeFile').value = '';
  clearCandidate();
};
$('resumeFile').onchange = async event => {
  clearCandidate();
  const input = event.target;
  const files = Array.from(input.files);
  if (!files.length) return;
  const current = review;
  const active = () => $('restore').open && review === current && files.length === input.files.length &&
    files.every((file, i) => file === input.files[i]);
  try {
    if (files.length > maxDecisionFiles) throw new Error('FILE_COUNT');
    if (files.some(file => file.size > checkpointLimits.bytes)) throw new Error('CHECKPOINT_LIMIT');
    const vectors = [];
    let next;
    for (const file of files) {
      const bytes = new Uint8Array(await file.arrayBuffer());
      if (!active()) return;
      next = resumeCheckpoint(review.context, bytes);
      vectors.push(next.choices);
    }
    if (files.length > 1) {
      compareGroup(files, vectors);
      return;
    }
    summarize(next);
  } catch (error) {
    if (active()) $('resumeError').textContent = problem(error.code ?? error.message) + ' A döntéseid változatlanok.';
  }
};
function summarize(next) {
  const proposal = review.preview(next.choices);
  const decided = next.choices.filter(Boolean).length;
  $('totals').textContent = decided + ' / ' + next.choices.length + ' döntés · ' +
    next.past.length + ' visszavonható és ' + next.future.length + ' megismételhető lépés';
  $('restoredStatus').textContent = !proposal.bytes ? problem(proposal.code) + ' A döntések betöltés után javíthatók.'
    : decided === next.choices.length ? 'Az előnézet ellenőrzése sikerült. Letöltés előtt nézd át az eredményt.'
    : 'A nyitott kérdéseket betöltés után folytathatod.';
  candidate = next;
  $('summary').hidden = false;
  $('accept').disabled = false;
}
$('inspectLocal').onclick = async () => {
  const active = localSave;
  clearCandidate();
  $('restore').showModal();
  $('restoreTitle').textContent = 'Helyi mentés áttekintése';
  $('fileChoice').hidden = true;
  try {
    const bytes = await active.inspect();
    if (localSave !== active || !$('restore').open || !$('fileChoice').hidden) return;
    summarize(resumeCheckpoint(review.context, bytes));
    candidate.automatic = active;
  } catch {
    $('resumeError').textContent = 'A helyi mentés sérült vagy megváltozott. A döntéseid változatlanok.';
  }
};
function compareGroup(files, vectors) {
  const { manual, unanimous } = groupDecisions(choices, vectors);
  candidate = { vectors };
  decisionDiff = { disputed: manual, available: [...unanimous.keys()], unanimous };
  $('fileNames').replaceChildren(...files.map(file => {
    const name = el('li');
    name.append(el('bdi', file.name));
    return name;
  }));
  $('breakdown').textContent = 'Egyenként eldöntendő: ' + manual.length +
    ' · Egyhangú válasz nyitott kérdésre: ' + unanimous.size;
  selection = new Map();
  page = 0;
  displayMode(true);
  showRows();
}

const recovery = $('recovery'), copyInput = $('recoveryCopy'), checkpointInput = $('recoveryFiles');
function resetRecovery() {
  $('recoveryError').textContent = '';
  $('recoveryCheck').disabled = !copyInput.files.length || !checkpointInput.files.length;
}
$('recover').onclick = () => {
  resetRecovery();
  recovery.showModal();
};
$('recoveryCancel').onclick = () => recovery.close();
recovery.onclose = () => {
  copyInput.value = checkpointInput.value = '';
  resetRecovery();
};
copyInput.onchange = checkpointInput.onchange = resetRecovery;
$('recoveryCheck').onclick = async () => {
  const copy = copyInput.files[0], files = Array.from(checkpointInput.files);
  const current = review;
  const active = () => recovery.open && review === current && copyInput.files[0] === copy &&
    checkpointInput.files.length === files.length && files.every((file, i) => checkpointInput.files[i] === file);
  if (!copy || !files.length) return;
  $('recoveryCheck').disabled = true;
  try {
    if (files.length > maxDecisionFiles) throw new Error('FILE_COUNT');
    if (copy.size > limit) throw new Error('RESOURCE_LIMIT');
    if (files.some(file => file.size > checkpointLimits.bytes)) throw new Error('CHECKPOINT_LIMIT');
    const [remote, ...checkpoints] = await Promise.all([copy, ...files].map(async file =>
      new Uint8Array(await file.arrayBuffer())));
    if (!active()) return;
    const { vectors, eligible, excluded } = recoverDecisions(current, remote, checkpoints);
    clearCandidate();
    if (files.length === 1) {
      candidate = { previous: true, choices: vectors[0] };
      compare();
    } else compareGroup(files, vectors);
    $('recovered').textContent = 'Átvehető korábbi válaszok: ' + eligible +
      ' · Módosult vagy megszűnt kérdések: ' + excluded;
    $('recovered').hidden = false;
    recovery.close();
    $('restore').showModal();
  } catch (error) {
    if (active()) {
      $('recoveryError').textContent = problem(error.code ?? error.message) + ' A döntéseid változatlanok.';
      $('recoveryCheck').disabled = false;
    }
  }
};
let decisionDiff, page, selection;
const perPage = 20;
function displayMode(compare) {
  $('restoreTitle').textContent = candidate?.previous ? 'Korábbi válaszok áttekintése' : compare ? 'Döntések összevetése' : 'Összevetés folytatása';
  $('fileChoice').hidden = compare || !!candidate?.automatic;
  $('summary').hidden = compare;
  if (!compare && candidate?.automatic) $('restoreTitle').textContent = 'Helyi mentés áttekintése';
  $('take').hidden = !compare;
  $('back').hidden = !compare || !!candidate?.vectors || !!candidate?.previous;
  $('groupInfo').hidden = !candidate?.vectors;
  $('fill').textContent = candidate?.vectors ? 'Egyhangú válaszok kijelölése' : 'Csak a nyitottak kijelölése';
  $('restore').scrollTop = 0;
  $('accept').hidden = compare;
  $('selective').hidden = !compare;
}
$('back').onclick = () => displayMode(false);
$('previousAnswers').onclick = () => {
  if (!previous?.eligible) return;
  clearCandidate();
  candidate = { previous: true, choices: previous.choices };
  compare();
  $('restore').showModal();
};
$('compare').onclick = compare;
function compare() {
  decisionDiff = compareDecisions(choices, candidate.choices);
  const { available, disputed, agreed, retained } = decisionDiff;
  $('breakdown').textContent = 'Eltérő: ' + disputed.length + ' · Új válasz: ' + available.length +
    ' · Azonos: ' + agreed + ' · Csak itt eldöntött: ' + retained;
  selection = new Set();
  page = 0;
  displayMode(true);
  showRows();
}
function plannedDecisions() {
  return candidate.vectors ? takeGroup({ choices, past }, candidate.vectors, selection)
    : takeDecisions({ choices, past }, candidate.choices, selection);
}
function showSelection() {
  const tooMany = selection.size > checkpointLimits.actions;
  $('take').disabled = !selection.size || tooMany;
  $('unpick').disabled = !selection.size;
  $('fill').disabled = !decisionDiff.available.length;
  let status = 'Kijelölve: ' + selection.size;
  if (tooMany) status += ' · Egyszerre legfeljebb 1024 döntés vehető át.';
  else if (selection.size) {
    const planned = plannedDecisions();
    const preview = review.preview(planned.choices);
    const open = planned.choices.filter(v => !v).length;
    status += ' · Nyitva marad: ' + open;
    if (!preview.bytes) {
      status += ' · ' + problem(preview.code);
      if (!open) $('take').disabled = true;
    } else if (!open) status += ' · Érvényes gráf';
  }
  $('selected').textContent = status;
}
function syncButtons() {
  for (const button of $('proposals').querySelectorAll('button[data-side]')) {
    const chosen = selection.get(Number(button.dataset.index)) === button.dataset.side;
    button.setAttribute('aria-pressed', String(chosen));
  }
}
function groupRow(i, heading, value) {
  const box = el('fieldset');
  box.append(el('legend', heading), el('p', 'Jelenleg: ' + value(choices[i])));
  for (const side of ['local', 'remote', null]) {
    const ids = candidate.vectors.flatMap((v, n) => v[i] === side ? [n + 1] : []);
    if (!ids.length) continue;
    const caption = 'Fájl ' + ids.join(', ') + ' · ' + value(side);
    if (!side || side === choices[i]) {
      box.append(el('small', caption));
      continue;
    }
    const button = el('button', caption);
    button.dataset.side = side;
    button.dataset.index = i;
    button.onclick = () => {
      if (selection.get(i) === side) selection.delete(i);
      else selection.set(i, side);
      syncButtons();
      showSelection();
    };
    box.append(button);
  }
  return box;
}
function showRows() {
  const indices = [...decisionDiff.disputed, ...decisionDiff.available];
  const size = Math.ceil(indices.length / perPage);
  $('pages').hidden = size <= 1;
  $('page').textContent = (page + 1) + ' / ' + size;
  $('previous').disabled = !page;
  $('following').disabled = page + 1 >= size;
  const list = $('proposals');
  list.replaceChildren();
  if (!indices.length) list.append(el('p', 'Nincs új vagy eltérő válasz.'));
  for (const i of indices.slice(page * perPage, (page + 1) * perPage)) {
    const row = review.cards[i];
    const value = side => side ? sides[side] + ' · ' + display(row.values[side === 'local' ? 1 : 2], row.fields[0]) : 'Nyitott';
    const heading = (i + 1) + '. ' + label(row) + ' · ' + title(row);
    if (candidate.vectors) {
      list.append(groupRow(i, heading, value));
      continue;
    }
    const item = el('label'), input = el('input');
    input.type = 'checkbox';
    input.checked = selection.has(i);
    input.onchange = () => {
      if (input.checked) selection.add(i); else selection.delete(i);
      showSelection();
    };
    item.append(input, el('strong', heading),
      el('span', 'Jelenleg: ' + value(choices[i])), el('span', (candidate.previous ? 'Korábbi válasz: ' : 'A fájlban: ') + value(candidate.choices[i]), 'proposed'));
    list.append(item);
  }
  if (candidate.vectors) syncButtons();
  list.scrollTop = 0;
  showSelection();
}
$('fill').onclick = () => {
  selection = candidate.vectors ? new Map(decisionDiff.unanimous) : new Set(decisionDiff.available);
  showRows();
};
$('unpick').onclick = () => { selection.clear(); showRows(); };
$('previous').onclick = () => { page--; showRows(); };
$('following').onclick = () => { page++; showRows(); };
async function verifyLocal() {
  const selected = candidate;
  if (!selected.automatic) return true;
  try {
    await selected.automatic.inspect();
    if (candidate !== selected || localSave !== selected.automatic || !$('restore').open) return false;
    localSave.resume();
    return true;
  } catch {
    if (candidate === selected) $('resumeError').textContent = 'A mentés megváltozott vagy nem érhető el. Nyisd újra az összevetést.';
    return false;
  }
}
$('take').onclick = async () => {
  if (!candidate || $('take').disabled || $('selective').hidden) return;
  const next = plannedDecisions();
  if (!await verifyLocal()) return;
  ({ cursor, choices, past, future } = next);
  $('restore').close();
  render();
  $('saved').className = '';
  $('saved').textContent = 'Átvett döntések: ' + selection.size + '. A projektfájlok változatlanok.';
};
$('accept').onclick = async () => {
  if (!candidate || $('accept').hidden || !await verifyLocal()) return;
  ({ cursor, choices, past, future } = candidate);
  $('restore').close();
  render();
  $('saved').className = '';
  $('saved').textContent = 'A mentett döntések és előzmények betöltve.';
};
$('open').onclick = () => {
  $('form').reset();
  $('error').textContent = '';
  $('files').showModal();
};
$('cancel').onclick = () => $('files').close();
$('example').onclick = () => {
  start(sample(), false, true);
  $('files').close();
};
$('form').onsubmit = async event => {
  event.preventDefault();
  $('error').textContent = '';
  const inputs = Array.from($('form').querySelectorAll('input[type=file]'), input => input.files[0]);
  const dialog = $('files');
  const controls = dialog.querySelectorAll('input, button');
  dialog.oncancel = e => e.preventDefault();
  controls.forEach(n => n.disabled = true);
  try {
    if (inputs.some(f => f.size > limit)) throw new Error('RESOURCE_LIMIT');
    start(await Promise.all(inputs.map(async file => new Uint8Array(await file.arrayBuffer()))), $('lines').checked, false);
    dialog.close();
  } catch (error) {
    $('error').textContent = problem(error.code ?? error.message) + ' A korábbi összevetés maradt megnyitva.';
  } finally {
    controls.forEach(n => n.disabled = false);
    dialog.oncancel = null;
  }
};
start(sample(), false, true);

const receiptDialog = $('receiptDialog');
const receiptInputs = [$('savedProject'), $('savedReceipt'), $('savedOriginal')];
const report = $('receiptResult');
const check = $('receiptCheck');
const receiptMessages = {
  RECEIPT_INVALID: 'Az igazolás sérült vagy nem támogatott formátumú.',
  RESOURCE_LIMIT: 'A kiválasztott fájl túl nagy.',
  ORIGINAL_ONLY_MATCH: 'Csak a külön megőrzött eredeti egyezik az igazolással. Helyreállítás előtt tedd félre ezt a példányt.',
  NEITHER_MATCH: 'Egyik fájl sem egyezik az igazolással.',
  FILE_MISMATCH: 'A fájl mérete vagy lenyomata eltér az igazolásban szereplőtől.',
  ORIGINAL_MISMATCH: 'Az igazolás illik a mentett fájlhoz, de a külön megőrzött eredeti eltér.',
  RECEIPT_MATCH: 'A fájl mérete és lenyomata egyezik az igazolással.',
  ORIGINAL_MATCH: 'A fájl egyezik az igazolással és a külön megőrzött eredetivel is.',
};
let receiptRequest = 0;
function resetReceiptResult() {
  receiptRequest++;
  report.textContent = '';
  report.className = '';
  check.disabled = !receiptInputs[0].files.length || !receiptInputs[1].files.length;
}
for (const input of receiptInputs) input.onchange = resetReceiptResult;
$('verifyReceipt').onclick = () => receiptDialog.showModal();
$('receiptClose').onclick = () => receiptDialog.close();
receiptDialog.onclose = () => {
  for (const input of receiptInputs) input.value = '';
  resetReceiptResult();
};
check.onclick = async () => {
  const files = receiptInputs.map(input => input.files[0]);
  const request = ++receiptRequest;
  check.disabled = true;
  report.className = '';
  report.textContent = 'Ellenőrzés folyamatban…';
  try {
    const tooLarge = files.some((file, i) => file && file.size > (i === 1 ? receiptLimit : linkedFileLimit));
    const data = tooLarge ? [] : await Promise.all(files.map(async file =>
      file && new Uint8Array(await file.arrayBuffer())));
    if (request !== receiptRequest || !receiptDialog.open) return;
    const result = tooLarge ? { code: 'RESOURCE_LIMIT' } : reviewLinkedReceipt(...data);
    report.className = result.outcome === 'valid-within-scope' ? 'ready' : 'error';
    report.textContent = receiptMessages[result.code] + (result.sha256
      ? '\nMentett projektfájl · ' + result.sizeBytes + ' bájt · SHA-256\n' + result.sha256 : '');
  } catch {
    if (request !== receiptRequest) return;
    report.className = 'error';
    report.textContent = 'A fájlok beolvasása nem sikerült.';
  } finally {
    if (request === receiptRequest) check.disabled = false;
  }
};
