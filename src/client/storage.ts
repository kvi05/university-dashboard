export const base = document.documentElement.dataset.base!;
const prefix = 'ulstu:' + base;
export function get(key: string) {
  try { return localStorage.getItem(prefix + key) || ''; } catch { return ''; }
}
export function put(key: string, value: string) {
  try {
    if (value) localStorage.setItem(prefix + key, value);
    else localStorage.removeItem(prefix + key);
    return true;
  } catch { return false; }
}
export function saved() {
  return new Set(get('saved').split(',').filter(Boolean));
}
