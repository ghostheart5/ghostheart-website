// Work With GhostHeart and Portfolio (Dom's blueprint, Dec 3 2026).
// Portfolio: filters and project stories in a dialog. Work With GhostHeart: the project brief.
// The brief is made in the visitor's browser. Nothing is sent until they press Send on the request form.
(function () {
  'use strict';
  var root = document.getElementById('gm');
  if (!root) return;
  var one = function (selector) { return root.querySelector(selector); };
  var all = function (selector) { return Array.prototype.slice.call(root.querySelectorAll(selector)); };
  var plainClick = function (event) { return !(event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button); };
  var canDialog = typeof HTMLDialogElement === 'function' && typeof HTMLDialogElement.prototype.showModal === 'function';
  var returnFocus = null;

  function openDialog(dialog) {
    if (!canDialog || !dialog) return false;
    if (!dialog.open) {
      returnFocus = document.activeElement;
      dialog.showModal();
    }
    dialog.scrollTop = 0;
    document.body.classList.add('gm-dialog-open');
    return true;
  }
  all('dialog').forEach(function (dialog) {
    dialog.addEventListener('close', function () {
      document.body.classList.remove('gm-dialog-open');
      if (returnFocus && returnFocus.isConnected) returnFocus.focus({ preventScroll: true });
      returnFocus = null;
    });
    // A press on the dimmed area outside the box closes it.
    dialog.addEventListener('click', function (event) {
      if (event.target !== dialog) return;
      var box = dialog.getBoundingClientRect();
      if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) dialog.close();
    });
  });
  root.addEventListener('click', function (event) {
    var close = event.target.closest('[data-close]');
    var dialog = close && close.closest('dialog');
    if (dialog && dialog.open) dialog.close();
  });

  // ---------------------------------------------------------------- Portfolio
  var grid = one('#gm-grid');
  if (grid) {
    var cards = all('.gm-card');
    var filters = all('[data-filter]');
    var count = one('#gm-count');
    var projectDialog = one('#gm-project');
    var slot = one('#gm-project-body');
    var shelf = one('#cases');
    var shown = null;

    var setFilter = function (name) {
      var visible = 0;
      cards.forEach(function (card) {
        var show = name === 'all' || card.dataset.category === name;
        card.hidden = !show;
        if (show) visible += 1;
      });
      filters.forEach(function (button) { button.setAttribute('aria-pressed', String(button.dataset.filter === name)); });
      count.textContent = visible + (visible === 1 ? ' project' : ' projects');
    };
    filters.forEach(function (button) {
      button.addEventListener('click', function () { setFilter(button.dataset.filter); });
    });
    one('.gm-filter-row').hidden = false;

    var putBack = function () {
      if (shown) shelf.appendChild(shown);
      shown = null;
    };
    var openProject = function (id, remember) {
      var target = id && document.getElementById(id);
      // A part inside a project (e.g. #playbooks inside the worksite) opens its project, then scrolls to the part.
      var story = target && (target.hasAttribute('data-case') ? target : target.closest('[data-case]'));
      if (!story || !canDialog) return false;
      var part = story !== target ? target : null;
      id = story.id;
      if (shown !== story) {
        putBack();
        slot.appendChild(story);
        shown = story;
      }
      projectDialog.setAttribute('aria-labelledby', id + '-title');
      openDialog(projectDialog);
      var title = document.getElementById(id + '-title');
      if (part) { part.focus({ preventScroll: true }); part.scrollIntoView(); }
      else if (title) title.focus({ preventScroll: true });
      if (remember) history.replaceState(null, '', '#' + id);
      return true;
    };
    if (canDialog) {
      grid.addEventListener('click', function (event) {
        var card = event.target.closest('.gm-card');
        if (card && plainClick(event) && openProject(card.dataset.project, true)) event.preventDefault();
      });
      projectDialog.addEventListener('close', function () {
        putBack();
        if (location.hash) history.replaceState(null, '', location.pathname + location.search);
      });
    } else {
      // No dialog support: show the project stories on the page, below the cards.
      document.documentElement.classList.remove('gm-js');
    }
    var fromAddress = function () {
      var id = decodeURIComponent(location.hash.slice(1));
      if (id === 'pf-apps-title') setFilter('apps');   // old "Portfolio / Apps" links
      else if (id) openProject(id, false);
    };
    fromAddress();
    window.addEventListener('hashchange', fromAddress);

    // A music video link waits for its premiere time.
    all('[data-from]').forEach(function (link) {
      var release = Date.parse(link.dataset.from);
      var reveal = function () { link.hidden = Date.now() < release; };
      reveal();
      var remaining = release - Date.now();
      if (remaining > 0 && remaining < 2147483647) setTimeout(reveal, remaining + 1000);
    });
  }

  // ---------------------------------------------------------------- Project brief
  var briefDialog = one('#gm-brief');
  if (briefDialog && canDialog) {
    var briefForm = one('#brief-form');
    var result = one('#brief-result');
    var preview = one('#brief-preview');
    var status = one('#brief-status');
    var errorBox = one('#brief-error');
    var service = one('#brief-service');
    var briefText = '';
    var requestText = '';
    var field = function (id) { return one('#' + id).value.trim(); };

    var openBrief = function (choice) {
      if (!openDialog(briefDialog)) return false;
      if (choice !== undefined && choice !== '' && service.options[Number(choice)]) service.selectedIndex = Number(choice);
      one('#brief-title').focus({ preventScroll: true });
      return true;
    };
    root.addEventListener('click', function (event) {
      var starter = event.target.closest('[data-brief]');
      if (starter && plainClick(event) && openBrief(starter.dataset.brief)) event.preventDefault();
    });
    // A project page's "Build something like this" link arrives as /here-to-help/?brief=1#ask.
    var asked = new URLSearchParams(location.search).get('brief');
    if (asked !== null && /^[0-4]$/.test(asked)) openBrief(asked);

    briefForm.addEventListener('submit', function (event) {
      event.preventDefault();
      var name = field('brief-name');
      var goal = field('brief-goal');
      var have = field('brief-have');
      if (!name || !goal) {
        errorBox.textContent = 'Add a project name and what it should help someone do.';
        errorBox.hidden = false;
        one(name ? '#brief-goal' : '#brief-name').focus();
        return;
      }
      errorBox.hidden = true;
      var start = service.options[service.selectedIndex].textContent.trim();
      briefText = 'GHOSTHEART PROJECT BRIEF\n\nProject: ' + name + '\nStarting point: ' + start +
        '\n\nWHAT IT SHOULD HELP SOMEONE DO\n' + goal +
        '\n\nWHAT I ALREADY HAVE\n' + (have || 'To be discussed.') +
        '\n\nNEXT CONVERSATION\nConfirm the audience, deliverables, boundaries, timing and budget before any work is agreed.';
      requestText = 'Project: ' + name + '\n\nWhat it should help someone do:\n' + goal +
        '\n\nWhat I already have:\n' + (have || 'To be discussed.');
      preview.textContent = briefText;
      briefForm.hidden = true;
      result.hidden = false;
      status.textContent = 'Your brief is ready on this page. Nothing has been sent.';
      one('#brief-ready').focus({ preventScroll: true });
      briefDialog.scrollTop = 0;
    });
    one('#brief-edit').addEventListener('click', function () {
      result.hidden = true;
      briefForm.hidden = false;
      one('#brief-name').focus();
    });
    one('#brief-download').addEventListener('click', function () {
      if (!briefText) return;
      var slug = field('brief-name').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 65) || 'project';
      var url = URL.createObjectURL(new Blob([briefText], { type: 'text/plain;charset=utf-8' }));
      var link = document.createElement('a');
      link.href = url;
      link.download = 'ghostheart-' + slug + '-brief.txt';
      document.body.appendChild(link);
      link.click();
      link.remove();
      setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
      status.textContent = 'Brief downloaded. Nothing has been sent.';
    });
    one('#brief-copy').addEventListener('click', function () {
      if (!briefText) return;
      var copied = function () { status.textContent = 'Brief copied. Nothing has been sent.'; };
      var failed = function () { status.textContent = 'Copy isn’t available in this browser. Select the brief text above, or download it.'; };
      if (!navigator.clipboard || !navigator.clipboard.writeText) return failed();
      navigator.clipboard.writeText(briefText).then(copied, failed);
    });
    // Puts the brief into the request form. The visitor still adds an email and presses Send.
    one('#brief-use').addEventListener('click', function () {
      var request = document.getElementById('help-form');
      var fields = request && request.querySelector('[data-help-fields]');
      if (!requestText || !request || !fields || fields.disabled) {
        status.textContent = 'The request form isn’t open right now. Copy or download your brief and email it to me.';
        return;
      }
      request.elements.details.value = requestText.slice(0, 3600);
      request.elements.service.value = service.value;
      var note = one('#gm-brief-added');
      note.textContent = 'Your brief is in the form below. Add your email and send it when you’re ready. Nothing has been sent yet.';
      note.hidden = false;
      returnFocus = request.elements.email;
      briefDialog.close();
      request.elements.email.focus({ preventScroll: true });
      request.scrollIntoView({ block: 'start' });
    });
  }
}());
