import type { Card, Fields, Kind } from '../../scripts/cards.ts';

export const types = {
  subjects: ['Предмет', 'Предметы'], teachers: ['Преподаватель', 'Преподаватели'],
  materials: ['Материал', 'Материалы'], offerings: ['Проведение', 'Проведения'],
  groups: ['Учебная группа', 'Учебные группы'], programs: ['Направление', 'Направления'],
  departments: ['Подразделение', 'Подразделения'], curricula: ['Учебный план', 'Учебные планы'],
  universities: ['Вуз', 'Вузы'], notes: ['Заметка', 'Заметки'], tags: ['Тег', 'Теги'],
} satisfies Record<Kind | 'notes', [string, string]>;
export type Category = keyof typeof types;
export type RecordCard = Omit<Card, 'kind'> & { kind: Category; parent?: string };
export type Scope = {
  department?: string; program?: string; group?: string; teacher?: string;
  period?: string; semester?: string;
};
export type Filters = Scope & { tag?: string; type?: string; coverage?: string };
export interface Link { url: string; title: string }
export interface Assignment { teacher: string; groups?: string[]; activity?: string; valid_from?: string; valid_until?: string }
export interface Place { id: string; subject: string; semester: number }
export interface Revision { id: string; placements?: Place[] }
interface Context { group: string; curriculum_revision?: string; placement?: string }
export function rows<T>(data: Fields, key: string): T[] {
  return Array.isArray(data[key]) ? data[key] as T[] : [];
}
export function str(value: unknown): string {
  return typeof value === 'string' ? value : '';
}
export function unique<T>(items: T[]) { return [...new Set(items.filter(Boolean))]; }
export function periodKey(period: unknown) {
  if (!period) return '';
  const { academic_year, term } = period as { academic_year: string; term?: string };
  return [academic_year, term].filter(Boolean).join('-');
}
export function periodName(period?: string) {
  if (!period) return 'Период не указан';
  const [year, term] = period.split('-');
  if (!term) return `${year} уч. год`;
  const [start, end] = year.split('/');
  return term === 'autumn' ? `Осень ${start}` : `Весна ${end}`;
}
export function materialName(type: string) {
  return ({
    'completed-work': 'Выполненная работа', reference: 'Справочник', guide: 'Инструкция',
    notes: 'Конспект', manual: 'Методичка', assignment: 'Задание',
  } as Record<string, string>)[type] || type;
}
export function activityName(key?: string) {
  return key ? ({ lecture: 'Лекции', laboratory: 'Лабораторные', practice: 'Практика', seminar: 'Семинары' } as Record<string, string>)[key] || key : 'Занятия';
}

export interface Entry extends RecordCard {
  scopes: Scope[];
  files: string[];
  links: Link[];
  tags: string[];
  period: string;
  coverage: string;
  related: string[];
  contextual: string[];
  hint: string;
  meta: string[];
}

export function matchesScope(scopes: Scope[], filters: Scope) {
  return scopes.some(scope => (Object.keys(filters) as (keyof Scope)[]).every(key => !filters[key] || filters[key] === scope[key]));
}

