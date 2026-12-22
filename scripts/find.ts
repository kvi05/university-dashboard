import { parseArgs } from 'node:util';
import { findCards, message, readCards } from './cards.ts';

const args = process.argv.slice(2);
try {
  const { values, positionals } = parseArgs({
    args, allowPositionals: true,
    options: { help: { type: 'boolean', short: 'h' }, json: { type: 'boolean' } },
  });
  if (values.help) {
    console.log(`npm run find -- [запрос] [--json]
  Поиск в content по части ID, названия, синонима или кода без учёта регистра.
  Без запроса показывает все карточки. Пример: npm run find -- ИВТ`);
  } else {
    const { cards, errors } = await readCards('content');
    const matches = findCards(cards, positionals.join(' ')).map(({ id, title, path }) =>
      ({ id, title, path: `content/${path}` }));
    if (values.json) console.log(JSON.stringify({ matches, errors }));
    else {
      for (const error of errors) console.error(error);
      for (const item of matches) console.log(`${item.id} · ${item.title}\n  ${item.path}`);
      console.log(`Найдено: ${matches.length}`);
    }
    if (errors.length) process.exitCode = 1;
  }
} catch (error) {
  if (args.includes('--json')) console.log(JSON.stringify({ matches: [], errors: [message(error)] }));
  else console.error(message(error));
  process.exitCode = 1;
}
