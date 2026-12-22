import { fields, id, list, message, nonempty, type Card, type Fields, type Kind } from './cards.ts';
import { checkSchema } from './schema.ts';

type Report = (issue: string) => void;
const assessments = new Set([
  'Зачёт', 'Экзамен', 'Дифференцированный зачёт', 'Курсовая работа', 'Курсовой проект',
  'Реферат', 'Расчётно-графическая работа', 'Контрольная работа', 'Защита ВКР', 'Государственный экзамен',
]);

function checkCycles(edges: Map<string, string[]>, byId: Map<string, Card>, errors: string[]) {
  const done = new Set<string>();
  const path = new Set<string>();
  function visit(key: string) {
    if (done.has(key)) return;
    if (path.has(key)) {
      const chain = [...path];
      errors.push(`${byId.get(key)?.path}: цикл связей: ${[...chain.slice(chain.indexOf(key)), key].join(' → ')}`);
      return;
    }
    path.add(key);
    for (const target of edges.get(key) ?? []) visit(target);
    path.delete(key);
    done.add(key);
  }
  for (const key of edges.keys()) visit(key);
}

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

function checkDates(data: Fields, key: string, period: Fields | undefined) {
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
  // Точные даты начала занятий у вуза могут меняться. Проверяем только
  // однозначное отсутствие пересечения даже с двумя календарными годами.
  if (period) {
    const [first, last] = String(period.academic_year).split('/');
    if ((end && end <= first + '-01-01') || (start && start > last + '-12-31')) {
      throw new Error(`${key}: назначение вне учебного года проведения ${period.academic_year}`);
    }
  }
}

