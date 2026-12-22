import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { test, type TestContext } from 'node:test';
import { fileURLToPath } from 'node:url';
import { findCards, readCards } from '../scripts/cards.ts';
import { headingLink, markdown } from '../scripts/markdown.ts';
import { validateContent } from '../scripts/materials.ts';

async function setup(t: TestContext) {
  const temp = await mkdtemp(join(tmpdir(), 'ud-test-'));
  t.after(() => rm(temp, { recursive: true, force: true }));
  const root = join(temp, 'content');
  await mkdir(root);
  async function put(path: string, text: string) {
    await mkdir(dirname(join(root, path)), { recursive: true });
    await writeFile(join(root, path), text);
  }
  async function card(path: string, extra = '', body = 'Описание') {
    const id = path.split('/').at(-1);
    await put(`${path}.md`, `---\nid: ${id}\ntitle: ${id}\n${extra}\n---\n${body}\n`);
  }
  return { temp, root, put, card };
}

test('отличает неполную цепочку вуз → факультет → программа → группа от неверной ссылки', async t => {
  const { root, card } = await setup(t);
  await card('universities/university-u');
  await card('departments/department-d', 'university: university-u');
  await card('groups/group-a', 'program: program-p');
  await card('programs/program-p', 'department: department-d');
  const valid = await validateContent(root);
  assert.deepEqual(valid.errors, []);
  assert.deepEqual(valid.warnings, []);
  assert.equal(valid.counts.cards, 4);

  await card('programs/program-p');
  const partial = await validateContent(root);
  assert.deepEqual(partial.errors, []);
  assert.match(partial.warnings.join('\n'), /programs\/program-p.md: .*department/);

  await card('programs/program-p', 'department: university-u');
  await card('departments/department-d', 'university: university-unknown');
  await card('groups/group-a', 'program: program-unknown');
  const errors = (await validateContent(root)).errors.join('\n');
  assert.match(errors, /department: неизвестное подразделение: university-u/);
  assert.match(errors, /university: неизвестный вуз: university-unknown/);
  assert.match(errors, /program: неизвестная программа: program-unknown/);
});

test('поиск учитывает ID, название, сокращения и код, не читает карточки из files', async t => {
  const { root, put } = await setup(t);
  await put('programs/program-test.md', '---\nid: program-test\ntitle: Тестовая программа\naliases: [ИВТ]\ncode: "09.03.01"\n---\n');
  await put('materials/unassigned/example/index.md', '---\nid: example\ntitle: Пример\n---\n');
  await put('materials/unassigned/example/files/index.md', '---\n: повреждённый YAML');
  const { cards, errors } = await readCards(root);
  assert.deepEqual(errors, []);
  assert.equal(cards.length, 2);
  for (const query of ['Program-test', 'СТОВАЯ ПРОГ', 'ивт', '09.03.01']) {
    assert.deepEqual(findCards(cards, query).map(c => c.id), ['program-test']);
  }
  assert.deepEqual(findCards(cards, 'нет совпадений'), []);
});

test('проверяет пути карточек, ссылки из заметок и уникальность вложенных ID', async t => {
  const { root, card, put } = await setup(t);
  await card('teachers/teacher-a', 'notes:\n  - id: note-a\n    text: Текст\n    groups: [group-unknown]');
  await card('subjects/subject-a', 'notes:\n  - id: note-a\n    text: Опыт\n    teachers: [subject-a]');
  await put('tags/wrong.md', '---\nid: tag-a\ntitle: Тег\n---\n');
  const errors = (await validateContent(root)).errors.join('\n');
  assert.match(errors, /ожидаемый путь: tags\/tag-a.md/);
  assert.match(errors, /повторяющийся ID note-a/);
  assert.match(errors, /notes\[0\].groups\[0\].*group-unknown/);
  assert.match(errors, /notes\[0\].teachers\[0\].*subject-a/);
});

