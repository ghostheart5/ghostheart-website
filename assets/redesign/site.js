(() => {
  document.addEventListener('DOMContentLoaded', () => {
    const filters = document.querySelector('.gh-merch-filters');
    if (filters) {
      const collections = [...document.querySelectorAll('.gh-merch-collection')];
      const status = document.querySelector('.gh-merch-count');
      const buttons = [...filters.querySelectorAll('button')];
      function showProducts(type) {
        let productCount = 0;
        for (const collection of collections) {
          let visible = 0;
          for (const product of collection.querySelectorAll('.gh-product-list li')) {
            product.hidden = type !== 'all' && type !== product.dataset.productType;
            if (!product.hidden) visible++;
          }
          collection.hidden = visible === 0;
          productCount += visible;
        }
        status.textContent = productCount + (productCount === 1 ? ' product' : ' products');
        for (const button of buttons) {
          button.setAttribute('aria-pressed', String(button.dataset.merchFilter === type));
        }
      }
      for (const button of buttons) {
        button.addEventListener('click', () => showProducts(button.dataset.merchFilter));
      }
      filters.hidden = false;
      showProducts('all');
    }
    // Legacy pages use different menu scripts. One consistent control handles the shared header.
    const button = document.querySelector('.gh-top .menu-btn');
    const nav = document.querySelector('.gh-top nav');
    if (button && nav) {
      button.addEventListener('click', event => {
        event.preventDefault(); event.stopImmediatePropagation();
        const open = button.getAttribute('aria-expanded') !== 'true';
        button.setAttribute('aria-expanded', String(open));
        nav.classList.toggle('open', open);
        nav.classList.toggle('is-open', open);
      }, true);
      nav.addEventListener('click', event => {
        if (!event.target.closest('a')) return;
        nav.classList.remove('open','is-open');
        button.setAttribute('aria-expanded','false');
      });
    }
  });
})();