function checkAudience(row: Fields, offering: Fields, prefix: string, issue: Report, warn: Report) {
  // Соседняя карточка может быть ещё не проверена или содержать ошибку.
  const contexts = Array.isArray(offering.contexts) ? offering.contexts : [];
  const groups = new Set(contexts.map(c => c?.group).filter(Boolean));
  const audience = list(row, 'groups');
  for (const group of audience) {
    if (groups.size && !groups.has(group)) issue(`${prefix}groups: учебная группа вне проведения: ${group}`);
  }
  if (!prefix && row.period && offering.period) {
    const a = row.period as Fields;
    const b = offering.period as Fields;
    if (a.academic_year !== b.academic_year || (a.term && b.term && a.term !== b.term)) {
      issue('period: период материала противоречит периоду проведения');
    }
  }
  const teaching = Array.isArray(offering.teaching) ? offering.teaching : [];
  for (const teacher of list(row, 'teachers')) {
    const assigned = teaching.filter(a => a?.teacher === teacher);
    if (teaching.length && !assigned.length) {
      warn(`${prefix}teachers: у преподавателя нет известного назначения в проведении: ${teacher}`);
    } else if (assigned.length && audience.length && !assigned.some(a =>
      !Array.isArray(a.groups) || !a.groups.length || audience.some(g => a.groups.includes(g)))) {
      warn(`${prefix}teachers: проверьте назначение ${teacher} для выбранных учебных групп`);
    }
  }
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
  const revisions = new Map<string, { program: unknown; semesters: Set<number> }>();
  const placements = new Map<string, { revision: string; subject: string; semester: unknown }>();
  const history = new Map<string, { revision: string; semester: number }>();
  const edges = new Map<string, string[]>();

  function register(value: string, location: string) {
    const first = locations.get(value);
    if (first) errors.push(`${location}: повторяющийся ID ${value}, первая запись: ${first}`);
    else locations.set(value, location);
  }

  for (const card of cards) {
    checkSchema(card, errors);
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
        const semesters = new Set<number>();
        const placed = new Map<string, Set<unknown>>();
        revisions.set(revision, { program: data.program, semesters });
        for (const [j, value] of list(row, 'placements').entries()) {
          const field = `${key}.placements[${j}]`;
          const entry = fields(value, field);
          const placement = id(entry.id, `${field}.id`);
          register(placement, `${path}: ${field}`);
          const subject = id(entry.subject, `${field}.subject`);
          if (byId.get(subject)?.kind !== 'subjects') errors.push(`${path}: ${field}.subject: неизвестный предмет: ${subject}`);
          if (typeof entry.semester !== 'number' || !Number.isInteger(entry.semester) || entry.semester < 1) {
            errors.push(`${path}: ${field}.semester: ожидается положительный целый номер семестра`);
          } else {
            semesters.add(entry.semester);
            if (entry.semester > 12) warnings.push(`${path}: ${field}.semester: проверьте номер семестра ${entry.semester}`);
            const key = subject + '/' + entry.semester;
            const units = placed.get(key) ?? new Set();
            if (units.has(entry.department)) errors.push(`${path}: ${field}: повтор размещения ${key} в версии ${revision}`);
            else if (units.size) warnings.push(`${path}: ${field}: несколько подразделений для ${key} в версии ${revision}`);
            units.add(entry.department);
            placed.set(key, units);
          }
          if (entry.department !== undefined && byId.get(id(entry.department, `${field}.department`))?.kind !== 'departments') {
            errors.push(`${path}: ${field}.department: неизвестное подразделение: ${entry.department}`);
          }
          list(entry, 'assessments').forEach((value, n) => {
            const control = nonempty(value, `${field}.assessments[${n}]`);
            if (!assessments.has(control)) warnings.push(`${path}: ${field}.assessments[${n}]: проверьте форму контроля «${control}»`);
          });
          placements.set(placement, { revision, subject, semester: entry.semester });
        }
      }
    } catch (error) {
      errors.push(`${path}: ${message(error)}`);
    }
  }

  for (const group of cards.filter(c => c.kind === 'groups')) {
    try {
      for (const [i, value] of list(group.data, 'curriculum_history').entries()) {
        const key = `curriculum_history[${i}]`;
        const record = fields(value, key);
        checkPeriod(record, key);
        if (record.name !== undefined) nonempty(record.name, `${key}.name`);
        const revision = id(record.revision, `${key}.revision`);
        const plan = revisions.get(revision);
        if (!plan) throw new Error(`${key}: неизвестная версия плана: ${revision}`);
        if (plan.program && group.data.program && plan.program !== group.data.program) {
          throw new Error(`${key}: учебный план относится к другой программе`);
        }
        if (record.autumn === undefined && record.spring === undefined) throw new Error(`${key}: укажите autumn или spring`);
        for (const term of ['autumn', 'spring']) {
          const semester = record[term];
          if (semester === undefined) continue;
          if (typeof semester !== 'number' || !plan.semesters.has(semester)) throw new Error(`${key}.${term}: семестр отсутствует в версии плана`);
          const period = `${group.id}/${record.academic_year}/${term}`;
          if (history.has(period)) throw new Error(`${key}: повторная привязка периода ${period}`);
          history.set(period, { revision, semester });
        }
      }
    } catch (error) {
      errors.push(`${group.path}: ${message(error)}`);
    }
  }

  for (const { path, data, kind, body, id: cardId } of cards) {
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
        if (kind === 'offerings') checkAudience(note, data, `${key}.`, issue, warn);
      }

      if ((kind === 'subjects' || kind === 'materials') && !body) issue('требуется краткое описание после блока YAML');
      if (kind === 'departments') {
        if (data.university !== undefined) reference(data.university, 'university', 'universities', 'неизвестный вуз');
        if (data.parent !== undefined) {
          const parent = reference(data.parent, 'parent', 'departments', 'неизвестное подразделение');
          if (parent) edges.set(cardId, [parent.id]);
        }
        if (data.parent === undefined && data.university === undefined) warn('не указан вуз или родительское подразделение');
      }
      if (kind === 'programs' || kind === 'curricula') {
        if (data.department !== undefined) reference(data.department, 'department', 'departments', 'неизвестное подразделение');
        else if (kind === 'programs') warn('нет department, направление не попадёт в выборку по факультету');
      }
      if (kind === 'groups' || kind === 'curricula') {
        if (data.program !== undefined) reference(data.program, 'program', 'programs', 'неизвестная программа');
        else warn('не указана программа (program)');
      }
      if (kind === 'groups') {
        if (data.status !== undefined && data.status !== 'active' && data.status !== 'disbanded') {
          issue('status: ожидается active или disbanded');
        }
        const previous: string[] = [];
        for (const value of list(data, 'predecessors')) {
          const group = reference(value, 'predecessors', 'groups', 'неизвестная учебная группа');
          if (group) previous.push(group.id);
        }
        edges.set(cardId, previous);
      }
      if (kind === 'materials') {
        const type = nonempty(data.type, 'type');
        if (!['completed-work','reference','guide','notes','manual','assignment'].includes(type)) {
          warn(`type: проверьте тип материала «${type}»`);
        }
        if (data.author !== undefined) nonempty(data.author, 'author');
        if (data.subject === undefined && !list(data, 'tags').length) issue('требуется предмет или хотя бы один тематический тег');
        if (!list(data, 'files').length && !list(data, 'links').length) issue('требуется вложение или внешняя ссылка');
        if (data.subject !== undefined) reference(data.subject, 'subject', 'subjects', 'неизвестный предмет');
        checkLists(data, ['teachers', 'groups']);
        if (data.offering !== undefined) {
          const offering = reference(data.offering, 'offering', 'offerings', 'неизвестное проведение');
          if (offering) checkAudience(data, offering.data, '', issue, warn);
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
        const owner = reference(group, `${key}.group`, 'groups', 'неизвестная группа в contexts');
        if (groups.has(group)) issue(`${key}.group: повтор учебной группы ${group}`);
        groups.add(group);
        const period = data.period as Fields | undefined;
        const expected = history.get(`${group}/${period?.academic_year}/${period?.term}`);
        const placement = context.placement === undefined ? undefined : placements.get(id(context.placement, `${key}.placement`));
        const version = context.curriculum_revision ?? placement?.revision;
        const program = revisions.get(String(version))?.program;
        if (program && owner?.data.program && program !== owner.data.program) issue(`${key}: учебный план относится к другой программе`);
        if (period && !expected && version) {
          const terms = ['autumn', 'spring'].map(term => history.get(`${group}/${period.academic_year}/${term}`));
          if (!period.term && terms.every(t => t && (t.revision !== version || (placement && t.semester !== placement.semester)))) {
            issue(`${key}: размещение или версия не соответствует ни одному периоду учебного года`);
          } else {
            warn(`${key}: нет точной привязки периода к истории учебной группы ${group}`);
          }
        }
        if (expected && context.curriculum_revision && expected.revision !== context.curriculum_revision) {
          issue(`${key}: версия плана не совпадает с историей группы`);
        }
        if (context.curriculum_revision !== undefined && !revisions.has(id(context.curriculum_revision, `${key}.curriculum_revision`))) {
          issue(`${key}: неизвестная версия плана: ${context.curriculum_revision}`);
        }
        if (context.placement !== undefined) {
          if (!placement) issue(`${key}: неизвестное размещение: ${context.placement}`);
          else {
            if (placement.subject !== data.subject) issue(`${key}: предмет размещения не совпадает с проведением`);
            if (expected && (expected.semester !== placement.semester || expected.revision !== placement.revision)) {
              issue(`${key}: размещение не соответствует периоду учебной группы`);
            }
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
        if (assignment.activity !== undefined) {
          const activity = nonempty(assignment.activity, `${key}.activity`);
          if (!['lecture','laboratory','practice','seminar'].includes(activity)) warn(`${key}.activity: проверьте вид занятия «${activity}»`);
        }
        else warn(`${key}: не указан вид занятия (activity)`);
        reference(assignment.teacher, `${key}.teacher`, 'teachers', 'неизвестный преподаватель в teaching');
        for (const [j, group] of list(assignment, 'groups').entries()) {
          const target = reference(group, `${key}.groups[${j}]`, 'groups', 'неизвестная группа в teaching');
          if (target && groups.size && !groups.has(target.id)) issue(`${key}: группа назначения вне проведения: ${target.id}`);
        }
        checkDates(assignment, key, data.period as Fields | undefined);
      }
    } catch (error) {
      issue(message(error));
    }
  }
  checkCycles(edges, byId, errors);
}
