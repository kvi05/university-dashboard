import { lstat } from 'node:fs/promises';
import { join, posix, resolve } from 'node:path';
import { children, fields, id, list, message, nonempty, readCards } from './cards.ts';
import { checkMarkdown } from './markdown.ts';
import { checkRelations } from './relations.ts';

const maxFileBytes = 10 * 1024 * 1024;
type Entry = { path: string; title: string; files: string[] };

function segments(path: string): string[] {
  const parts = path.split('/');
  if (parts[0] !== 'files' || parts.some(part =>
    !part || part === '.' || part === '..' || /[\\:\u0000-\u001f]/u.test(part))) {
    throw new Error(`путь должен указывать внутрь files/: ${path}`);
  }
  return parts;
}

async function collectFiles(
  directory: string, parts: string[], kind: 'file' | 'directory',
): Promise<string[]> {
  let path = directory;
  for (const [index, part] of parts.entries()) {
    const entry = (await children(path)).find(child => child.name === part);
    if (!entry) throw new Error(`вложение не найдено: ${parts.join('/')}`);
    const expectedDirectory = index < parts.length - 1 || kind === 'directory';
    if (expectedDirectory ? !entry.isDirectory() : !entry.isFile()) {
      throw new Error(`ожидался обычный ${expectedDirectory ? 'каталог' : 'файл'}: ${parts.slice(0, index + 1).join('/')}`);
    }
    path = join(path, part);
  }

  if (kind === 'file') return [await checkFile(path, parts)];
  const files = await collectDirectory(path, parts);
  if (!files.length) throw new Error(`папка без файлов: ${parts.join('/')}`);
  return files;
}

async function checkFile(path: string, parts: string[]): Promise<string> {
  const display = parts.join('/');
  const info = await lstat(path);
  if (!info.isFile()) throw new Error(`ожидался обычный файл: ${display}`);
  if (info.size > maxFileBytes) throw new Error(`файл больше 10 МиБ: ${display}`);
  return display;
}

async function collectDirectory(path: string, parts: string[]): Promise<string[]> {
  const files: string[] = [];
  for (const entry of await children(path)) {
    const child = join(path, entry.name);
    const childParts = [...parts, entry.name];
    if (entry.isDirectory()) files.push(...await collectDirectory(child, childParts));
    else files.push(await checkFile(child, childParts));
  }
  return files;
}

export async function validateContent(contentRoot: string) {
  const root = resolve(contentRoot);
  const { cards, errors } = await readCards(root);
  const warnings: string[] = [];
  const materials = new Map<string, Entry>();
  const attachments: string[] = [];
  checkRelations(cards, errors, warnings);

  for (const card of cards) {
    if (card.kind !== 'materials') continue;
    const { data, path, title } = card;
    const directory = posix.dirname(path);
    const files = new Set<string>();
    let wholeFolder = false;
    try {
      const subject = data.subject === undefined ? undefined : id(data.subject, 'subject');
      const offering = data.offering === undefined ? undefined : id(data.offering, 'offering');
      const scope = subject ? `${subject}/${offering ?? 'general'}` : 'unassigned';
      const expected = `materials/${scope}/${card.id}/index.md`;
      if (path !== expected) errors.push(`${path}: ожидаемый путь: ${expected}`);

      for (const [i, value] of list(data, 'files').entries()) {
        const key = `files[${i}]`;
        try {
          const file = fields(value, key);
          const kind = file.kind === undefined ? 'file' : file.kind;
          if (kind !== 'file' && kind !== 'directory') throw new Error('kind: ожидается file или directory');
          if (file.title !== undefined) nonempty(file.title, 'title');
          const parts = segments(nonempty(file.path, 'path'));
          if (parts.length === 1 && kind === 'directory') wholeFolder = true;
          for (const attachedPath of await collectFiles(join(root, directory), parts, kind)) {
            if (files.has(attachedPath)) warnings.push(`${path}: ${key}: повторное вложение ${attachedPath}`);
            files.add(attachedPath);
          }
        } catch (error) {
          errors.push(`${path}: ${key}: ${message(error)}`);
        }
      }
      if (!wholeFolder && (await children(join(root, directory))).some(e => e.name === 'files' && e.isDirectory())) {
        for (const file of await collectDirectory(join(root, directory, 'files'), ['files'])) {
          if (!files.has(file)) errors.push(`${path}: вложение не объявлено в files: ${file}`);
        }
      }
    } catch (error) {
      // Ошибки типов subject, offering и files уже выведены при проверке связей.
      const detail = `${path}: ${message(error)}`;
      if (!errors.includes(detail)) errors.push(detail);
    }
    for (const file of files) attachments.push(`${directory}/${file}`);
    materials.set(card.id, { path, title, files: [...files].sort() });
  }
  checkMarkdown(cards, attachments, errors, warnings);
  const counts = { cards: cards.length, materials: materials.size, files: attachments.length };
  return { cards, materials, counts, errors, warnings };
}