test('проверяет учебные годы и границы назначений, допускает совместное преподавание', async t => {
  const { root, card } = await setup(t);
  await card('subjects/subject-a');
  await card('teachers/teacher-a');
  await card('teachers/teacher-b');
  const offering = `subject: subject-a
period: {academic_year: "2025/2026", term: autumn}
teaching:
  - {id: first, teacher: teacher-a, activity: lecture, valid_from: 2025-09-01, valid_until: 2025-11-01}
  - {id: second, teacher: teacher-b, activity: lecture, valid_from: 2025-10-01}`;
  async function check(extra: string) {
    await card('offerings/offering-a', extra);
    return (await validateContent(root)).errors.join('\n');
  }
  assert.equal(await check(offering), '');
  assert.match(await check(offering.replace('2026', '2027')), /academic_year/);
  assert.match(await check(offering.replace('autumn', 'winter')), /term/);
  assert.match(await check(offering.replace('2025-11-01', '2025-09-01')), /valid_until/);
  assert.match(await check(offering.replace('2025-11-01', '2025-02-29')), /существующая дата/);
  assert.match(await check(offering.replace('id: second', 'id: first')), /повторяющийся ID first/);
});

test('проверяет размещение предмета именно в указанной версии плана', async t => {
  const { root, card } = await setup(t);
  await card('subjects/subject-a');
  await card('subjects/subject-b');
  await card('groups/group-a');
  await card('curricula/curriculum-a', `revisions:
  - id: rev-a
    placements:
      - {id: first, subject: subject-a, semester: 3}
  - id: rev-b
    placements:
      - {id: second, subject: subject-b, semester: 4}`);
  const offering = 'subject: subject-a\ncontexts:\n  - {group: group-a, curriculum_revision: rev-a, placement: first}';
  await card('offerings/offering-a', offering);
  assert.deepEqual((await validateContent(root)).errors, []);
  await card('offerings/offering-a', offering.replace('first', 'second'));
  const errors = (await validateContent(root)).errors.join('\n');
  assert.match(errors, /предмет размещения/);
  assert.match(errors, /другой версии плана/);
});

test('проверяет локальные ссылки с учётом регистра, кириллицы и пробелов, пропускает примеры кода', async t => {
  const { root, put, card } = await setup(t);
  const folder = 'materials/subject-a/general/material-a';
  await card('subjects/subject-a', '', [
    '[пример](../materials/subject-a/general/material-a/index.md#часть)',
    '`[код](нет.md)`',
    '~~~md', '[пример](нет.md)', '~~~',
    '[сайт](https://example.org/a)', '[якорь](#здесь)', '## Здесь',
  ].join('\n'));
  const text = '---\nid: material-a\ntitle: Работа\ntype: completed-work\nsubject: subject-a\nfiles:\n  - {path: files, kind: directory}\n---\n';
  await put(`${folder}/files/Блок 1/Решение.py`, 'Эти данные не являются программой.');
  await put(`${folder}/index.md`, text + '## Часть\n[папка](files/Блок%201/) [файл](files/Блок%201/Решение.py)');
  const result = await validateContent(root);
  assert.deepEqual(result.errors, []);
  assert.deepEqual(result.counts, { cards: 2, materials: 1, files: 1 });
  await put(`${folder}/index.md`, text + '[файл](files/Блок%201/решение.py) [ошибка](files/%zz)');
  const errors = (await validateContent(root)).errors.join('\n');
  assert.match(errors, /цель ссылки не найдена.*решение.py/);
  assert.match(errors, /неверная кодировка/);
});

test('CLI возвращает JSON и предсказуемые коды для предупреждений, ошибок и пустого каталога', async t => {
  const { temp, root, card } = await setup(t);
  function run(script: string, ...args: string[]) {
    const path = fileURLToPath(new URL(`../scripts/${script}.ts`, import.meta.url));
    const { status, stdout, stderr } = spawnSync(process.execPath, [path, '--json', ...args], { cwd: temp, encoding: 'utf8' });
    assert.equal(stderr, '');
    return { status, output: JSON.parse(stdout) };
  }
  assert.equal(run('validate-content', root).status, 1);
  await card('programs/program-a');
  const partial = run('validate-content');
  assert.equal(partial.status, 0);
  assert.equal(partial.output.ok, true);
  assert.equal(partial.output.warnings.length, 1);
  assert.deepEqual(run('find', 'program-a').output.matches, [
    { id: 'program-a', title: 'program-a', path: 'content/programs/program-a.md' },
  ]);
  assert.equal(run('find', 'missing').output.matches.length, 0);
  await card('programs/program-a', 'department: missing');
  const broken = run('validate-content', root);
  assert.equal(broken.status, 1);
  assert.equal(broken.output.ok, false);
  assert.match(broken.output.errors[0], /missing/);
  assert.equal(run('validate-content', root, 'extra').status, 1);
  assert.equal(run('validate-content', 'missing').output.counts, null);
});

