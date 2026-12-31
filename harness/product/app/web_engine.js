'use strict';
// The real engine for the website's screens (public/studio/engine.js there is the pretend one): the same calls, answered by app.py on this computer.
// Served in its place by `app.py --screens <the website's public folder>`.  No accounts here: the computer running it counts as signed in.
window.Engine = (() => {
  const TOKEN = '@TOKEN@';
  // what the screens keep between visits: in the browser's own database, or only until the page closes where that is not allowed
  const kept = (() => {
    const inPage = new Map();
    const ready = new Promise(resolve => {
      let ask; try { ask = indexedDB.open('videos-of-you-real', 1) } catch { return resolve(null) }
      ask.onupgradeneeded = () => ask.result.createObjectStore('kv');
      ask.onsuccess = () => resolve(ask.result); ask.onerror = () => resolve(null);
    });
    async function run(write, request) {   // one request against the store; it counts once the whole transaction is through
      const db = await ready; if (!db) throw new Error('no database');
      return new Promise((resolve, reject) => {
        const t = db.transaction('kv', write ? 'readwrite' : 'readonly'), r = request(t.objectStore('kv'));
        t.addEventListener('complete', () => resolve(r.result)); t.addEventListener('abort', () => reject(t.error));
      });
    }
    return {
      async read(key) { return inPage.has(key) ? inPage.get(key) : run(false, s => s.get(key)).catch(() => undefined) },
      async write(key, value) { try { await run(true, s => s.put(value, key)); inPage.delete(key) } catch { inPage.set(key, value) } },
      async remove(key) { inPage.delete(key); await run(true, s => s.delete(key)).catch(() => {}) },
    };
  })();

  function fail(code) { const e = new Error(code); e.code = code; throw e }   // the screens tell faults apart by this code
  const post = async (path, body, type) => {
    let r; try { r = await fetch(path, { method: 'POST', headers: { 'X-App': TOKEN, ...(type && { 'Content-Type': type }) }, body }) } catch { fail('fault') }
    const j = await r.json().catch(() => ({})); if (j.error === 'reload') location.reload(); if (!r.ok) fail(j.error || 'fault'); return j;
  };
  const api = (k, a = {}) => post('/api/' + k, JSON.stringify(a), 'application/json');
  const waiting = { get: () => { try { return localStorage.getItem('st_real_pending') } catch { return null } }, set: v => { try { v ? localStorage.setItem('st_real_pending', v) : localStorage.removeItem('st_real_pending') } catch {} } };

  const ms = v => ({ ...v, asked: v.asked * 1000 });   // the engine counts in seconds, the screens in thousandths
  const calls = {
    async home() {
      const H = await api('home'), p = waiting.get();
      return { account: { email: H.mail || '', computer: 'on', tell: { email: !!H.mail, phone: false }, freeUsed: false }, unconfirmed: null,
        people: H.people.map(x => ({ ...x, demo: false })), videos: H.videos.map(ms), pending: p && !H.people.some(x => x.id === p) ? p : null, photos: H.photos };
    },
    async video(a) {   // a video still being made has no picture yet: the person's; a time that ran out reads as almost done
      const v = await api('video', a); return { ...ms(v), poster: v.poster || (v.person ? '/m/person/' + v.person : null), left: Math.max(1, v.left || 0) };
    },
    async person_yes(a) { const r = await api('person_yes', a); waiting.set(''); return r },
    async person_away(a) { const r = await api('person_away', a); if (waiting.get() === a.i) waiting.set(''); await kept.remove('film:' + a.i); return r },
    // accounts belong to the website; on this computer there are none, and nothing here may delete anything by that road
    sign_out: () => ({}), start_over: () => ({}), computer: () => ({}), tell: () => ({}),
    sign_up: () => fail('fault'), confirm: () => fail('fault'), sign_in: () => fail('fault'), account_away: () => fail('fault'), demo: () => fail('fault'),
  };
  return {
    real: true,
    call: async (name, args = {}) => calls[name] ? calls[name](args) : api(name, args),
    async send(name, args, blob) {
      if (name === 'own_picture') return post('/api/own_picture', blob, blob.type || 'application/octet-stream');
      const q = new URLSearchParams(Object.entries(args).filter(([, v]) => v !== '' && v != null));
      const r = await post('/api/' + name + '?' + q, blob, 'application/octet-stream');
      if (name === 'film' && !args.energy) { waiting.set(r.id); await kept.write('film:' + r.id, blob) }
      return r;
    },
    film: id => kept.read(`film:${id}`),
    hold: (name, value) => value ? kept.write(`hold:${name}`, value) : kept.remove(`hold:${name}`),
    held: name => kept.read(`hold:${name}`),
  };
})();
