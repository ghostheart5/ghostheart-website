/* New single: site-wide headline strip. It first headlined When It Isn't Your Kitchen (Dom, Nov 19, 2026); since Dec 2 it
   shows whichever single is newest (Dom, Dec 2, 2026: "new single is wrong").
   Settings come from the script tag's data- attributes, set in .github/scripts/apply_kitchen_headline.py:
   data-steps is "start|title|YouTube video id" entries separated by ";", oldest first. The newest entry whose start has passed shows.
   Times are compared in Central time. No outside requests. */
(function () {
  var tag = document.getElementById('kitchen-strip-js');
  if (!tag || document.getElementById('kitchen-strip')) return;
  var d = tag.dataset;
  function centralNow() {
    try {
      var p = {};
      new Intl.DateTimeFormat('en-US', { timeZone: 'America/Chicago', year: 'numeric', month: '2-digit', day: '2-digit',
        hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).formatToParts(new Date()).forEach(function (x) { p[x.type] = x.value; });
      return p.year + '-' + p.month + '-' + p.day + ' ' + p.hour + ':' + p.minute;
    } catch (e) { return ''; }
  }
  var now = centralNow();
  if (!now || now >= d.until) return;
  var on = null;
  (d.steps || '').split(';').forEach(function (s) {
    var f = s.split('|');
    if (f.length === 3 && now >= f[0]) on = { title: f[1], href: /^[\w-]{11}$/.test(f[2]) ? 'https://www.youtube.com/watch?v=' + f[2] : 'https://www.youtube.com/@GhostHeart-M95RTK' };
  });
  if (!on) return;
  var css = document.createElement('style');
  css.textContent = '#kitchen-strip{background:#0b0b0d;border-bottom:1px solid #F4483C;color:#f0f0f2;font:600 14px/1.35 Inter,system-ui,sans-serif;' +
    'text-align:center;padding:9px 16px;position:relative;z-index:60}#kitchen-strip a{color:inherit;text-decoration:none;display:inline-flex;' +
    'flex-wrap:wrap;gap:4px 10px;justify-content:center;align-items:center}#kitchen-strip .k-new{color:#F4483C;letter-spacing:.14em;font-size:12px}' +
    '#kitchen-strip .k-go{text-decoration:underline;text-underline-offset:3px}#kitchen-strip a:focus-visible{outline:2px solid #F4483C;outline-offset:3px}';
  document.head.appendChild(css);
  var bar = document.createElement('div');
  bar.id = 'kitchen-strip';
  bar.setAttribute('role', 'region');
  bar.setAttribute('aria-label', 'New single');
  var a = document.createElement('a');
  a.href = on.href;
  if (/^https?:/.test(on.href)) { a.target = '_blank'; a.rel = 'noopener'; }
  function span(cls, text) { var s = document.createElement('span'); s.className = cls; s.textContent = text; a.appendChild(s); }
  span('k-new', 'NEW SINGLE');
  span('k-title', on.title);
  span('k-when', 'Out now');
  span('k-go', 'Watch the music video ↗');
  bar.appendChild(a);
  document.body.insertBefore(bar, document.body.firstChild);
})();
