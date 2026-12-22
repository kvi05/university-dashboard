export const normalize = (s: string) => s.toLowerCase().replaceAll('ё', 'е').trim();

// В select хранится применённый фильтр. Набор текста меняет только список вариантов.
export function enableFilterSearch(select: HTMLSelectElement) {
  const field = select.parentElement!;
  const input = field.querySelector('input')!;
  const popup = field.querySelector<HTMLElement>('.filter-options')!;
  const list = popup.querySelector<HTMLElement>('[role=listbox]')!;
  const empty = popup.querySelector('p')!;
  const choices = Array.from(select.options, option => ({
    option, text: normalize(option.label + ' ' + (option.dataset.aliases || '')),
  }));
  let matches = choices;
  let active = -1;

  function close() {
    popup.hidden = true;
    input.setAttribute('aria-expanded', 'false');
    input.removeAttribute('aria-activedescendant');
    input.value = select.selectedOptions[0].label;
  }
  function choose(index: number) {
    if (!matches[index]) return;
    select.value = matches[index].option.value;
    close();
    select.dispatchEvent(new Event('change', { bubbles: true }));
  }
  function highlight(index: number) {
    list.children[active]?.classList.remove('highlight');
    active = index;
    const row = list.children[index] as HTMLElement | undefined;
    if (!row) {
      input.removeAttribute('aria-activedescendant');
      return;
    }
    row.classList.add('highlight');
    input.setAttribute('aria-activedescendant', row.id);
    if (row.offsetTop < list.scrollTop) list.scrollTop = row.offsetTop;
    else if (row.offsetTop + row.offsetHeight > list.scrollTop + list.clientHeight) {
      list.scrollTop = row.offsetTop + row.offsetHeight - list.clientHeight;
    }
  }
  function search() {
    if (popup.hidden) positionPopup();
    const text = normalize(input.value);
    const words = text.split(/\s+/);
    matches = text ? choices.filter(c => words.every(word => c.text.includes(word))) : choices;
    list.replaceChildren(...matches.map(({ option }, index) => {
      const row = document.createElement('div');
      row.id = list.id + '-' + option.index;
      row.setAttribute('role', 'option');
      row.setAttribute('aria-selected', String(option.selected));
      row.textContent = option.label;
      row.onclick = () => choose(index);
      return row;
    }));
    empty.hidden = matches.length > 0;
    list.scrollTop = 0;
    highlight(text ? 0 : select.selectedIndex);
  }
  function open() {
    if (!popup.hidden) return;
    input.value = '';
    search();
  }
  function positionPopup() {
    const rect = input.getBoundingClientRect();
    const below = innerHeight - rect.bottom;
    popup.classList.toggle('above', below < 280 && rect.top > below);
    popup.hidden = false;
    input.setAttribute('aria-expanded', 'true');
  }
  input.onfocus = input.onclick = open;
  input.onblur = close;
  popup.onmousedown = e => e.preventDefault();
  input.onbeforeinput = () => { if (popup.hidden) input.value = ''; };
  input.oninput = search;
  input.onkeydown = e => {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      if (popup.hidden) return open();
      const next = active + (e.key === 'ArrowDown' ? 1 : -1);
      highlight(Math.max(0, Math.min(matches.length - 1, next)));
    } else if (!popup.hidden && e.key === 'Enter' && !e.isComposing) {
      e.preventDefault();
      choose(active);
    } else if (e.key === 'Escape') {
      close();
    }
  };
  return close;
}
