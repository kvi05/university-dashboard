import { base, get, put, saved } from './storage.ts';
import { periodName, yearName, type PlanYear } from '../lib/catalog.ts';

const menu = document.getElementById('menu')!;
const nav = document.getElementById('nav')!;
menu.onclick = () => menu.setAttribute('aria-expanded', String(nav.classList.toggle('open')));
function closeMenu() { nav.classList.remove('open'); menu.setAttribute('aria-expanded', 'false'); }
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeMenu(); });
document.addEventListener('click', e => { if (!(e.target as Element).closest('.top-inner')) closeMenu(); });

const toast = document.getElementById('toast')!;
let timer: number;
function notify(msg: string) {
  toast.textContent = msg;
  toast.hidden = false;
  window.clearTimeout(timer);
  timer = window.setTimeout(() => { toast.hidden = true; }, 2500);
}
function refreshSaved() {
  const ids = saved();
  const badge = document.getElementById('saved-count')!;
  badge.hidden = !ids.size;
  badge.textContent = String(ids.size);
  document.querySelectorAll<HTMLButtonElement>('[data-save]').forEach(button => {
    const active = ids.has(button.dataset.save!);
    button.setAttribute('aria-pressed', String(active));
    button.title = active ? 'Убрать из избранного' : 'Добавить в избранное';
    button.setAttribute('aria-label', button.title);
  });
}
document.querySelectorAll<HTMLButtonElement>('[data-save]').forEach(button => {
  button.onclick = () => {
    const ids = saved(), id = button.dataset.save!;
    const adding = !ids.has(id);
    if (adding) ids.add(id); else ids.delete(id);
    if (!put('saved', [...ids].join(','))) return notify('Нет доступа к хранилищу браузера');
    refreshSaved();
    document.dispatchEvent(new Event('favorites'));
    notify(adding ? 'Добавлено в избранное' : 'Удалено из избранного');
  };
});
refreshSaved();
document.querySelectorAll<HTMLElement>('[data-copy]').forEach(button => {
  button.onclick = async () => {
    try {
      await navigator.clipboard.writeText(location.href);
      notify('Ссылка скопирована');
    } catch { window.prompt('Скопируйте ссылку', location.href); }
  };
});

const groupModal = document.querySelector<HTMLDialogElement>('#group-dialog')!;
const form = document.querySelector<HTMLFormElement>('#group-form')!;
const group = document.querySelector<HTMLSelectElement>('#choose-group')!;
const period = document.querySelector<HTMLSelectElement>('#choose-period')!;
const remember = document.querySelector<HTMLInputElement>('#remember')!;
function periodsForGroup() {
  const keys: string[] = JSON.parse(group.selectedOptions[0]?.dataset.periods || '[]');
  const history: PlanYear[] = JSON.parse(group.selectedOptions[0]?.dataset.history || '[]');
  for (const option of period.options) {
    option.hidden = option.disabled = Boolean(option.value && !keys.includes(option.value));
    if (!option.value) continue;
    const term = option.value.endsWith('-spring') ? 'spring' : 'autumn';
    const semester = history.find(y => option.value.startsWith(y.academic_year) && y[term])?.[term];
    option.textContent = [periodName(option.value), semester && semester+'-й семестр', yearName(history,option.value)].filter(Boolean).join(' · ');
  }
  if (!keys.includes(period.value)) period.value = '';
  period.disabled = !keys.length;
}
function restore() {
  const current = new URLSearchParams(location.search);
  const [id, when] = get('group').split('|');
  const label = document.getElementById('group-label')!;
  const selected = Array.from(group.options).find(o => o.value && o.value === id);
  const history: PlanYear[] = JSON.parse(selected?.dataset.history || '[]');
  label.textContent = yearName(history, when || '') || selected?.textContent?.split(' / ')[0] || 'Моя группа';
  group.value = current.get('group') || id || '';
  if (group.selectedIndex < 0) group.value = '';
  period.value = current.get('period') || when || '';
  periodsForGroup();
  remember.checked = Boolean(id) || !current.has('group');
}
restore();
group.onchange = periodsForGroup;
document.querySelectorAll<HTMLElement>('[data-group-open]').forEach(button => {
  button.onclick = () => {
    closeMenu();
    restore();
    groupModal.showModal();
  };
});
groupModal.querySelector<HTMLElement>('[data-close]')!.onclick = () => groupModal.close();
groupModal.onclick = e => { if (e.target === groupModal) groupModal.close(); };
document.getElementById('group-forget')!.onclick = () => {
  put('group', '');
  groupModal.close();
  if (new URLSearchParams(location.search).has('group')) location.assign(base);
  else { restore(); notify('Выбор группы сброшен'); }
};
form.onsubmit = e => {
  e.preventDefault();
  put('group', remember.checked ? group.value + '|' + period.value : '');
  const params = new URLSearchParams({ kind: 'subjects', group: group.value });
  if (period.value) params.set('period', period.value);
  location.assign(base + '?' + params + '#catalog');
};
window.addEventListener('pageshow', () => { refreshSaved(); restore(); });
window.addEventListener('storage', () => { refreshSaved(); restore(); document.dispatchEvent(new Event('favorites')); });

function openFolder() {
  if (location.hash.startsWith('#folder-')) {
    const target = document.getElementById(location.hash.slice(1));
    if (target instanceof HTMLDetailsElement) {
      for (let node: HTMLDetailsElement | null = target; node; node = node.parentElement?.closest('details') ?? null) {
        node.open = true;
      }
      target.scrollIntoView();
    }
  }
}
window.addEventListener('hashchange', openFolder);
openFolder();