export function makeCatalog(cards: Card[], materials: Map<string, { files: string[] }>) {
  const sources: RecordCard[] = [...cards];
  for (const card of cards) {
    for (const note of rows<Fields>(card.data, 'notes')) {
      sources.push({ id: str(note.id), kind: 'notes', title: str(note.title) || `Заметка · ${card.title}`,
        body: str(note.text), data: note, aliases: [], path: card.path, parent: card.id });
    }
  }
  const index = new Map<string, Entry>();
  for (const source of sources) {
    const { data, id } = source;
    index.set(id, { ...source, scopes: [], files: materials.get(id)?.files ?? [],
      tags: rows<string>(data, 'tags'), links: rows<Link>(data, 'links'), period: periodKey(data.period),
      related: [], contextual: [], meta: [], hint: '', coverage: '' });
  }
  const all = [...index.values()];
  const get = (id: unknown) => index.get(str(id));
  const select = (kind: Category) => all.filter(e => e.kind === kind);
  const title = (id: unknown) => get(id)?.title || '';
  const short = (id: unknown) => get(id)?.aliases[0] || title(id);
  const related = (e: Entry, kind: Category) => e.related.map(id => index.get(id)!).filter(other => other.kind === kind);

  function connect(a: Entry, ref: unknown, contextual = false) {
    const b = get(ref);
    if (!b || b === a) return;
    for (const [from, to] of [[a, b], [b, a]]) {
      const field = contextual ? 'contextual' : 'related';
      if (!from[field].includes(to.id)) from[field].push(to.id);
    }
  }

  function programScope(program: string): Scope {
    return { program, department: str(get(program)?.data.department) };
  }
  function groupScope(group: string): Scope {
    return { group, ...programScope(str(get(group)?.data.program)) };
  }

  // В одной строке храним одну комбинацию группы, периода, семестра и преподавателя.
  // Совпадения из разных лет и групп не должны складываться в один результат.
  const places = new Map<string, Place>();
  for (const e of all) {
    for (const tag of e.tags) connect(e, tag);
    switch (e.kind) {
      case 'departments':
        connect(e, e.data.university);
        connect(e, e.data.parent);
        e.scopes.push({ department: e.id });
        break;
      case 'programs':
        connect(e, e.data.department);
        e.scopes.push(programScope(e.id));
        break;
      case 'groups':
        connect(e, e.data.program);
        e.scopes.push(groupScope(e.id));
        break;
      case 'curricula': {
        connect(e, e.data.program);
        const program = programScope(str(e.data.program));
        e.scopes.push(program);
        for (const rev of rows<Revision>(e.data, 'revisions')) {
          for (const place of rev.placements ?? []) {
            places.set(place.id, place);
            connect(e, place.subject);
            const scope = { ...program, semester: String(place.semester) };
            e.scopes.push(scope);
            get(place.subject)?.scopes.push(scope);
          }
        }
        break;
      }
    }
  }
  for (const e of select('offerings')) {
    const subject = get(e.data.subject)!;
    connect(e, subject.id);
    const assignments = rows<Assignment>(e.data, 'teaching');
    const contexts = rows<Context>(e.data, 'contexts');
    for (const a of assignments) {
      connect(e, a.teacher);
      connect(subject, a.teacher);
    }
    const addScope = (group: string, placement?: string) => {
      const place = places.get(placement || '');
      const base = { ...groupScope(group), period: e.period, semester: place && String(place.semester) };
      if (group) {
        connect(e, group);
        connect(subject, group);
        connect(subject, base.program);
        get(group)?.scopes.push(base);
      }
      const teachers = unique(assignments.filter(a => !a.groups?.length || a.groups.includes(group)).map(a => a.teacher));
      for (const teacher of teachers.length ? teachers : ['']) {
        const scope = { ...base, teacher };
        e.scopes.push(scope);
        subject.scopes.push(scope);
        get(teacher)?.scopes.push(scope);
      }
    };
    if (contexts.length) for (const c of contexts) addScope(c.group, c.placement);
    else {
      const groups = unique(assignments.flatMap(a => a.groups ?? []));
      for (const group of groups.length ? groups : ['']) addScope(group);
    }
  }

  for (const e of [...select('materials'), ...select('notes')]) {
    const parent = get(e.parent ?? e.data.offering);
    const teachers = rows<string>(e.data, 'teachers');
    const groups = rows<string>(e.data, 'groups');
    const subject = str(e.data.subject) || str(parent?.data.subject);
    connect(e, subject);
    connect(e, parent?.id);
    for (const teacher of teachers) connect(e, teacher);
    for (const group of groups) connect(e, group);
    if (!e.period && parent?.kind === 'offerings') e.period = parent.period;
    const context = parent?.kind === 'offerings' ? parent.scopes : [];
    const applies = context.filter(s => !groups.length || groups.includes(s.group || ''));
    const bases: Scope[] = applies.length ? applies : groups.length ? groups.map(groupScope) : [{}];
    for (const base of bases) {
      if (base.group && !groups.length) connect(e, base.group, true);
      if (base.teacher && !teachers.includes(base.teacher)) connect(e, base.teacher, true);
      for (const teacher of teachers.length ? teachers : ['']) {
        e.scopes.push({ ...base, teacher, period: e.period });
      }
    }
  }
  for (const e of all) {
    e.contextual = e.contextual.filter(id => !e.related.includes(id));
    if (!e.scopes.length) e.scopes.push({});
    const hasText = Boolean(e.body.trim());
    const enough = e.kind === 'offerings' ? e.period && e.scopes.some(s => s.group && s.teacher)
      : e.kind === 'subjects' ? related(e, 'offerings').length && related(e, 'materials').length
      : e.kind === 'materials' ? e.period && e.data.subject && e.data.author
      : e.kind === 'teachers' ? e.links.length && related(e, 'subjects').length
      : e.kind === 'notes' ? e.period : e.related.length;
    e.coverage = !hasText ? 'Заготовка' : enough ? 'Основные разделы заполнены' : 'Частично заполнено';
    e.hint = e.aliases[0] || '';
    if (e.kind === 'subjects') {
      e.meta = unique(e.scopes.map(s => short(s.program)));
      e.meta.push(...related(e,'teachers').slice(0, 2).map(t => short(t.id)));
    } else if (e.kind === 'teachers') {
      e.meta = related(e, 'subjects').map(s => s.title);
    } else if (e.kind === 'materials') {
      e.hint = materialName(str(e.data.type));
      e.meta = [e.hint, periodName(e.period)];
    } else if (e.kind === 'offerings') {
      e.meta = related(e, 'teachers').map(t => short(t.id));
    } else if (e.kind === 'groups') {
      e.meta = [title(e.data.program)];
    } else if (e.kind === 'programs') {
      e.meta = [str(e.data.code), short(e.data.department)];
    } else if (e.kind === 'notes') {
      e.meta = [periodName(e.period)];
    } else e.meta = [e.hint, short(e.data.university)];
    e.meta = e.meta.filter(Boolean);
  }
  const order = Object.keys(types);
  all.sort((a, b) => order.indexOf(a.kind) - order.indexOf(b.kind) || a.title.localeCompare(b.title, 'ru'));
  return { all, index, select, related, get, title, short };
}
