import { matchesScope, unique, type Scope } from '../lib/catalog.ts';
import { base, get, put, saved } from './storage.ts';
import { enableFilterSearch, normalize } from './filter-search.ts';

const byId = <T extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as T;
const query = byId<HTMLInputElement>('query');
const search = byId<HTMLFormElement>('search');
const clear = byId('clear');
const form = byId<HTMLFormElement>('criteria');
const selects = Array.from(form.querySelectorAll('select'));
const chips = byId('active');
const list = byId('entries');
const showAll = byId('show-all');
const showMore = byId('show-more');
const pageRows = 10;
let visibleRows = pageRows;
const columnCount = () => Number(getComputedStyle(list).getPropertyValue('--columns')) || 1;
let columns: number;
const tabs = Array.from(document.querySelectorAll<HTMLButtonElement>('[data-tab]'));
const more = byId('more');
const popover = byId('extra-menu');
const params = new URLSearchParams(location.search);
const favorites = params.get('saved') === '1';
const guideHint = byId('guide-hint');
function syncGuideHint() {
  guideHint.hidden = favorites || !!get('guide-seen');
}
guideHint.querySelector('button')!.onclick = () => {
  put('guide-seen', '1');
  guideHint.hidden = true;
  document.querySelector<HTMLButtonElement>('.tab.active')?.focus({ preventScroll: true });
};
syncGuideHint();
window.addEventListener('pageshow', syncGuideHint);
const initial = params.get('kind') || '';
let kind = tabs.some(t => t.dataset.tab === initial) ? initial : '';
const cards = Array.from(list.querySelectorAll<HTMLElement>('.entry')).map(el => ({
  el, id: el.dataset.id!, kind: el.dataset.kind!, text: normalize(el.dataset.search || ''),
  names: (JSON.parse(el.dataset.names!) as string[]).map(normalize),
  description: el.querySelector('p')!.textContent || '',
  facts: el.querySelector('.entry-bottom span')!.textContent || '',
  filters: JSON.parse(el.dataset.filters!) as { scopes: Scope[]; type: string; tag: string[]; coverage: string; assessments: Record<string,string[]> },
}));
if (favorites) {
  byId('heading').textContent = 'Избранное';
  document.querySelector('[data-nav=catalog]')?.classList.remove('active');
  document.querySelector('[data-nav=saved]')?.classList.add('active');
}
query.value = params.get('q') || '';
for (const select of selects) {
  const value = params.get(select.name) || '';
  if ([...select.options].some(o => o.value === value)) select.value = value;
}
const syncFilters = selects.map(enableFilterSearch);
function toggleFilters(open: boolean) {
  form.hidden = !open;
  byId('filters').setAttribute('aria-expanded', String(open));
}
byId('filters').onclick = () => toggleFilters(form.hidden);
form.onsubmit = e => { e.preventDefault(); toggleFilters(false); };
form.onchange = e => { if (e.target instanceof HTMLSelectElement) update(); };
form.onreset = () => { window.setTimeout(update, 0); };

function setView(mode: string) {
  list.classList.toggle('as-list', mode === 'list');
  document.querySelectorAll<HTMLElement>('[data-view]').forEach(button => {
    button.setAttribute('aria-pressed', String(mode === button.dataset.view));
    button.onclick = () => { put('view', button.dataset.view!); setView(button.dataset.view!); render(); };
  });
  columns = columnCount();
}
setView(get('view') === 'list' ? 'list' : 'grid');
new ResizeObserver(() => {
  const next = columnCount();
  if (next !== columns) { columns = next; render(); }
}).observe(list);
showAll.onclick = () => {
  visibleRows = showMore.hidden ? pageRows : Infinity;
  render();
};
showMore.onclick = () => {
  const firstNew = visibleRows * columns;
  visibleRows += pageRows;
  render();
  list.children[firstNew]?.querySelector('a')?.focus({ preventScroll: true });
};
function openExtra(open: boolean) {
  if (!more) return;
  more.setAttribute('aria-expanded', String(open));
  popover.hidden = !open;
}
if (more) more.onclick = () => openExtra(popover.hidden);
document.addEventListener('click', e => { if (!(e.target as Element).closest('.extra')) openExtra(false); });
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') openExtra(false);
  if (e.key === '/' && !document.querySelector('dialog[open]') && !e.ctrlKey && !e.metaKey && !(e.target as Element).closest('input,select,textarea')) {
    e.preventDefault(); query.focus();
  }
});
for (const button of tabs) {
  button.onclick = () => { kind = button.dataset.tab || ''; openExtra(false); update(); };
}

