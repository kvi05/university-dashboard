import { fields, id, list, message, nonempty, type Card, type Fields, type Kind } from './cards.ts';

type Report = (issue: string) => void;

function checkPeriod(value: unknown, key: string) {
  if (value === undefined) return;
  const period = fields(value, key);
  const year = nonempty(period.academic_year, `${key}.academic_year`);
  const match = /^(\d{4})\/(\d{4})$/.exec(year);
  if (!match || Number(match[1]) + 1 !== Number(match[2])) {
    throw new Error(`${key}.academic_year: ожидаются два последовательных года, например "2025/2026"`);
  }
  if (period.term !== undefined && period.term !== 'autumn' && period.term !== 'spring') {
    throw new Error(`${key}.term: ожидается autumn или spring`);
  }
}

function checkDates(data: Fields, key: string) {
  function date(name: string) {
    if (data[name] === undefined) return;
    const value = nonempty(data[name], `${key}.${name}`);
    const parsed = new Date(value);
    if (!/^\d{4}-\d\d-\d\d$/.test(value) || isNaN(parsed.valueOf()) || parsed.toISOString().slice(0, 10) !== value) {
      throw new Error(`${key}.${name}: ожидается существующая дата ГГГГ-ММ-ДД`);
    }
    return value;
  }
  const start = date('valid_from');
  const end = date('valid_until');
  if (start && end && start >= end) throw new Error(`${key}: valid_until должна быть позже valid_from`);
}

function checkLinks(data: Fields, prefix = '') {
  for (const [i, value] of list(data, 'links').entries()) {
    const key = `${prefix}links[${i}]`;
    const link = fields(value, key);
    const url = URL.parse(nonempty(link.url, `${key}.url`));
    if (!url || !['https:', 'http:'].includes(url.protocol)) {
      throw new Error(`${key}.url: ожидается адрес HTTP или HTTPS`);
    }
    nonempty(link.title, `${key}.title`);
  }
}

