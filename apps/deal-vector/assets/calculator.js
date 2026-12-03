// The Android app rounds each percentage fee to the nearest cent, with half cents rounded up.
(() => {
  'use strict';
  const tool = document.getElementById('dv-tool');
  if (!tool) return;

  const inputs = Array.from(tool.querySelectorAll('input'));
  const profit = document.getElementById('dv-profit');
  const fees = document.getElementById('dv-fees');
  const breakEven = document.getElementById('dv-break-even');
  const message = document.getElementById('dv-message');
  const announcement = document.getElementById('dv-announcement');
  const reset = document.getElementById('dv-reset');
  const names = ['Expected sale price', 'Purchase price', 'Shipping and other costs', 'Selling fee', 'Fixed fee'];
  let announcementTimer;

  function cents(value) {
    // Accept plain decimals or conventional US thousands groups. Rates use hundredths of a percent.
    if (!/^(?:(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d{0,2})?|\.\d{1,2})$/.test(value)) return null;
    const [dollars, fraction = ''] = value.replaceAll(',', '').split('.');
    return BigInt(dollars || '0') * 100n + BigInt(fraction.padEnd(2, '0'));
  }

  function money(value) {
    const absolute = value < 0n ? -value : value;
    return (value < 0n ? '−$' : '$') + (absolute / 100n).toLocaleString('en-US') +
      '.' + String(absolute % 100n).padStart(2, '0');
  }

  function update() {
    const figures = [];
    let error = '';
    let incomplete = false;
    for (const [index, input] of inputs.entries()) {
      const raw = input.value.trim();
      const value = raw ? cents(raw) : 0n;
      const rate = input.id === 'dv-rate';
      const invalid = value === null || value > (rate ? 10000n : 100000000000n);
      incomplete ||= !raw && input.required;
      if (invalid) {
        input.setAttribute('aria-invalid', 'true');
        input.setAttribute('aria-errormessage', 'dv-message');
        if (!error) error = names[index] + (rate
          ? ' must be from 0 to 100, with up to two decimal places.'
          : ' must be from $0 to $1 billion, with up to two decimal places.');
      } else {
        input.removeAttribute('aria-invalid');
        input.removeAttribute('aria-errormessage');
      }
      figures.push(value);
    }

    reset.disabled = inputs.every(input => input.value === '');
    profit.removeAttribute('data-loss');
    if (error || incomplete) {
      profit.textContent = fees.textContent = breakEven.textContent = '—';
      message.textContent = error || 'Enter your expected sale and purchase prices to see the estimate.';
    } else {
      const [sale, purchase, costs, rate, fixed] = figures;
      const invested = purchase + costs + fixed;
      const sellingFees = (sale * rate + 5000n) / 10000n + fixed;
      const result = sale - purchase - costs - sellingFees;
      profit.textContent = money(result);
      fees.textContent = money(sellingFees);
      if (result < 0n) profit.setAttribute('data-loss', '');
      // The smallest sale cent whose rounded fee still covers invested costs.
      if (rate === 10000n) {
        breakEven.textContent = 'Unavailable at 100%';
      } else {
        const floor = invested === 0n ? 0n : (invested * 10000n - 5000n) / (10000n - rate) + 1n;
        breakEven.textContent = money(floor);
      }
      message.textContent = rate === 10000n ? 'At a 100% selling fee you keep none of the sale price.' :
        (result < 0n ? 'Your entered costs exceed the expected sale proceeds.' :
          (result === 0n ? 'Your expected sale covers your entered costs exactly.' : 'What you keep after the costs and fees you entered.'));
    }
    clearTimeout(announcementTimer);
    announcementTimer = setTimeout(() => {
      announcement.textContent = error || incomplete ? message.textContent :
        'Estimated profit ' + profit.textContent + '. Selling fees ' + fees.textContent +
        '. Break-even sale price ' + breakEven.textContent + '.';
    }, 400);
  }

  tool.addEventListener('input', update);
  reset.addEventListener('click', () => {
    for (const input of inputs) input.value = '';
    update();
    inputs[0].focus();
  });
  tool.hidden = false;
  update();
})();
