(() => {
  'use strict';
  const tool = document.getElementById('free-tool');
  if (!tool) return;
  const result = tool.querySelector('output');
  const fields = [...tool.querySelectorAll('input, select')];
  let used = false;
  function show(title, detail, negative = false, interactive = true) {
    const heading = document.createElement('strong');
    heading.textContent = title;
    result.toggleAttribute('data-loss', negative);
    result.replaceChildren(heading, detail);
    if (interactive && !used) {
      used = true;
      tool.dispatchEvent(new Event('gh-tool-result', { bubbles: true }));
    }
  }
  if (tool.dataset.app === 'deal-vector') {
    const money = cents => (cents / 100).toLocaleString('en-US', {style:'currency',currency:'USD'});
    function estimate(interactive) {
      if (fields.some(el => !el.validity.valid || !Number.isFinite(el.valueAsNumber))) {
        result.textContent = 'Enter each amount from 0 to 1,000,000. Use at most two decimal places and a fee below 100%.';
        return;
      }
      const [cost, price, shipping, other, rate, fixed] = fields.map(el => Math.round(el.valueAsNumber * 100));
      const expenses = cost + shipping + other + fixed;
      const fee = Math.round(price * rate / 10000);
      const net = price - expenses - fee;
      const minimum = Math.ceil(expenses * 10000 / (10000 - rate));
      show(net === 0 ? 'Break-even' : (net < 0 ? 'Estimated loss ' : 'Estimated profit ') + money(Math.abs(net)),
        'Selling fees ' + money(fee + fixed) + ' · Total costs ' + money(expenses + fee) +
        ' · Break-even price ' + money(minimum), net < 0, interactive);
    }
    tool.addEventListener('input', () => estimate(true));
    tool.querySelector('button').addEventListener('click', () => {
      fields.forEach(el => { el.value = el.defaultValue; });
      estimate(false);
    });
    estimate(false);
  } else {
    const options = {
      home: ['Put one item back where it belongs.', 'Clear just one surface. Stop when you can use it.', 'Choose a small area, put things away and wipe it down.'],
      work: ['Open the file you need and write down one question.', 'Write three bullet points for the task that is due first.', 'Draft the first section, then mark the one thing you need to check.'],
      messages: ['Choose the one message that needs a reply today.', 'Draft a two-sentence reply to the most time-sensitive message.', 'Answer the most urgent message, then flag two that can wait.'],
      errands: ['Find one item you need to take with you.', 'List what you need for your first stop and put it by the door.', 'Check opening hours, choose your first stop and pack what you need.']
    };
    const [area, minutes, energy] = fields;
    const smaller = tool.querySelector('[data-smaller]');
    let size;
    function suggest() {
      show(['One minute', 'Five minutes', 'Fifteen minutes'][size], options[area.value][size]);
      smaller.disabled = size === 0;
      smaller.hidden = !size;
    }
    function choose() {
      size = Math.min(Number(minutes.value), Number(energy.value));
      suggest();
    }
    tool.querySelector('[data-choose]').addEventListener('click', choose);
    tool.addEventListener('change', choose);
    smaller.addEventListener('click', () => { if (size > 0) { size--; suggest(); } });
  }
})();