export function checkRelations(cards: Card[], errors: string[], warnings: string[]) {
  // Сначала регистрируем ID. Ссылка может вести к записи из того же набора правок.
  const byId = new Map<string, Card>();
  const locations = new Map<string, string>();
  const revisions = new Set<string>();
  const placements = new Map<string, { revision: string; subject: string }>();

  function register(value: string, location: string) {
    const first = locations.get(value);
    if (first) errors.push(`${location}: повторяющийся ID ${value}, первая запись: ${first}`);
    else locations.set(value, location);
  }

  for (const card of cards) {
    register(card.id, card.path);
    if (!byId.has(card.id)) byId.set(card.id, card);
    if (card.kind !== 'materials' && card.path !== `${card.kind}/${card.id}.md`) {
      errors.push(`${card.path}: ожидаемый путь: ${card.kind}/${card.id}.md`);
    }
  }

  for (const { path, data, kind } of cards) {
    if (kind !== 'curricula') continue;
    try {
      for (const [i, item] of list(data, 'revisions').entries()) {
        const key = `revisions[${i}]`;
        const row = fields(item, key);
        const revision = id(row.id, `${key}.id`);
        register(revision, `${path}: ${key}`);
        revisions.add(revision);
        for (const [j, value] of list(row, 'placements').entries()) {
          const field = `${key}.placements[${j}]`;
          const entry = fields(value, field);
          const placement = id(entry.id, `${field}.id`);
          register(placement, `${path}: ${field}`);
          const subject = id(entry.subject, `${field}.subject`);
          if (byId.get(subject)?.kind !== 'subjects') errors.push(`${path}: ${field}.subject: неизвестный предмет: ${subject}`);
          if (typeof entry.semester !== 'number' || !Number.isInteger(entry.semester) || entry.semester < 1) {
            errors.push(`${path}: ${field}.semester: ожидается положительный целый номер семестра`);
          }
          placements.set(placement, { revision, subject });
        }
      }
    } catch (error) {
      errors.push(`${path}: ${message(error)}`);
    }
  }

  for (const { path, data, kind, body } of cards) {
    const issue: Report = detail => errors.push(`${path}: ${detail}`);
    const warn: Report = detail => warnings.push(`${path}: ${detail}`);
    function reference(value: unknown, key: string, target: Kind, problem: string) {
      const ref = id(value, key);
      const card = byId.get(ref);
      if (card?.kind === target) return card;
      issue(`${key}: ${problem}: ${ref} (ожидается ${target}/)`);
    }
    function checkLists(row: Fields, keys: ('groups' | 'teachers' | 'tags')[], prefix = '') {
      for (const key of keys) {
        for (const [i, value] of list(row, key).entries()) {
          reference(value, `${prefix}${key}[${i}]`, key, `неизвестная ссылка в ${key}`);
        }
      }
    }
    try {
      checkLinks(data);
      checkPeriod(data.period, 'period');
      checkLists(data, ['tags']);
      for (const [i, value] of list(data, 'notes').entries()) {
        const key = `notes[${i}]`;
        const note = fields(value, key);
        register(id(note.id, `${key}.id`), `${path}: ${key}`);
        nonempty(note.text, `${key}.text`);
        checkPeriod(note.period, `${key}.period`);
        checkLinks(note, `${key}.`);
        checkLists(note, ['teachers', 'groups'], `${key}.`);
      }

      if ((kind === 'subjects' || kind === 'materials') && !body) issue('требуется краткое описание после блока YAML');
      if (kind === 'departments') {
        if (data.university !== undefined) reference(data.university, 'university', 'universities', 'неизвестный вуз');
        if (data.parent !== undefined) reference(data.parent, 'parent', 'departments', 'неизвестное подразделение');
        if (data.parent === undefined && data.university === undefined) warn('не указан вуз или родительское подразделение');
      }
      if (kind === 'programs') {
        if (data.department !== undefined) reference(data.department, 'department', 'departments', 'неизвестное подразделение');
        else warn('нет department, направление не попадёт в выборку по факультету');
      }
      if (kind === 'groups' || kind === 'curricula') {
        if (data.program !== undefined) reference(data.program, 'program', 'programs', 'неизвестная программа');
        else warn('не указана программа (program)');
      }
      if (kind === 'materials') {
        nonempty(data.type, 'type');
        if (data.author !== undefined) nonempty(data.author, 'author');
        if (data.subject === undefined && !list(data, 'tags').length) issue('требуется предмет или хотя бы один тематический тег');
        if (!list(data, 'files').length && !list(data, 'links').length) issue('требуется вложение или внешняя ссылка');
        if (data.subject !== undefined) reference(data.subject, 'subject', 'subjects', 'неизвестный предмет');
        checkLists(data, ['teachers', 'groups']);
        if (data.offering !== undefined) {
          const offering = reference(data.offering, 'offering', 'offerings', 'неизвестное проведение');
          if (offering && data.subject !== offering.data.subject) {
            issue(`предмет проведения: ${offering.data.subject}, в карточке указан другой предмет или поле пропущено`);
          }
        }
      }
      if (kind !== 'offerings') continue;
      reference(data.subject, 'subject', 'subjects', 'неизвестный предмет');
      const groups = new Set<string>();
      for (const [i, value] of list(data, 'contexts').entries()) {
        const key = `contexts[${i}]`;
        const context = fields(value, key);
        const group = id(context.group, `${key}.group`);
        reference(group, `${key}.group`, 'groups', 'неизвестная группа в contexts');
        groups.add(group);
        if (context.curriculum_revision !== undefined && !revisions.has(id(context.curriculum_revision, `${key}.curriculum_revision`))) {
          issue(`${key}: неизвестная версия плана: ${context.curriculum_revision}`);
        }
        if (context.placement !== undefined) {
          const placement = placements.get(id(context.placement, `${key}.placement`));
          if (!placement) issue(`${key}: неизвестное размещение: ${context.placement}`);
          else {
            if (placement.subject !== data.subject) issue(`${key}: предмет размещения не совпадает с проведением`);
            if (context.curriculum_revision !== undefined && placement.revision !== context.curriculum_revision) {
              issue(`${key}: размещение относится к другой версии плана`);
            }
          }
        }
      }
      if (!groups.size || data.period === undefined) warn('для точной выборки нужны группа в contexts и период проведения');
      for (const [i, value] of list(data, 'teaching').entries()) {
        const key = `teaching[${i}]`;
        const assignment = fields(value, key);
        if (assignment.id !== undefined) register(id(assignment.id, `${key}.id`), `${path}: ${key}`);
        else warn(`${key}: не указан ID назначения`);
        if (assignment.activity !== undefined) nonempty(assignment.activity, `${key}.activity`);
        else warn(`${key}: не указан вид занятия (activity)`);
        reference(assignment.teacher, `${key}.teacher`, 'teachers', 'неизвестный преподаватель в teaching');
        for (const [j, group] of list(assignment, 'groups').entries()) {
          const target = reference(group, `${key}.groups[${j}]`, 'groups', 'неизвестная группа в teaching');
          if (target && groups.size && !groups.has(target.id)) issue(`${key}: группа назначения вне проведения: ${target.id}`);
        }
        checkDates(assignment, key);
      }
    } catch (error) {
      issue(message(error));
    }
  }
}
