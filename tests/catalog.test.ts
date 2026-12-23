import assert from 'node:assert/strict';
import test from 'node:test';
import type { Card, Fields, Kind } from '../scripts/cards.ts';
import { groupLabel, groupOption, makeCatalog, matchesScope, periodName } from '../src/lib/catalog.ts';
import { download, fileKey, folderArchiveKey, folderTree } from '../src/lib/downloads.ts';

test('дерево хранит файлы на их уровне и предлагает ZIP только для самостоятельного комплекта', () => {
  const files = ['files/lab10/a.c', 'files/lab2/app/src/a.c', 'files/lab2/app/src/b.c', 'files/README.md'];
  const root = folderTree(files);
  assert.deepEqual([...root.children.keys()], ['lab2', 'lab10']);
  assert.deepEqual(root.files, ['files/README.md']);
  const lab = root.children.get('lab2')!;
  assert.equal(lab.count, 2);
  assert.deepEqual(lab.files, []);
  const src = lab.children.get('app')!.children.get('src')!;
  assert.deepEqual(src.files, files.slice(1, 3));
  assert.equal(folderArchiveKey('m', lab, root.count), 'm/folders/lab2.zip');
  assert.equal(folderArchiveKey('m', root.children.get('lab10')!, root.count), undefined);
  assert.equal(folderArchiveKey('m', src, root.count), undefined);
  assert.equal(folderArchiveKey('m', lab, lab.count), undefined);
});

function card(kind: Kind, id: string, data: Fields = {}): Card {
  return { kind, id, title: id, aliases: [], body: 'Описание', data, path: kind + '/' + id + '.md' };
}

const dataset = [
  card('departments','faculty'), card('programs','degree',{ department:'faculty' }),
  card('groups','group-a',{ program:'degree' }), card('groups','group-b',{ program:'degree' }),
  card('teachers','one'), card('teachers','two'), card('subjects','course'),
  card('curricula','plan',{ program:'degree', revisions: [
    { id:'old', placements:[{ id:'old-place', subject:'course', semester:3 }] },
    { id:'new', placements:[{ id:'new-place', subject:'course', semester:4 }] },
  ] }),
  card('offerings','fall',{
    subject:'course', period:{ academic_year:'2025/2026', term:'autumn' },
    contexts: [{ group:'group-a', placement:'old-place' }, { group:'group-b', placement:'old-place' }],
    teaching: [{ teacher:'one', groups:['group-a'] }, { teacher:'two', groups:['group-b'] }],
    notes: [{ id:'inherited', text:'Мой опыт', groups:['group-a'] },
      { id:'explicit', text:'Другой период', period:{ academic_year:'2024/2025' } }],
  }),
  card('offerings','spring',{
    subject:'course', period:{ academic_year:'2026/2027', term:'spring' },
    contexts:[{ group:'group-a', placement:'new-place' }], teaching:[{ teacher:'two' }],
  }),
  card('materials','example',{ subject:'course', offering:'fall', groups:['group-a'], type:'completed-work' }),
  card('materials','work',{ subject:'course', offering:'fall', teachers:['one'], type:'completed-work' }),
  card('materials','draft',{ subject:'course', type:'completed-work' }),
];
const db = makeCatalog(dataset, new Map());
const item = (id: string) => db.get(id)!;

test('при переносе предмета фильтры не соединяют разные годы, назначения и группы', () => {
  const subject = item('course');
  const autumn = { group:'group-a', department:'faculty', semester:'3', period:'2025/2026-autumn' };
  assert.ok(matchesScope(subject.scopes, { ...autumn, teacher:'one' }));
  assert.ok(!matchesScope(subject.scopes, { ...autumn, teacher:'two' }));
  assert.ok(!matchesScope(subject.scopes, { ...autumn, semester:'4' }));
  assert.ok(matchesScope(subject.scopes, { ...autumn, semester:'4', period:'2026/2027-spring', teacher:'two' }));
  assert.equal(periodName(item('spring').period), 'Весна 2027');
  assert.equal(periodName(item('fall').period), 'Осень 2025');
});

test('прямые и контекстные материалы преподавателя разделены, охват группы сохранён', () => {
  assert.ok(item('one').related.includes('work'));
  assert.ok(item('one').contextual.includes('example'));
  assert.ok(!item('two').contextual.includes('example'));
  assert.ok(!matchesScope(item('example').scopes, { teacher:'one' }));
  assert.ok(matchesScope(item('example').scopes, { group:'group-a' }));
  assert.ok(!matchesScope(item('example').scopes, { group:'group-b' }));
  assert.ok(!item('one').related.includes('draft'));
  assert.equal(item('draft').period, '');
});

test('заметка доступна по ID, явный период имеет приоритет над периодом проведения', () => {
  assert.equal(item('inherited').parent, 'fall');
  assert.equal(item('inherited').period, item('fall').period);
  assert.equal(item('explicit').period, '2024/2025');
  assert.ok(!matchesScope(item('explicit').scopes, { group:'group-a' }));
  assert.ok(!matchesScope(item('explicit').scopes, { semester:'3' }));
  assert.ok(!matchesScope(item('work').scopes, { group:'group-b', teacher:'one' }));
  assert.ok(matchesScope(item('work').scopes, { group:'group-a', teacher:'one' }));
  assert.ok(!matchesScope(item('inherited').scopes, { group:'group-b' }));
});