test('история группы согласована с планом, семестром и размещением проведения', async t => {
  const { root, card } = await setup(t);
  await card('departments/unit');
  await card('subjects/course');
  await card('programs/program-a');
  const history = `program: program-a
curriculum_history:
  - {academic_year: "2025/2026", name: Группа-22, revision: rev, autumn: 3}`;
  const plan = `program: program-a
revisions:
  - id: rev
    placements:
      - {id: first, subject: course, semester: 2, department: unit, assessments: [Зачёт]}
      - {id: second, subject: course, semester: 3, department: unit, assessments: [Экзамен]}`;
  await card('curricula/plan', plan);
  await card('groups/group-a', history);
  const offering = `subject: course
period: {academic_year: "2025/2026", term: autumn}
contexts: [{group: group-a, curriculum_revision: rev, placement: second}]`;
  await card('offerings/offering',offering);
  const errors = async () => (await validateContent(root)).errors.join('\n');
  assert.equal(await errors(), '');
  await card('offerings/offering', offering.replace('second','first'));
  assert.match(await errors(), /не соответствует периоду/);
  await card('offerings/offering', offering);
  await card('groups/group-a',history.replace('autumn: 3','autumn: 5'));
  assert.match(await errors(), /семестр отсутствует/);
  await card('groups/group-a',history.replace('revision: rev','revision: other'));
  assert.match(await errors(), /неизвестная версия плана/);
  await card('groups/group-a',history);
  await card('curricula/plan',plan.replace('department: unit','department: unknown'));
  assert.match(await errors(), /неизвестное подразделение/);
  await card('curricula/plan',plan.replace('[Зачёт]','Зачёт'));
  assert.match(await errors(), /assessments: ожидается список/);
});

test('опечатки в полях YAML, неверные типы и дубли значений не исчезают при чтении', async t => {
  const { root, card } = await setup(t);
  await card('programs/p', 'code: 123\ndepartmnt: unit');
  await card('subjects/a', 'notes: [{id: tip, text: Совет, links: [{url: "https://example.org", title: Сайт, extra: 1}]}]');
  await card('offerings/o', 'subject: a\nperiod: {academic_year: "2025/2026", temr: spring}');
  await card('curricula/plan', `revisions:
  - id: rev
    placements:
      - {id: first, subject: a, semester: 1, assesments: [Зачёт]}
      - {id: second, subject: a, semester: 2, assessments: [Зачёт, Зачёт]}`);
  const errors = (await validateContent(root)).errors.join('\n');
  assert.match(errors, /code: ожидается непустая строка/);
  for (const key of ['departmnt','notes[0].links[0].extra','period.temr','revisions[0].placements[0].assesments']) {
    assert.ok(errors.includes(key + ': неизвестное поле'), errors);
  }
  assert.match(errors, /assessments: повтор значения/);
});

test('повтор предмета в одной версии и семестре отличается от переноса или необычной формы контроля', async t => {
  const { root, card } = await setup(t);
  await card('subjects/a');
  const plan = `revisions:
  - id: rev
    placements:
      - {id: first, subject: a, semester: 1}
      - {id: second, subject: a, semester: 2, assessments: [Экзмен]}
  - id: next
    placements:
      - {id: third, subject: a, semester: 1}`;
  await card('curricula/plan', plan.replace('semester: 2', 'semester: 99'));
  const odd = await validateContent(root);
  assert.deepEqual(odd.errors, []);
  assert.match(odd.warnings.join('\n'), /форму контроля «Экзмен»/);
  assert.match(odd.warnings.join('\n'), /семестра 99/);
  await card('curricula/plan', plan.replace('semester: 2', 'semester: 1'));
  assert.match((await validateContent(root)).errors.join('\n'), /повтор размещения/);
});

test('циклы подразделений и предшественников запрещены, объединение учебных групп допустимо', async t => {
  const { root, card } = await setup(t);
  await card('departments/unit', 'parent: unit');
  await card('groups/a', 'status: disbanded');
  await card('groups/b', 'predecessors: [a]');
  await card('groups/c', 'predecessors: [a, b]');
  assert.match((await validateContent(root)).errors.join('\n'), /цикл связей: unit → unit/);
  await card('departments/unit');
  assert.deepEqual((await validateContent(root)).errors, []);
  await card('groups/a', 'predecessors: [c]');
  assert.match((await validateContent(root)).errors.join('\n'), /цикл связей: a → c → a/);
  await card('groups/a', 'predecessors: [unit]\nstatus: other');
  const broken = (await validateContent(root)).errors.join('\n');
  assert.match(broken, /неизвестная учебная группа/);
  assert.match(broken, /status: ожидается/);
});

