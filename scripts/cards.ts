import { lstat, readFile, readdir } from 'node:fs/promises';
import { join } from 'node:path';
import { JSON_SCHEMA, load } from 'js-yaml';

const catalogs = [
  'universities', 'departments', 'programs', 'curricula', 'groups',
  'subjects', 'teachers', 'tags', 'offerings', 'materials',
] as const;

export type Kind = typeof catalogs[number];
export type Fields = Record<string, unknown>;
export type Card = {
  kind: Kind;
  path: string; // Относительно корня данных, с '/' на всех платформах.
  id: string;
  title: string;
  aliases: string[];
  data: Fields;
  body: string;
};

export function message(error: unknown): string {
  return error instanceof Error ? error.message : String(error);
}

export function fields(value: unknown, name: string): Fields {
  if (typeof value !== 'object' || value === null || Array.isArray(value)) {
    throw new Error(`${name}: ожидается объект с полями`);
  }
  return value as Fields;
}

export function nonempty(value: unknown, name: string): string {
  if (typeof value !== 'string' || !value.trim()) throw new Error(`${name}: ожидается непустая строка`);
  return value;
}

export function id(value: unknown, name: string): string {
  const result = nonempty(value, name);
  if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(result)) throw new Error(`${name}: недопустимый ID`);
  return result;
}

export function list(data: Fields, key: string): unknown[] {
  const value = data[key];
  if (value === undefined) return [];
  if (!Array.isArray(value)) throw new Error(`${key}: ожидается список`);
  return value;
}

export async function children(directory: string) {
  if (!(await lstat(directory)).isDirectory()) throw new Error(`ожидался обычный каталог: ${directory}`);
  return (await readdir(directory, { withFileTypes: true }))
    .sort((a, b) => a.name < b.name ? -1 : a.name === b.name ? 0 : 1);
}

async function parseCard(root: string, kind: Kind, path: string): Promise<Card> {
  const file = join(root, path);
  if (!(await lstat(file)).isFile()) throw new Error('ожидался обычный файл');
  const markdown = await readFile(file, 'utf8');
  const match = /^(?:\uFEFF)?---[ \t]*\r?\n([\s\S]*?)^---[ \t]*(?:\r?\n|$)/m.exec(markdown);
  if (!match || match.index !== 0) throw new Error('в начале файла ожидается блок YAML');
  const data = fields(load(match[1], { schema: JSON_SCHEMA }), 'YAML');
  return {
    kind, path, data, body: markdown.slice(match[0].length).trim(),
    id: id(data.id, 'id'), title: nonempty(data.title, 'title'),
    aliases: list(data, 'aliases').map((value, i) => nonempty(value, `aliases[${i}]`)),
  };
}

// Глубина известна из схемы. Не спускаемся в files/, даже если там есть index.md.
export async function readCards(root: string) {
  const cards: Card[] = [];
  const errors: string[] = [];

  async function read(kind: Kind, path: string) {
    try {
      cards.push(await parseCard(root, kind, path));
    } catch (error) {
      errors.push(`${path}: ${message(error)}`);
    }
  }

  async function scan(kind: Kind, parts: string[]) {
    const directory = parts.join('/');
    try {
      const entries = await children(join(root, directory));
      if (kind === 'materials' && parts.length === (parts[1] === 'unassigned' ? 3 : 4)) {
        const path = `${directory}/index.md`;
        if (entries.some(e => e.name === 'index.md')) await read(kind, path);
        else errors.push(`${path}: нет карточки материала`);
        for (const entry of entries) {
          if (entry.name === 'index.md' || (entry.name === 'files' && entry.isDirectory())) continue;
          errors.push(`${directory}/${entry.name}: рядом с index.md допустима только папка files/`);
        }
        return;
      }
      for (const entry of entries) {
        const path = `${directory}/${entry.name}`;
        if (entry.isFile() && entry.name === '.gitkeep') continue;
        if (kind === 'materials') {
          if (entry.isDirectory()) await scan(kind, [...parts, entry.name]);
          else errors.push(`${path}: ожидалась папка материала`);
        } else if (entry.name.endsWith('.md')) {
          await read(kind, path);
        } else {
          errors.push(`${path}: ожидается карточка ${kind}/<id>.md без вложенных каталогов`);
        }
      }
    } catch (error) {
      errors.push(`${directory}: ${message(error)}`);
    }
  }

  const entries = await children(root);
  for (const entry of entries) {
    if (entry.isFile() && entry.name === '.gitkeep') continue;
    if (!catalogs.some(kind => kind === entry.name)) errors.push(`${entry.name}: неизвестный путь в корне данных`);
  }
  for (const kind of catalogs) {
    if (entries.some(e => e.name === kind)) await scan(kind, [kind]);
  }
  if (!cards.length && !errors.length) {
    errors.push('Не найдено карточек. Укажите корень данных с каталогами типов (обычно content).');
  }
  return { cards, errors };
}

export function findCards(cards: Card[], query: string): Card[] {
  const search = query.trim().toLowerCase();
  return cards.filter(({ id, title, aliases, data }) =>
    [id, title, ...aliases, data.code].some(value =>
      typeof value === 'string' && value.toLowerCase().includes(search)));
}
