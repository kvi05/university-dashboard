import { parseArgs } from 'node:util';
import { message } from './cards.ts';
import { validateContent } from './materials.ts';

const help = `npm run validate -- [каталог] [--json]
  Проверяет карточки, связи, локальные ссылки и вложения. По умолчанию каталог — content.
  Например, npm run validate -- tests/fixtures/materials/content
  JSON без служебного вывода npm: npm run --silent validate -- --json
  Код 0 — проверка прошла, включая предупреждения. Код 1 — ошибки.`;

const args = process.argv.slice(2);
try {
  const { values, positionals } = parseArgs({
    args, allowPositionals: true,
    options: { help: { type: 'boolean', short: 'h' }, json: { type: 'boolean' } },
  });
  if (values.help) {
    console.log(help);
  } else {
    if (positionals.length > 1) throw new Error('Укажите один корневой каталог данных. Справка: npm run validate -- --help');
    const { counts, errors, warnings } = await validateContent(positionals[0] ?? 'content');
    const ok = errors.length === 0;
    if (values.json) {
      console.log(JSON.stringify({ ok, counts, errors, warnings }));
    } else {
      for (const warning of warnings) console.warn(`Предупреждение: ${warning}`);
      for (const error of errors) console.error(`Ошибка: ${error}`);
      console.log(`Карточек: ${counts.cards}, материалов: ${counts.materials}, вложений: ${counts.files}. Ошибок: ${errors.length}, предупреждений: ${warnings.length}.`);
    }
    if (!ok) process.exitCode = 1;
  }
} catch (error) {
  if (args.includes('--json')) console.log(JSON.stringify({ ok: false, counts: null, errors: [message(error)], warnings: [] }));
  else console.error(message(error));
  process.exitCode = 1;
}