test('пути вложений сохраняют папки, HTML выдаётся только для скачивания', () => {
  assert.equal(fileKey('m','files/Блок 1/A.py'), 'm/files/Блок 1/A.py');
  assert.equal(fileKey('m','files/Блок 2/A.py'), 'm/files/Блок 2/A.py');
  assert.equal(fileKey('m','files/site/index.html'), 'm/files/site/index.html.download');
  assert.equal(download('/base/', 'm/files/1.2. gpio/img/btn+led_diagram.png'),
    '/base/downloads/m/files/1.2.%20gpio/img/btn+led_diagram.png');
  assert.equal(download('/', 'm/files/%2B #1.png'), '/downloads/m/files/%252B%20%231.png');
});

test('один ID группы сохраняет названия по годам и отдельные формы контроля по семестрам', () => {
  const { get } = makeCatalog([
    card('groups','class-a',{ program:'major', curriculum_history:[
      { academic_year:'2024/2025', revision:'r1', spring:2 },
      { academic_year:'2025/2026', name:'Группа-22', revision:'r1', autumn:3 },
      { academic_year:'2026/2027', name:'Группа-32', revision:'r1', autumn:5 },
    ] }),
    card('programs','major',{ department:'faculty' }), card('departments','unit'),
    card('subjects','algorithms'), card('subjects','math'),
    card('curricula','plan',{ program:'major', revisions:[{ id:'r1', placements:[
      { id:'second', subject:'algorithms', semester:2, department:'unit', assessments:['Зачёт'] },
      { id:'third', subject:'algorithms', semester:3, department:'unit', assessments:['Экзамен'] },
      { id:'fifth', subject:'math', semester:5, assessments:['Экзамен','Курсовая работа'] },
    ] }] }),
  ], new Map());
  const group = get('class-a')!;
  assert.equal(groupLabel(group, '2025/2026-autumn'), 'Группа-22');
  assert.equal(groupLabel(group, '2026/2027-autumn'), 'Группа-32');
  assert.match(groupLabel(group, '2024/2025-spring'), /не указан/);
  const subject = get('algorithms')!;
  assert.deepEqual(subject.placements.map(p => p.assessments), [['Зачёт'],['Экзамен']]);
  assert.deepEqual(get('math')!.placements[0].assessments, ['Экзамен','Курсовая работа']);
  assert.ok(matchesScope(subject.scopes, { group:'class-a', department:'faculty', period:'2024/2025-spring', semester:'2' }));
  assert.ok(matchesScope(subject.scopes, { group:'class-a', department:'unit', period:'2025/2026-autumn', semester:'3' }));
  assert.ok(!matchesScope(subject.scopes, { group:'class-a', period:'2026/2027-autumn' }));
  assert.ok(!subject.related.some(id => get(id)?.kind === 'offerings'));
});

test('после расформирования и повторного использования номера старое проведение остаётся у прежней учебной группы', () => {
  const before = item('fall').scopes;
  const changed = dataset.map(e => e.id === 'group-a'
    ? { ...e, title: 'ИВТ-22', data: { ...e.data, status: 'disbanded' } } : e);
  const { get } = makeCatalog([...changed,
    { ...card('groups', 'new-group', { program:'degree', predecessors:['group-a','group-b'] }), title:'ИВТ-22' },
    card('offerings','new-year', {
      subject:'course', period:{ academic_year:'2027/2028', term:'spring' },
      contexts:[{ group:'new-group', placement:'new-place' }], teaching:[{ teacher:'two' }],
    }),
  ], new Map());
  assert.deepEqual(get('fall')!.scopes, before);
  assert.match(groupOption(get('group-a')!), /ИВТ-22 · расформирована/);
  assert.equal(groupOption(get('new-group')!), 'ИВТ-22');
  assert.ok(get('group-a')!.related.includes('new-group'));
  assert.ok(!get('new-group')!.related.includes('fall'));
  assert.ok(!matchesScope(get('example')!.scopes, { group:'new-group' }));
  assert.ok(!matchesScope(get('course')!.scopes, { group:'new-group', period:'2025/2026-autumn' }));
  assert.ok(matchesScope(get('course')!.scopes, { group:'new-group', teacher:'two', semester:'4' }));
});

test('смена преподавателя сохраняет обе границы назначения, исправление ошибочной фамилии убирает старую связь', () => {
  const change = (teaching: Fields[]) => makeCatalog(dataset.map(e => e.id === 'fall'
    ? { ...e, data: { ...e.data, teaching } } : e), new Map());
  const assignments = [
    { teacher:'one', valid_until:'2025-11-01' },
    { teacher:'two', valid_from:'2025-11-01' },
  ];
  const changed = change(assignments);
  assert.deepEqual(changed.get('fall')!.data.teaching, assignments);
  for (const teacher of ['one','two']) assert.ok(changed.get(teacher)!.related.includes('fall'));
  const corrected = change([{ teacher:'two' }]);
  assert.ok(!corrected.get('one')!.related.includes('fall'));
  assert.ok(!matchesScope(corrected.get('course')!.scopes, { teacher:'one', period:'2025/2026-autumn' }));
  assert.ok(corrected.get('two')!.related.includes('fall'));
});

test('перенос заметки с явным периодом и охватом сохраняет её ID и выборку', () => {
  const moved = makeCatalog(dataset.map(e => {
    if (e.id === 'fall') return { ...e, data:{ ...e.data, notes:[] } };
    if (e.id === 'course') return { ...e, data:{ ...e.data, notes:[
      { id:'inherited', text:'Мой опыт', groups:['group-a'], period:{ academic_year:'2025/2026', term:'autumn' } },
    ] } };
    return e;
  }), new Map());
  const note = moved.get('inherited')!;
  assert.equal(note.parent, 'course');
  assert.equal(note.period, item('inherited').period);
  assert.ok(matchesScope(note.scopes, { group:'group-a', period:'2025/2026-autumn' }));
  assert.ok(!matchesScope(note.scopes, { group:'group-b' }));
});
