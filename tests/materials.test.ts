import assert from 'node:assert/strict';
import { cp, mkdir, mkdtemp, rm, rename, readFile, truncate, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { test, type TestContext } from 'node:test';
import { fileURLToPath } from 'node:url';
import { validateContent } from '../scripts/materials.ts';

const fixtures = fileURLToPath(new URL('./fixtures/materials/content/', import.meta.url));
const scope = join('materials', 'subject-databases', 'offering-db-2025-autumn');
const authorA = join(scope, 'material-db-lab-01-author-a');
const authorB = join(scope, 'material-db-lab-01-author-b');
const unknownMaterial = join('materials', 'unassigned', 'material-unknown');

async function copyFixture(t: TestContext): Promise<string> {
  const root = await mkdtemp(join(tmpdir(), 'ud-materials-'));
  t.after(() => rm(root, { force: true, recursive: true }));
  const content = join(root, 'content');
  await cp(fixtures, content, { recursive: true });
  return content;
}

async function editCard(root: string, directory: string, edit: (source: string) => string) {
  const path = join(root, directory, 'index.md');
  await writeFile(path, edit(await readFile(path, 'utf8')), 'utf8');
}

test('принимает две авторские работы, общий материал и материал без предмета', async () => {
  const { materials, errors } = await validateContent(fixtures);
  assert.deepEqual(errors, []);
  assert.deepEqual([...materials.keys()].sort(), [
    'material-db-lab-01-author-a',
    'material-db-lab-01-author-b',
    'material-db-reference',
    'material-unknown',
  ]);
  assert.deepEqual(materials.get('material-db-lab-01-author-a')?.files, [
    'files/report.md', 'files/src/index.md', 'files/src/queries.sql',
  ]);
  assert.deepEqual(materials.get('material-db-lab-01-author-b')?.files, ['files/report.md']);
  assert.deepEqual(materials.get('material-db-reference')?.files, []);
});

test('задания и лекции распознаются по типу, опечатка вызывает предупреждение', async t => {
  const root = await copyFixture(t);
  for (const [dir, type] of [[authorA, 'lecture'], [authorB, 'assignment']]) {
    await editCard(root, dir, text => text.replace(/^type: .+$/m, 'type: ' + type));
  }
  const valid = await validateContent(root);
  assert.deepEqual(valid.errors, []);
  assert.doesNotMatch(valid.warnings.join('\n'), /тип материала/);
  await editCard(root, authorA, text => text.replace('type: lecture', 'type: lectuer'));
  assert.match((await validateContent(root)).warnings.join('\n'), /тип материала «lectuer»/);
});

test('позволяет уточнить проведение и переместить папку, сохранив ID и вложения', async t => {
  const root = await copyFixture(t);
  const newPath = join(scope, 'material-unknown');
  await rename(join(root, unknownMaterial), join(root, newPath));
  await editCard(root, newPath, source => source.replace(
    'tags: [tag-sql]', 'tags: [tag-sql]\nsubject: subject-databases\noffering: offering-db-2025-autumn',
  ));
  const { materials, errors } = await validateContent(root);
  assert.deepEqual(errors, []);
  assert.match(materials.get('material-unknown')?.path ?? '', /offering-db-2025-autumn\/material-unknown\/index\.md$/);
  assert.deepEqual(materials.get('material-unknown')?.files, ['files/example.sql']);
});

test('отклоняет дубли ID и карточку в неверном каталоге', async t => {
  const root = await copyFixture(t);
  await editCard(root, authorB, source =>
    source.replace('id: material-db-lab-01-author-b', 'id: material-db-lab-01-author-a'));
  const { errors } = await validateContent(root);
  assert.match(errors.join('\n'), /повторяющийся ID material-db-lab-01-author-a/);
  assert.match(errors.join('\n'), /ожидаемый путь/);
});

test('отклоняет расхождение предмета карточки и проведения', async t => {
  const root = await copyFixture(t);
  const otherSubject = join(root, 'subjects', 'subject-other.md');
  await writeFile(otherSubject, '---\nid: subject-other\ntitle: Другой предмет\n---\n\nОписание другого предмета.\n');
  const newPath = join('materials', 'subject-other', 'offering-db-2025-autumn', 'material-db-lab-01-author-b');
  await mkdir(join(root, dirname(newPath)), { recursive: true });
  await rename(join(root, authorB), join(root, newPath));
  await editCard(root, newPath, source => source.replace('subject: subject-databases', 'subject: subject-other'));
  const { errors } = await validateContent(root);
  assert.match(errors.join('\n'), /предмет проведения: subject-databases/);
});

test('отличает неизвестного преподавателя от ссылки на отсутствующую запись', async t => {
  const root = await copyFixture(t);
  await editCard(root, authorB, source => source.replace('files:', 'teachers: [teacher-missing]\nfiles:'));
  const { errors } = await validateContent(root);
  assert.match(errors.join('\n'), /неизвестная ссылка в teachers: teacher-missing/);
});

test('проверяет участников проведения и охват назначения', async t => {
  const root = await copyFixture(t);
  const addCard = async (directory: string, id: string) => {
    await mkdir(join(root, directory), { recursive: true });
    await writeFile(join(root, directory, `${id}.md`), `---\nid: ${id}\ntitle: ${id}\n---\n`);
  };
  await addCard('groups', 'group-a');
  await addCard('groups', 'group-b');
  await addCard('teachers', 'teacher-a');
  const path = join(root, 'offerings', 'offering-db-2025-autumn.md');
  const source = await readFile(path, 'utf8');
  const withAssignment = source.replace('subject: subject-databases', [
    'subject: subject-databases',
    'contexts:',
    '  - group: group-a',
    'teaching:',
    '  - teacher: teacher-a',
    '    groups: [group-a]',
  ].join('\n'));
  await writeFile(path, withAssignment);
  assert.deepEqual((await validateContent(root)).errors, []);

  await writeFile(path, withAssignment
    .replace('  - teacher: teacher-a', '  - teacher: teacher-missing')
    .replace('    groups: [group-a]', '    groups: [group-b, group-missing]')
    .replace('  - group: group-a', '  - group: group-a\n  - group: group-unknown'));
  const { errors } = await validateContent(root);
  assert.match(errors.join('\n'), /неизвестная группа в contexts: group-unknown/);
  assert.match(errors.join('\n'), /неизвестный преподаватель в teaching: teacher-missing/);
  assert.match(errors.join('\n'), /группа назначения вне проведения: group-b/);
  assert.match(errors.join('\n'), /неизвестная группа в teaching: group-missing/);
});

test('проверяет лимит каждого вложенного файла, включая границу 10 МиБ', async t => {
  const root = await copyFixture(t);
  const nested = join(root, authorA, 'files', 'src', 'queries.sql');
  await truncate(nested, 10 * 1024 * 1024);
  assert.deepEqual((await validateContent(root)).errors, []);
  await truncate(nested, 10 * 1024 * 1024 + 1);
  assert.match((await validateContent(root)).errors.join('\n'), /файл больше 10 МиБ: files\/src\/queries\.sql/);
});

test('обнаруживает отсутствующее вложение и выход из каталога files', async t => {
  const root = await copyFixture(t);
  await rm(join(root, authorB, 'files', 'report.md'));
  assert.match((await validateContent(root)).errors.join('\n'), /вложение не найдено/);
  await editCard(root, authorB, source => source.replace('files/report.md', 'files/../index.md'));
  assert.match((await validateContent(root)).errors.join('\n'), /путь должен указывать внутрь files/);
});

test('учебная группа материала и заметки должна входить в проведение, период материала согласован', async t => {
  const root = await copyFixture(t);
  await mkdir(join(root, 'groups'));
  for (const id of ['a','b']) await writeFile(join(root,'groups',id+'.md'), `---\nid: ${id}\ntitle: ${id}\n---\n`);
  const path = join(root, 'offerings', 'offering-db-2025-autumn.md');
  const source = (await readFile(path, 'utf8')).replace('subject: subject-databases', `subject: subject-databases
contexts: [{group: a}]
period: {academic_year: "2025/2026", term: autumn}
notes: [{id: tip, text: Совет, groups: [a]}]`);
  await writeFile(path, source);
  await editCard(root, authorA, text => text.replace('files:', 'groups: [a]\nperiod: {academic_year: "2025/2026"}\nfiles:'));
  assert.deepEqual((await validateContent(root)).errors, []);
  await writeFile(path, source.replace('groups: [a]', 'groups: [b]'));
  await editCard(root, authorA, text => text.replace('groups: [a]', 'groups: [b]').replace('2025/2026','2024/2025'));
  const errors = (await validateContent(root)).errors.join('\n');
  assert.match(errors, /index.md: groups: учебная группа вне проведения: b/);
  assert.match(errors, /notes\[0\].groups: учебная группа вне проведения: b/);
  assert.match(errors, /период материала противоречит/);
});

test('каждое вложение должно попасть в комплект, посторонние файлы не теряются молча', async t => {
  const root = await copyFixture(t);
  await writeFile(join(root,authorB,'files','extra.txt'), 'Пример');
  await writeFile(join(root,authorB,'outside.txt'), 'Пример');
  await editCard(root, authorB, text => text.replace('path: files/report.md', 'path: files/report.md\n    knid: file'));
  const errors = (await validateContent(root)).errors.join('\n');
  assert.match(errors, /вложение не объявлено в files: files\/extra.txt/);
  assert.match(errors, /outside.txt: рядом с index.md/);
  assert.match(errors, /files\[0\].knid: неизвестное поле/);
});

test('прямая связь с преподавателем без подходящего назначения требует сверки, неизвестный ID остаётся ошибкой', async t => {
  const root = await copyFixture(t);
  for (const kind of ['groups', 'teachers']) {
    await mkdir(join(root, kind));
    for (const name of ['a','b']) {
      const id = kind + '-' + name;
      await writeFile(join(root,kind,id+'.md'), `---\nid: ${id}\ntitle: ${id}\n---\n`);
    }
  }
  const path = join(root, 'offerings', 'offering-db-2025-autumn.md');
  await writeFile(path, (await readFile(path, 'utf8')).replace('subject: subject-databases', `subject: subject-databases
contexts: [{group: groups-a}, {group: groups-b}]
teaching: [{id: first, activity: lecture, teacher: teachers-a, groups: [groups-a]}]`));
  await editCard(root, authorA, text => text.replace('files:', 'groups: [groups-b]\nteachers: [teachers-a, teachers-b]\nfiles:'));
  const uncertain = await validateContent(root);
  assert.deepEqual(uncertain.errors, []);
  assert.match(uncertain.warnings.join('\n'), /проверьте назначение teachers-a/);
  assert.match(uncertain.warnings.join('\n'), /нет известного назначения.*teachers-b/);
  await editCard(root, authorA, text => text.replace('teachers-a, teachers-b','missing'));
  assert.match((await validateContent(root)).errors.join('\n'), /неизвестная ссылка в teachers: missing/);
});
