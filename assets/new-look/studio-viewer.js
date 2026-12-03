/* Enlarge images in place. The original links also work without JavaScript. */
(() => {
  const main = document.querySelector('main');
  if (!main || typeof HTMLDialogElement === 'undefined' || !HTMLDialogElement.prototype.showModal) return;

  const links = [...main.querySelectorAll('a[href]')].filter(link =>
    link.origin === location.origin && /\.(webp|jpe?g|png)$/i.test(link.pathname) && link.querySelector('img')
  );
  if (!links.length) return;
  for (const link of links) link.setAttribute('aria-haspopup', 'dialog');

  const dialog = document.createElement('dialog');
  dialog.id = 'studio-viewer';
  dialog.setAttribute('aria-label', 'Image viewer');
  dialog.innerHTML = `
    <div class="viewer-toolbar">
      <p class="viewer-caption" aria-live="polite" aria-atomic="true"></p>
      <button type="button" data-close autofocus>Close</button>
    </div>
    <div class="viewer-stage"><img alt=""></div>
    <div class="viewer-controls">
      <button type="button" data-previous>Previous</button>
      <a class="viewer-original">Open original</a>
      <button type="button" data-next>Next</button>
    </div>`;
  document.body.append(dialog);

  const picture = dialog.querySelector('img');
  const original = dialog.querySelector('.viewer-original');
  const caption = dialog.querySelector('.viewer-caption');
  const previous = dialog.querySelector('[data-previous]');
  const next = dialog.querySelector('[data-next]');
  let gallery = [];
  let position = 0;
  let trigger;

  function display(index) {
    position = index;
    const link = gallery[position];
    const thumbnail = link.querySelector('img');
    const figure = thumbnail.closest('figure');
    const label = (figure?.querySelector('figcaption strong') || figure?.querySelector('figcaption'))?.textContent.trim() ||
      link.closest('article')?.querySelector('h3')?.textContent.trim() || 'Project image';
    picture.alt = thumbnail.alt.replace(/^Enlarge\s+/i, '');
    picture.src = original.href = link.href;
    caption.textContent = gallery.length > 1 ? label + ' · ' + (position + 1) + ' of ' + gallery.length : label;
    previous.hidden = next.hidden = gallery.length < 2;
    previous.disabled = position === 0;
    next.disabled = position === gallery.length - 1;
  }

  for (const link of links) {
    link.addEventListener('click', event => {
      if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      trigger = link;
      const group = main.classList.contains('app') ? main : (link.closest('section') || link);
      gallery = links.filter(item => group.contains(item) && item.getClientRects().length);
      display(gallery.indexOf(link));
      dialog.showModal();
    });
  }
  dialog.querySelector('[data-close]').addEventListener('click', () => dialog.close());
  previous.addEventListener('click', () => display(position - 1));
  next.addEventListener('click', () => display(position + 1));
  dialog.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft' && !previous.disabled) {
      event.preventDefault();
      display(position - 1);
    } else if (event.key === 'ArrowRight' && !next.disabled) {
      event.preventDefault();
      display(position + 1);
    }
  });
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const r = dialog.getBoundingClientRect();
    if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) dialog.close();
  });
  dialog.addEventListener('close', () => trigger?.focus({preventScroll: true}));
})();
