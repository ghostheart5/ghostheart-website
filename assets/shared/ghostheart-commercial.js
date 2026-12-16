// Commercial navigation events: fixed categories only; never send form contents, email or arbitrary URL parameters.
(() => {
  'use strict';
  const apps = new Map([
    ['com.ghostheart5.chronospark', 'axiomara'],
    ['com.ghostheart.flipmath', 'deal-vector']
  ]);
  function appAt(path, suffix) {
    for (const slug of apps.values()) {
      if (path === '/apps/' + slug + suffix) return slug;
    }
    return '';
  }
  const demo = appAt(location.pathname, '/demo/');
  function track(action, app) {
    try {
      if (typeof window.gtag !== 'function') return;
      const fields = { action_type: action };
      if (app) fields.app_slug = app;
      if (demo) fields.from_demo = 'yes';
      window.gtag('event', 'commercial_navigation', fields);
    } catch (_) { /* tracking must never interfere with navigation */ }
  }

  // Use existing walkthrough state, including keyboard navigation. A jump to
  // the last step is a final view, not proof that every step was completed.
  if (demo && 'MutationObserver' in window) {
    const isDeal = demo === 'deal-vector';
    const progress = document.getElementById(isDeal ? 'prev' : 'summary');
    const last = document.getElementById(isDeal ? 'purchase' : 'check');
    if (progress && last) {
      let engaged = false;
      const observer = new MutationObserver(() => {
        if (isDeal ? progress.disabled : progress.hidden) return;
        if (!engaged) {
          engaged = true;
          track('demo_engaged', demo);
        }
        if (!last.hidden) {
          observer.disconnect();
          track('demo_final_view', demo);
        }
      });
      observer.observe(progress, { attributes: true, attributeFilter: [isDeal ? 'disabled' : 'hidden'] });
      observer.observe(last, { attributes: true, attributeFilter: ['hidden'] });
    }
  }
  document.addEventListener('click', event => {
    const a = event.target.closest && event.target.closest('a[href]');
    if (!a) return;
    const href = a.getAttribute('href') || '';
    let action = '', app = '';
    try {
      const url = new URL(href, location.href);
      if (url.hostname === 'ghostheart-studios-shop.fourthwall.com') action = url.pathname.startsWith('/products/') ? 'product_visit' : 'store_visit';
      else if (url.hostname === 'play.google.com' && url.pathname === '/store/apps/details') {
        app = apps.get(url.searchParams.get('id'));
        if (app) action = 'app_store_visit';
      }
      else if (url.origin === location.origin) {
        if (url.hash === '#merch') action = 'merch_browse';
        else if (url.hash === '#help-form') action = 'quote_form_open';
        else if (url.pathname === '/here-to-help/') action = 'website_services_visit';
        else if (url.pathname === '/GhostHeart_Projects.html') action = 'apps_browse';
        else if (url.pathname === '/shop/') action = 'shop_visit';
        else {
          app = appAt(url.pathname, '/demo/');
          if (app) action = 'demo_visit';
          else {
            app = appAt(url.pathname, '/');
            if (app) action = 'app_showcase_visit';
          }
        }
      }
    } catch (_) { return; }
    if (href === 'mailto:signal@myghostheart.com') action = 'contact_email_click';
    if (!action) return;
    if (action === 'website_services_visit') {
      // Preserve the original campaign attribution when entering the service page from another page.
      try {
        const key = 'ghostheart.order.source.v1';
        if (!sessionStorage.getItem(key)) {
          const q = new URLSearchParams(location.search);
          const clean = (x,n) => String(x || '').replace(/[^A-Za-z0-9 ._:\/+-]/g,'').trim().slice(0,n);
          let referrer = '';
          if (document.referrer) { const r = new URL(document.referrer); if(r.hostname !== location.hostname) referrer = r.hostname; }
          sessionStorage.setItem(key, JSON.stringify({source:clean(q.get('utm_source'),80),medium:clean(q.get('utm_medium'),80),campaign:clean(q.get('utm_campaign'),120),content:clean(q.get('utm_content'),120),referrer:clean(referrer,120),landing:clean(location.pathname,200)}));
        }
      } catch (_) { /* no storage permission */ }
    }
    track(action, app);
  }, true);
  // Pause decorative CSS animation while a visitor has moved it offscreen. Keep reduced-motion rules intact.
  if ('IntersectionObserver' in window) {
    const observed = document.querySelectorAll('#v-home .nh-wake, #v-home .ticker, #v-home .heartfx');
    const observer = new IntersectionObserver(entries => entries.forEach(e => {
      e.target.classList.toggle('gh-offscreen-motion', !e.isIntersecting);
    }));
    const css = document.createElement('style');
    css.textContent = '.gh-offscreen-motion, .gh-offscreen-motion * {animation-play-state:paused !important}';
    document.head.appendChild(css);
    observed.forEach(el=>observer.observe(el));
  }
})();