let bodyHits = new Map<string, string>();
const hint = byId('scope').textContent;
let lastQuery = '';
let timer: number;
interface SearchModule {
  search: (text: string) => Promise<{ results: { data: () => Promise<{ meta: { record: string }; excerpt: string }> }[] }>;
}
let engine: Promise<SearchModule> | undefined;
async function fullText(text: string) {
  try {
    engine ??= import(/* @vite-ignore */ base + 'pagefind/pagefind.js');
    const pagefind = await engine;
    const { results } = await pagefind.search(text);
    const matches = await Promise.all(results.map(item => item.data()));
    if (text !== lastQuery) return;
    bodyHits = new Map(matches.map(hit => [hit.meta.record, hit.excerpt.replace(/<\/?mark>/g, '')]));
    render();
  } catch {
    engine = undefined;
    if (text === lastQuery) byId('scope').textContent = 'Поиск по текстам недоступен. Показаны совпадения в названиях и кратких сведениях.';
  } finally { if (text === lastQuery) list.removeAttribute('aria-busy'); }
}
function render() {
  const ids = saved();
  const scope: Record<string, string> = {};
  const filters = Object.fromEntries(selects.filter(s => s.value).map(s => [s.name, s.value]));
  for (const [field, value] of Object.entries(filters)) {
    if (!['tag','type','coverage'].includes(field)) scope[field] = value;
  }
  let count = 0;
  const limit = visibleRows * columns;
  const terms = lastQuery.split(/\s+/);
  const rank = (card: typeof cards[number]) => {
    if (!lastQuery) return 0;
    if (card.names.includes(lastQuery)) return 0;
    if (card.names.some(name => name.includes(lastQuery))) return 1;
    return terms.every(word => card.text.includes(word)) ? 2 : 3;
  };
  const sorted = [...cards].sort((a,b) => rank(a) - rank(b));
  for (const card of sorted) {
    const { tag, type, coverage, scopes } = card.filters;
    const excluded = Boolean(
      (kind && kind !== card.kind) || (favorites && !ids.has(card.id)) ||
      (filters.tag && !tag.includes(filters.tag)) || (filters.type && type !== filters.type) ||
      (filters.coverage && coverage !== filters.coverage) || !matchesScope(scopes, scope) ||
      (lastQuery && !bodyHits.has(card.id) && !terms.every(word => card.text.includes(word)))
    );
    card.el.hidden = excluded || count >= limit;
    if (!card.el.hidden) {
      const description = card.el.querySelector('p')!;
      description.textContent = rank(card) === 3 && bodyHits.get(card.id) || card.description;
      if (card.kind === 'subjects') {
        const footer = card.el.querySelector('.entry-bottom span')!;
        footer.textContent = card.facts;
        if (scope.semester || scope.period) {
          const selected = scopes.filter(s => matchesScope([s],scope));
          const planned = unique(selected.flatMap(s => s.placement ? card.filters.assessments[s.placement] ?? [] : []));
          const semester = unique(selected.map(s => s.semester || ''));
          if (semester.length === 1) {
            description.textContent = [semester[0] + '-й семестр', ...planned].join(' · ');
            const teachers = unique(selected.map(s => s.teacher || ''));
            footer.textContent = teachers.length ? teachers.map(id => document.querySelector<HTMLElement>(`[data-id="${id}"] h3`)?.textContent).join(', ') : 'По учебному плану';
          }
        }
      }
      if (list.children[count] !== card.el) list.insertBefore(card.el, list.children[count] || null);
    }
    if (!excluded) count++;
  }
  byId('total').textContent = String(count);
  showAll.hidden = count <= pageRows * columns;
  showMore.hidden = count <= limit;
  showAll.textContent = showMore.hidden ? 'Свернуть' : 'Показать все';
  const empty = byId('empty');
  empty.hidden = count > 0;
  const blank = favorites && !ids.size;
  empty.querySelector('h3')!.textContent = blank ? 'В избранном пока пусто' : 'Ничего не найдено';
  empty.querySelector('p')!.textContent = blank ? 'Нажмите на закладку в карточке, чтобы сохранить её на этом устройстве.' : 'Измените запрос или уберите часть фильтров.';
}
function update() {
  visibleRows = pageRows;
  for (const sync of syncFilters) sync();
  const next = new URLSearchParams();
  if (favorites) next.set('saved', '1');
  if (kind) next.set('kind', kind);
  chips.replaceChildren();
  for (const select of selects) {
    if (!select.value) continue;
    next.set(select.name, select.value);
    const button = document.createElement('button');
    button.type = 'button';
    const name = select.selectedOptions[0].textContent;
    button.textContent = name + ' ×';
    button.setAttribute('aria-label', 'Убрать фильтр ' + name);
    button.onclick = () => { select.value = ''; update(); };
    chips.append(button);
  }
  chips.hidden = !chips.childElementCount;
  const badge = document.querySelector<HTMLElement>('.filter-count')!;
  badge.hidden = chips.hidden;
  badge.textContent = String(chips.childElementCount);
  let extra = '';
  for (const tab of tabs) {
    const active = tab.dataset.tab === kind;
    if (active && popover?.contains(tab)) extra = tab.textContent || '';
    tab.classList.toggle('active', active);
    tab.setAttribute('aria-pressed', String(active));
  }
  if (more) {
    more.querySelector('span')!.textContent = extra || 'Ещё';
    more.classList.toggle('active', Boolean(extra));
  }
  const text = normalize(query.value);
  clear.hidden = !text;
  byId('scope').hidden = !text;
  if (text) next.set('q', query.value.trim());
  history.replaceState(null, '', location.pathname + (next.size ? '?' + next : '') + location.hash);
  if (text !== lastQuery) {
    byId('scope').textContent = hint;
    lastQuery = text;
    bodyHits.clear();
    clearTimeout(timer);
    list.removeAttribute('aria-busy');
    if (text && import.meta.env.PROD) {
      list.setAttribute('aria-busy', 'true');
      timer = window.setTimeout(() => fullText(text), 140);
    }
  }
  render();
}
function goSearch() {
  update();
  byId('catalog').scrollIntoView({ block: 'start' });
}
search.onsubmit = e => { e.preventDefault(); goSearch(); };
query.oninput = update;
clear.onclick = () => { query.value = ''; update(); query.focus(); };
document.querySelectorAll<HTMLButtonElement>('[data-example]').forEach(el => {
  el.onclick = () => { query.value = el.dataset.example || ''; goSearch(); };
});
document.addEventListener('favorites', render);
window.addEventListener('pageshow', render);
update();