test('неполный год не скрывает конфликт с обоими семестрами, пробел в истории даёт предупреждение', async t => {
  const { root, card } = await setup(t);
  await card('subjects/course');
  await card('curricula/plan', `revisions:
  - id: rev
    placements:
      - {id: p2, subject: course, semester: 2}
      - {id: p3, subject: course, semester: 3}
      - {id: p4, subject: course, semester: 4}`);
  const history = 'curriculum_history: [{academic_year: "2025/2026", revision: rev, autumn: 3, spring: 4}]';
  const offer = 'subject: course\nperiod: {academic_year: "2025/2026"}\ncontexts: [{group: g, placement: p2}]';
  await card('groups/g', history);
  await card('offerings/o', offer);
  assert.match((await validateContent(root)).errors.join('\n'), /ни одному периоду/);
  await card('offerings/o', offer.replace('p2','p3'));
  assert.deepEqual((await validateContent(root)).errors, []);
  await card('groups/g', history.replace('autumn: 3, ', ''));
  await card('offerings/o', offer.replace('p2','p3').replace('2026"', '2026", term: autumn'));
  const partial = await validateContent(root);
  assert.deepEqual(partial.errors, []);
  assert.match(partial.warnings.join('\n'), /нет точной привязки/);
});

test('смена преподавателя в один день разрешена, назначение вне учебного года отклоняется', async t => {
  const { root, card } = await setup(t);
  await card('subjects/a');
  await card('teachers/first');
  await card('teachers/second');
  const data = `subject: a
period: {academic_year: "2025/2026", term: autumn}
teaching:
  - {id: before, teacher: first, activity: lecture, valid_until: 2025-11-01}
  - {id: after, teacher: second, activity: lecture, valid_from: 2025-11-01}`;
  await card('offerings/o', data);
  assert.deepEqual((await validateContent(root)).errors, []);
  for (const broken of [data.replace('2025-11-01','2010-01-01'), data.replace('valid_from: 2025','valid_from: 2027')]) {
    await card('offerings/o', broken);
    assert.match((await validateContent(root)).errors.join('\n'), /вне учебного года/);
  }
});

test('якоря заголовков, ссылки по меткам и ссылки из заметок проверяются по Markdown', async t => {
  const { root, card } = await setup(t);
  const body = '## Как **сдать**\n\n## Как сдать\n\n[выше](#как-сдать)';
  const rendered = markdown(body);
  assert.equal(headingLink('a.md'), '');
  for (const link of ['#как-сдать', 'a.md#как-сдать-1', 'a.md#' + encodeURIComponent('как-сдать')]) {
    const id = decodeURIComponent(headingLink(link).slice(1));
    assert.ok(rendered.html.includes(`id="${id}"`), link);
  }
  await card('subjects/a', '', body);
  await card('subjects/b', '', '[читать][раздел]\n\n[раздел]: a.md#как-сдать-1');
  assert.deepEqual((await validateContent(root)).errors, []);
  await card('subjects/b', 'notes: [{id: n, text: "[пример](a.md#нет)"}]', '[читать][раздел]\n\n[раздел]: a.md#как-сдать-2');
  const errors = (await validateContent(root)).errors.join('\n');
  assert.match(errors, /якорь не найден: a.md#как-сдать-2/);
  assert.match(errors, /notes\[0\].text: якорь не найден: a.md#нет/);
});

test('карточки в нераспознаваемых путях и посторонние файлы обнаруживаются', async t => {
  const { root, card, put } = await setup(t);
  await card('subjects/a');
  await put('subjects/.gitkeep', '');
  assert.deepEqual((await validateContent(root)).errors, []);
  await card('subjects/extra/b');
  await card('subjets/c');
  await put('groups/other.txt', 'Пример');
  const errors = (await validateContent(root)).errors.join('\n');
  assert.match(errors, /subjects\/extra: ожидается карточка/);
  assert.match(errors, /subjets: неизвестный путь/);
  assert.match(errors, /groups\/other.txt/);
});
