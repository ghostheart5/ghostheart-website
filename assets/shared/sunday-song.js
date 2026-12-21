// Shared public release history. Keep the built-in Week 7 catalog if offline.
(() => {
  const feed = 'https://raw.githubusercontent.com/ghostheart5/ghostheart-website/sunday-data/songs.json';
  const home = document.getElementById('week');
  const songs = document.getElementById('songlist');
  const films = document.querySelector('.films');
  const watchURL = id => 'https://www.youtube.com/watch?v=' + id;
  const preview = id => 'https://i.ytimg.com/vi/' + id + '/hqdefault.jpg';
  const seen = new Set(['xTg3u7pfwqc']);
  let latest = '2026-12-20';
  function fill(card, item) {
    const {id, title, date} = item;
    const heading = card.querySelector('h3');
    if (heading) heading.textContent = title.toUpperCase();
    const copy = card.querySelector('p');
    if (copy) copy.textContent = 'Official music video · ' + new Date(date + 'T12:00:00Z').toLocaleDateString('en-US', {timeZone:'UTC', month:'long',day:'numeric',year:'numeric'});
    const link = card.matches('a') ? card : card.querySelector('a');
    link.href = watchURL(id);
    const img = card.querySelector('img');
    if (img) img.src = preview(id);
    if (card.matches('.row')) link.setAttribute('aria-label','Listen to ' + title);
    if (card.matches('.video')) {
      card.querySelector('span').textContent = title.toUpperCase();
      link.setAttribute('aria-label','Play ' + title + ' on YouTube');
    }
    const player = card.querySelector('button.player');
    if (player) {
      player.dataset.yt = id;
      player.setAttribute('aria-label','Play ' + title);
      player.onclick = () => {
        const frame = document.createElement('iframe');
        frame.src = 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&rel=0';
        frame.title = title;
        frame.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
        frame.allowFullscreen = true;
        const box = document.createElement('div');
        box.className = 'player';
        box.append(frame);
        player.replaceWith(box);
      };
    }
    return card;
  }
  const feature = document.querySelector('.feat[data-from]');
  const model = feature && feature.cloneNode(true);
  function add(item, week) {
    if (home) {
      home.href = watchURL(item.id);
      home.querySelector('b').textContent = item.title;
      home.querySelector('span').textContent = 'Week ' + String(week).padStart(2,'0') + ' · ' + item.title + ' · Watch ›';
    }
    if (songs) {
      const videos = document.getElementById('videos');
      songs.prepend(fill(songs.querySelector('.row').cloneNode(true), item));
      videos.prepend(fill(videos.querySelector('.video').cloneNode(true), item));
      songs.querySelectorAll('.num').forEach((n,i) => {n.textContent = i+1;});
    }
    if (films) {
      const current = document.querySelector('.feat[data-from]');
      const previous = {id:current.querySelector('a').href.split('v=')[1],title:current.querySelector('h3').textContent,date:latest};
      const card = fill(films.querySelector('.film').cloneNode(true), previous);
      card.querySelector('p').textContent = current.querySelector('p').textContent;
      card.removeAttribute('data-from');
      card.hidden = false;
      films.prepend(card);
      const next = fill(model.cloneNode(true), item);
      next.hidden = false;
      current.replaceWith(next);
    }
  }
  function addStory(item) {
    const panel = document.querySelector('#lyrics .catalog');
    if (!panel || !seen.has(item.id) || typeof item.story !== 'string' || !item.story.trim() ||
        typeof item.lyrics !== 'string' || !item.lyrics.trim() || document.getElementById('story-' + item.id)) return;
    const card = panel.querySelector('.song-story').cloneNode(true);
    card.id = 'story-' + item.id;
    card.dataset.release = item.date;
    card.querySelector('h3').textContent = item.title;
    const link = card.querySelector('a');
    link.href = watchURL(item.id);
    link.setAttribute('aria-label','Watch ' + item.title);
    const lines = item.lyrics.trim().replace(/\r\n?/g,'\n');
    card.querySelector('blockquote').textContent = lines.split('\n').filter(Boolean).slice(0,2).join('\n');
    card.querySelector('p').textContent = item.story;
    card.querySelector('details').open = false;
    card.querySelector('summary span').textContent = ' · ' + item.title;
    const words = card.querySelector('.words');
    words.replaceChildren();
    for (const stanza of lines.split(/\n\s*\n/)) {
      const paragraph = document.createElement('p');
      paragraph.textContent = stanza;
      words.append(paragraph);
    }
    const next = Array.from(panel.querySelectorAll('.song-story')).find(el => !el.dataset.release || el.dataset.release < item.date);
    panel.insertBefore(card, next || null);
  }
  async function sync() {
    try {
      const res = await fetch(feed, {cache:'no-cache', credentials:'omit',referrerPolicy:'no-referrer'});
      if (!res.ok) return;
      const list = await res.json();
      if (!Array.isArray(list)) return;
      const today = new Intl.DateTimeFormat('sv-SE',{timeZone:'America/Chicago'}).format(new Date());
      for (const [i,item] of list.entries()) {
        if (!item || !/^[\w-]{11}$/.test(item.id) || typeof item.title !== 'string' || !item.title.trim() ||
            !/^\d{4}-\d{2}-\d{2}$/.test(item.date) || item.date > today || item.date <= latest || seen.has(item.id)) continue;
        add(item, 8+i);
        seen.add(item.id);
        latest = item.date;
      }
      // Lyrics can arrive after the public video. Revisit previously seen releases too.
      if (songs) for (const item of list) {
        if (item && item.date <= today && typeof item.title === 'string' && item.title.trim()) addStory(item);
      }
    } catch { /* Leave the last rendered release in place. */ }
  }
  sync();
  document.addEventListener('visibilitychange', () => { if (!document.hidden) sync(); });
  setInterval(() => { if (!document.hidden) sync(); }, 15*60*1000);
})();
