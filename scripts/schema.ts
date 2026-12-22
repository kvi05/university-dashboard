import { type Card, type Fields, type Kind } from './cards.ts';

// Имена полей и дополнительные ограничения. Обязательные поля, форматы и
// внешние ключи проверяются там, где известен контекст записи.
type Rule = 'value' | 'text' | 'unique' | { each: Schema } | { object: Schema };
type Schema = Record<string, Rule>;
const period = { object: { academic_year: 'value', term: 'value' } } as const;
const links = { each: { title: 'value', url: 'value' } } as const;
const common: Schema = {
  id: 'value', title: 'value', aliases: 'unique', tags: 'unique', period, links,
  notes: { each: {
    id: 'value', text: 'value', title: 'text', period, links, groups: 'unique', teachers: 'unique',
  } },
};
const schemas: Record<Kind, Schema> = {
  universities: {}, subjects: {}, teachers: {}, tags: {},
  departments: { university: 'value', parent: 'value' },
  programs: { department: 'value', code: 'text', level: 'text' },
  curricula: {
    program: 'value', department: 'value', profile: 'text', years: 'text', mode: 'text',
    revisions: { each: {
      id: 'value', placements: { each: {
        id: 'value', subject: 'value', semester: 'value', department: 'value', assessments: 'unique',
      } },
    } },
  },
  groups: {
    program: 'value', predecessors: 'unique', status: 'text',
    curriculum_history: { each: {
      academic_year: 'value', name: 'value', revision: 'value', autumn: 'value', spring: 'value',
    } },
  },
  offerings: {
    subject: 'value',
    contexts: { each: { group: 'value', curriculum_revision: 'value', placement: 'value' } },
    teaching: { each: {
      id: 'value', teacher: 'value', activity: 'value', groups: 'unique',
      valid_from: 'value', valid_until: 'value',
    } },
  },
  materials: {
    type: 'value', author: 'value', subject: 'value', offering: 'value', groups: 'unique', teachers: 'unique',
    files: { each: { path: 'value', kind: 'value', title: 'value' } },
  },
};

export function checkSchema(card: Card, errors: string[]) {
  function visit(row: unknown, fields: Schema, prefix = '') {
    if (!row || typeof row !== 'object' || Array.isArray(row)) return;
    for (const [key, value] of Object.entries(row as Fields)) {
      const location = `${card.path}: ${prefix}${key}`;
      if (!Object.hasOwn(fields, key)) {
        errors.push(`${location}: неизвестное поле. Допустимы ${Object.keys(fields).join(', ')}`);
        continue;
      }
      const rule = fields[key];
      if (rule === 'text' && (typeof value !== 'string' || !value.trim())) {
        errors.push(`${location}: ожидается непустая строка`);
      } else if (rule === 'unique' && Array.isArray(value)) {
        const seen = new Set<string>();
        for (const item of value) {
          if (typeof item !== 'string') continue;
          if (seen.has(item.trim())) errors.push(`${location}: повтор значения «${item}»`);
          seen.add(item.trim());
        }
      } else if (typeof rule === 'object') {
        if ('object' in rule) visit(value, rule.object, prefix + key + '.');
        else if (Array.isArray(value)) value.forEach((v, i) => visit(v, rule.each, `${prefix}${key}[${i}].`));
      }
    }
  }
  visit(card.data, { ...common, ...schemas[card.kind] });
}
