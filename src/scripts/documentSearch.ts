import { searchDocuments, type SearchDocument } from '../lib/documentSearch';

function highlight(element: Element, text: string, pattern: RegExp | null) {
  if (!pattern) {
    element.textContent = text;
    return;
  }
  let start = 0;
  for (const match of text.matchAll(pattern)) {
    const mark = document.createElement('mark');
    mark.textContent = match[0];
    element.append(text.slice(start, match.index), mark);
    start = match.index + match[0].length;
  }
  element.append(text.slice(start));
}

export function initDocumentSearch(dialog: HTMLDialogElement) {
  const trigger = document.querySelector<HTMLButtonElement>('.search-trigger')!;
  const input = dialog.querySelector('input')!;
  const list = dialog.querySelector<HTMLElement>('#search-results')!;
  const status = dialog.querySelector<HTMLElement>('[role="status"]')!;
  const template = dialog.querySelector('template')!;
  const clear = dialog.querySelector<HTMLButtonElement>('.search-clear')!;
  const retry = dialog.querySelector<HTMLButtonElement>('.search-retry')!;
  let documents: SearchDocument[] | undefined;
  let loading = false;
  let active: HTMLAnchorElement | undefined;

  if (/Macintosh|iPhone|iPad/.test(navigator.userAgent)) {
    trigger.querySelector('kbd')!.textContent = '⌘';
  }

  function select(link: HTMLAnchorElement) {
    active?.setAttribute('aria-selected', 'false');
    active = link;
    link.setAttribute('aria-selected', 'true');
    input.setAttribute('aria-activedescendant', link.id);
  }

  function update() {
    clear.hidden = !input.value;
    if (!documents) return;

    const { results, pattern } = searchDocuments(documents, input.value);
    status.textContent = !results.length
      ? (pattern ? '没有找到匹配的文章，试试其他关键词。' : '暂无文章')
      : pattern ? `找到 ${results.length} 篇文章` : '最近文章';
    active = undefined;
    input.removeAttribute('aria-activedescendant');
    input.setAttribute('aria-expanded', String(Boolean(results.length)));
    list.replaceChildren();
    results.forEach(({ title, url, detail }, index) => {
      const link = template.content.firstElementChild!.cloneNode(true) as HTMLAnchorElement;
      link.href = url;
      link.id = `search-result-${index}`;
      highlight(link.querySelector('strong')!, title, pattern);
      highlight(link.querySelector('small')!, detail, pattern);
      link.addEventListener('pointermove', event => {
        if (event.pointerType === 'mouse' && link !== active) select(link);
      });
      link.addEventListener('click', () => dialog.close());
      list.append(link);
      if (!index) select(link);
    });
    list.scrollTop = 0;
  }

  async function load() {
    if (loading) return;
    loading = true;
    retry.hidden = true;
    status.textContent = '正在加载文章…';
    try {
      const response = await fetch(dialog.dataset.index!);
      if (!response.ok) throw new Error('Search index unavailable');
      documents = await response.json();
    } catch {
      status.textContent = '文章加载失败，请稍后重试。';
      retry.hidden = false;
    } finally {
      loading = false;
    }
    update();
  }

  function open() {
    const menu = document.querySelector<HTMLInputElement>('#nav-toggle');
    if (menu) menu.checked = false;
    dialog.showModal();
    input.focus();
    input.select();
    if (documents) update();
    else void load();
  }

  trigger.addEventListener('click', open);
  retry.addEventListener('click', () => {
    input.focus();
    void load();
  });
  dialog.querySelector('.search-close')!.addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    if (event.target === dialog) dialog.close();
  });
  clear.addEventListener('click', () => {
    input.value = '';
    input.focus();
    update();
  });
  input.addEventListener('input', update);
  input.addEventListener('keydown', event => {
    if (event.isComposing || !active) return;
    if (event.key === 'Enter') {
      event.preventDefault();
      active.click();
    } else if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
      event.preventDefault();
      const next = event.key === 'ArrowDown'
        ? active.nextElementSibling ?? list.firstElementChild
        : active.previousElementSibling ?? list.lastElementChild;
      select(next as HTMLAnchorElement);
      next?.scrollIntoView({ block: 'nearest' });
    }
  });
  document.addEventListener('keydown', event => {
    if (event.defaultPrevented || event.isComposing || event.altKey || event.shiftKey ||
      !(event.ctrlKey || event.metaKey) || event.key.toLowerCase() !== 'k') return;
    if (dialog.open) {
      event.preventDefault();
      input.focus();
      input.select();
      return;
    }
    if (document.querySelector('dialog[open]') ||
      (event.target instanceof HTMLElement &&
        (event.target.isContentEditable || event.target.matches('input, textarea, select')))) return;
    event.preventDefault();
    open();
  });
}
