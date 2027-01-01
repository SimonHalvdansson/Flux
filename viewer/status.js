const $ = selector => document.querySelector(selector);
const REFRESH = 4000;
const STATES = {
    rendering: 'Rendering', encoding: 'Encoding', review: 'In review', failed: 'Failed', drawing: 'Drawing',
    revising: 'Revising', waiting: 'Waiting', ready: 'Ready', planned: 'Planned', held: 'On hold', live: 'Live',
};
// The queue bakes both cameras, then the real-time model.
const STAGES = {starting: 'Starting', 'landscapes portrait': 'Portrait view, step 1 of 3', 'landscapes wide': 'Landscape view, step 2 of 3'};

const hours = new Intl.DateTimeFormat('en-GB', {hour: '2-digit', minute: '2-digit'});
const weekday = new Intl.DateTimeFormat('en-GB', {weekday: 'short'});
const day = new Intl.DateTimeFormat('en-GB', {day: 'numeric', month: 'short'});
const full = new Intl.DateTimeFormat('en-GB', {dateStyle: 'medium', timeStyle: 'short'});
const digits = new Intl.NumberFormat('en-GB');

let data, scenes, now, received, trouble = '', busy = false, timer;
const expanded = new Set();

const plural = (n, word, many = word+'s') => `${digits.format(n)} ${n === 1 ? word : many}`;
const plain = text => text.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase();

function duration(seconds) {
    const minutes = Math.round(seconds/60);
    if (minutes < 1) return 'under a minute';
    if (minutes < 60) return minutes+'\u00a0min';
    const rest = minutes%60;
    return minutes < 600 && rest ? `${Math.floor(minutes/60)}\u00a0h ${rest}\u00a0min` : Math.round(minutes/60)+'\u00a0h';
}
// Longer estimates are only good to the nearest half hour.
function roughly(seconds) {
    return seconds < 3600 ? duration(seconds) : seconds > 4*3600 ? Math.round(seconds/3600)+'\u00a0h' : duration(Math.round(seconds/1800)*1800);
}
function ago(time) {
    const minutes = Math.floor((now-time)/60);
    if (minutes < 1) return 'just now';
    if (minutes < 60) return minutes+'\u00a0min ago';
    if (minutes < 1440) return Math.floor(minutes/60)+'\u00a0h ago';
    if (minutes < 10080) return plural(Math.floor(minutes/1440), 'day')+' ago';
    return day.format(time*1000);
}
// Round estimates to five minutes. They are not more accurate than that.
function around(time) {
    const rounded = Math.round(time/300)*300000;
    const today = new Date(now*1000).toDateString() === new Date(rounded).toDateString();
    return (today ? '' : weekday.format(rounded)+' ')+hours.format(rounded);
}
const stage = ({stage}) => STAGES[stage] ?? (stage.startsWith('models') ? '3D model, step 3 of 3' : stage);
const activity = scene => data.queue.activity?.[scene.id];
const task = work => [work.processor, work.label].filter(Boolean).join(' · ');

function elapsedTime(start) {
    const seconds = Math.max(0, Math.floor(now-start));
    return Math.floor(seconds/60)+'m '+String(seconds%60).padStart(2, '0')+'s';
}

function timerText(node, start) {
    set(node, 'data-start', start);
    write(node, start ? elapsedTime(start)+' elapsed' : '');
}

function make(tag, name, ...children) {
    const node = document.createElement(tag);
    if (name) node.className = name;
    node.append(...children);
    return node;
}
// Leave unchanged text and attributes alone so that a refresh costs nothing.
function write(node, text) {
    text ??= '';
    if (node.textContent !== text) node.textContent = text;
}
function set(node, name, value) {
    if (!value) node.removeAttribute(name);
    else if (node.getAttribute(name) !== String(value)) node.setAttribute(name, value);
}

const lists = new WeakMap();
// Keep one element per ID. A refresh updates and moves elements instead of
// rebuilding them, which preserves images, focus and the scroll position.
function sync(parent, items, create) {
    if (!lists.has(parent)) lists.set(parent, new Map());
    const rows = lists.get(parent);
    const wanted = new Set(items.map(item => item.id));
    for (const [id,{node}] of rows) {
        if (wanted.has(id)) continue;
        node.remove();
        rows.delete(id);
    }
    let next = parent.firstElementChild;
    for (const item of items) {
        if (!rows.has(item.id)) rows.set(item.id, create());
        const {node,update} = rows.get(item.id);
        update(item);
        if (node === next) next = next.nextElementSibling;
        else parent.insertBefore(node, next);
    }
}

function picture() {
    const img = make('img');
    img.alt = '';
    img.loading = 'lazy';
    const node = make('figure', 'blank', img);
    let shown;
    // Previews carry guide marks along the portrait crop and often cover the
    // landscape crop as well. Zoom to the part that becomes the thumbnail.
    img.onload = () => {
        const shape = img.src.includes('/preview/') && img.naturalWidth/img.naturalHeight;
        img.style.scale = !shape ? 1 : shape > .8 ? 1.67 : 1.06;
        node.classList.add('loaded');
    };
    return {node, show(image) {
        const src = image?.src;
        if (src === shown) return;
        const first = !shown;
        shown = src;
        node.classList.toggle('blank', !src);
        if (!src) return img.removeAttribute('src');
        if (first) return img.src = src;
        // Decode the new version before it replaces the old one.
        const fresh = new Image();
        fresh.src = src;
        fresh.decode().then(() => { if (src === shown) img.src = src; }, () => {});
    }};
}
function badge() {
    const node = make('span', 'state');
    return {node, show(state, text = STATES[state]) {
        set(node, 'data-state', state);
        write(node, text);
    }};
}
// Pictures from the app lead to the studio, renders and previews open in full.
function point(link, scene, image) {
    set(link, 'href', image?.kind === 'thumb' ? '/#'+scene.id : image?.src);
}

// A picture with a few lines of text, side by side or stacked depending on the list.
function card(describe) {
    return () => {
        const image = picture(), state = badge(), name = make('h3'), note = make('p'), when = make('small');
        const link = make('a', 'card', image.node, make('div', '', name, state.node, note, when));
        return {node: make('li', '', link), update(scene) {
            const about = describe(scene);
            point(link, scene, scene.latest);
            image.show(scene.latest);
            write(name, scene.name);
            state.show(about.state ?? scene.state, about.label);
            write(note, about.note);
            set(note, 'title', about.note);
            write(when, about.when);
        }};
    };
}
function progress(scene) {
    const note = scene.note || scene.description;
    const work = activity(scene);
    if (work) return {note, label: work.steps[work.index], when: task(work)};
    if (scene.state === 'rendering') return {note, when: stage(data.queue.running)};
    if (scene.state === 'encoding') return {note, when: 'Packing the files'};
    if (scene.state === 'review' && scene.result?.ok) return {note, when: 'Rendered '+ago(scene.result.finished)};
    if (scene.latest?.kind === 'preview') return {note, when: 'Preview '+ago(scene.latest.updated)};
    return {note, when: 'Updated '+ago(scene.updated)};
}
// The queue has finished a scene, or its picture in the app has changed.
function outcome({published,result,changed}) {
    const took = result?.ok && result.minutes ? ', took '+duration(result.minutes*60) : '';
    if (published === changed) return {state: 'live', label: 'In the app', when: ago(changed)+took};
    return {state: 'review', label: 'Rendered', when: ago(changed)+took};
}

function line(side) {
    return () => {
        const image = picture(), name = make('strong'), note = make('small'), end = make('span', 'side');
        const link = make('a', 'line', image.node, make('span', 'text', name, note), end);
        const node = make('li', '', link);
        return {node, update(scene) {
            point(link, scene, scene.latest);
            image.show(scene.latest);
            write(name, scene.name);
            write(note, scene.wait || scene.note || scene.description);
            set(note, 'title', scene.wait || scene.note);
            write(end, side(scene));
            node.classList.toggle('unqueued', scene.state === 'ready');
        }};
    };
}

function failure() {
    const image = picture(), state = badge(), name = make('strong'), when = make('small'), problem = make('p');
    const node = make('li', '', image.node, make('div', '', name, state.node, when, problem));
    return {node, update({name: title, latest, result}) {
        image.show(latest);
        write(name, title);
        state.show('failed');
        write(when, result.finished ? ago(result.finished)+(result.minutes ? `, after ${duration(result.minutes*60)}` : '') : '');
        write(problem, result.problem);
    }};
}

function city() {
    const rank = make('td', 'rank listed'), name = make('strong'), below = make('small', 'narrow');
    const country = make('td', 'wide listed'), population = make('td', 'number listed'), subject = make('td', 'wide subject');
    const node = make('tr', '', rank, make('td', '', name, below), country, population, subject);
    return {node, update(item) {
        const about = (item.subject ?? '')+(item.planned ? ' (planned)' : '');
        write(rank, item.rank ? String(item.rank) : '');
        write(name, item.city);
        write(below, [item.country, about].filter(Boolean).join(' · '));
        write(country, item.country);
        write(population, item.population ? digits.format(item.population) : '');
        set(population, 'title', [item.basis, item.year].filter(Boolean).join(', '));
        write(subject, about);
    }};
}

function row() {
    const image = picture(), state = badge(), name = make('strong'), description = make('small', 'wide'), below = make('small', 'narrow');
    const place = make('small');
    const collection = make('td', 'wide'), country = make('td', 'wide listed'), population = make('td', 'wide number listed'), updated = make('td', 'number');
    const link = make('a', 'line', image.node, make('span', 'text', name, description, below));
    const node = make('tr', '', make('td', '', link), make('td', '', state.node, place), collection, country, population, updated);
    return {node, update(scene) {
        point(link, scene, scene.image);
        image.show(scene.image);
        write(name, scene.name);
        write(description, scene.description);
        const size = scene.population ? digits.format(scene.population) : '';
        write(below, [scene.country ?? scene.collection, size].filter(Boolean).join(' · '));
        state.show(scene.state);
        set(state.node, 'title', scene.note);
        write(place, scene.state === 'live' ? '' : scene.live ? 'In the app' : 'New scene');
        write(collection, scene.collection);
        write(country, scene.country);
        write(population, size);
        write(updated, scene.updated ? ago(scene.updated) : '');
        set(updated, 'title', scene.published ? 'Picture in the app from '+full.format(scene.published*1000) : 'Not in the app yet');
    }};
}

// Fill a section and offer anything past the first rows behind a button.
function fill(id, selector, items, create, rows = Infinity) {
    const section = $('#'+id), list = section.querySelector(selector), button = section.querySelector('.more');
    const columns = getComputedStyle(list).gridTemplateColumns;
    const limit = rows*(columns === 'none' ? 1 : columns.split(' ').length);
    sync(list, expanded.has(id) ? items : items.slice(0, limit), create);
    if (rows < Infinity) {
        button.hidden = items.length <= limit;
        write(button, expanded.has(id) ? 'Show fewer' : `Show all ${items.length}`);
        button.onclick = () => {
            if (!expanded.delete(id)) expanded.add(id);
            render();
        };
    }
}
function heading(id, text, empty) {
    write($(`#${id} .heading p`), text);
    $(`#${id} > .empty`).hidden = !empty;
    $('#'+id).classList.toggle('vacant', empty);
}

function showNotices() {
    const {queue,counts,problems} = data ?? {queue: {}, problems: []};
    const notices = [];
    const waiting = queue.pending?.length ? plural(counts.waiting, 'scene is', 'scenes are')+' waiting' : '';
    if (trouble) notices.push({id: 'trouble', text: trouble+(data ? ` This is the status from ${hours.format(received)}.` : ' Trying again.')});
    if (waiting && queue.worker === false) notices.push({id: 'worker', urgent: true, text: `The render worker is not running, and ${waiting}. Start it with`, command: 'python tools/scene_queue.py run'});
    else if (waiting && queue.paused) notices.push({id: 'paused', text: `The queue is paused${queue.running ? ' after this scene' : ''}, and ${waiting}. Continue with`, command: 'python tools/scene_queue.py resume'});
    else if (waiting && queue.full) {
        const needed = (queue.minimumFree ?? 5*1024**3)/1024**3;
        notices.push({id: 'full', urgent: true, text: `The disk is almost full, and ${waiting}. Rendering needs ${+needed.toFixed(1)} GiB, and ${(queue.free/1024**3).toFixed(1)} GiB is free.`});
    }
    for (const {name,older} of problems) notices.push({id: name, text: `${name} cannot be read.${older ? ' Showing its last complete version.' : ''}`});
    sync($('#notices'), notices, () => {
        const text = make('span'), command = make('code');
        const node = make('li', '', text, command);
        return {node, update(notice) {
            node.classList.toggle('urgent', !!notice.urgent);
            write(text, notice.text);
            write(command, notice.command);
            command.hidden = !notice.command;
        }};
    });
}

function showCounts() {
    const {counts,queue,roadmap} = data;
    const show = (name, value, detail) => {
        const node = $(`[data-count=${name}]`);
        write(node.querySelector('strong'), value);
        write(node.querySelector('small'), detail);
    };
    const cities = scenes.filter(scene => scene.live && scene.collection === 'Cities').length;
    show('live', digits.format(counts.live), `${plural(cities, 'city', 'cities')}, ${plural(counts.live-cities, 'other')}`);
    const revised = scenes.filter(scene => scene.state === 'revising').length;
    show('drawing', digits.format(counts.drawing), [[counts.drawing-revised, 'new'], [revised, 'revised']].filter(([n]) => n).map(pair => pair.join(' ')).join(', '));
    show('waiting', digits.format(counts.waiting), queue.pace && queue.pending.length ? 'About '+roughly(queue.pace*queue.pending.length) : '');
    show('rendered', digits.format(counts.rendered_today), counts.failed ? `${counts.failed} failed` : queue.average ? duration(queue.average)+' each' : '');
    show('cities', roadmap ? digits.format(counts.covered) : '–', roadmap ? `Of the ${counts.cities} largest` : 'No roadmap yet');
}

// Each segment is a finished, current or future milestone. Elapsed time
// alone does not imply a render has completed a particular step.
function timeline() {
    const node = make('ol', 'steps');
    return {node, show(work) {
        node.hidden = !work;
        if (!work) return;
        const items = work.steps.map((label, index) => ({id: index, label, current: work.index, wideReady: work.wideReady}));
        sync(node, items, () => {
            const node = make('li');
            return {node, update(item) {
                write(node, item.label);
                const ready = item.label === 'Wide' && item.wideReady;
                const state = item.id < item.current || ready ? 'Complete' : item.id === item.current ? 'Current' : 'Pending';
                set(node, 'data-step', state);
                set(node, 'aria-label', item.label+' · '+state);
                set(node, 'aria-current', item.id === item.current ? 'step' : null);
            }};
        });
    }};
}

function parallel() {
    const image = picture(), name = make('strong'), age = make('small'), step = make('p'), steps = timeline();
    const link = make('a', '', image.node);
    const node = make('li', '', link, make('div', 'text', make('div', 'pair', name, age), step, steps.node));
    return {node, update(scene) {
        const work = activity(scene);
        point(link, scene, scene.latest);
        set(link, 'aria-label', scene.name);
        image.show(scene.latest);
        write(name, scene.name);
        timerText(age, work?.started);
        write(step, progress(scene).when);
        steps.show(work);
    }};
}

function performanceStats(pending) {
    const {machine, throughput, average} = data.queue;
    const items = [];
    function metric(id, value, tip) { items.push({id, value, tip}); }
    if (throughput) metric('Recent pace', throughput.toFixed(1)+' scenes/h', 'Based on the latest completed renders');
    if (pending.at(-1)?.starts && average) {
        const eta = pending.at(-1).starts+average;
        metric('Queue left', '≈ '+roughly(eta-now), 'Estimated finish around '+around(eta));
    }
    if (Number.isFinite(machine?.cpu)) metric('CPU', machine.cpu+'%', 'Total processor use');
    if (machine?.ram > 0) metric('RAM free', (machine.free/1024).toFixed(1)+' GiB', 'Available system memory');
    if (Number.isFinite(machine?.gpu)) metric('GPU', machine.gpu+'%', machine.name+' · whole device');
    if (machine?.vram > 0) metric('VRAM', (machine.memory/1024).toFixed(1)+' / '+(machine.vram/1024).toFixed(1)+' GiB', machine.name+' · whole device');
    $('#performance').hidden = !items.length;
    sync($('#performance'), items, () => {
        const title = make('small'), value = make('strong'), node = make('li', '', title, value);
        return {node, update(item) {
            write(title, item.id);
            write(value, item.value);
            set(node, 'title', item.tip);
        }};
    });
}

const job = (() => {
    const image = picture(), state = badge(), name = make('h2'), step = make('p');
    const fill = make('div'), meter = make('div', 'meter', fill), spent = make('span'), left = make('span');
    meter.setAttribute('role', 'progressbar');
    const link = make('a', '', image.node);
    const steps = timeline();
    const text = make('div', 'text', state.node, name, step, steps.node, meter, make('p', 'times', spent, left));
    $('#job').append(link, text);
    return scene => {
        const {running,average,worker,paused,full: crowded,pending} = data.queue;
        const work = scene && activity(scene);
        steps.show(work);
        timerText(spent, work?.started || running?.started);
        $('#job').classList.toggle('idle', !scene);
        link.hidden = !scene;
        meter.hidden = left.hidden = !running;
        spent.hidden = !running && !work?.started;
        if (!scene) {
            state.show('held', 'Idle');
            write(name, paused ? 'Queue paused' : !pending.length ? 'Queue empty' :
                crowded ? 'Waiting for disk space' : worker === false ? 'Waiting for a worker' : 'Starting next scene');
            write(step, worker === false ? 'Render worker stopped' : worker ? 'Render worker running' : '');
            return;
        }
        point(link, scene, scene.latest);
        set(link, 'aria-label', scene.name);
        image.show(scene.latest);
        state.show(scene.state, work ? 'Step '+(work.index+1)+' of '+work.steps.length+' · '+work.steps[work.index] : undefined);
        write(name, scene.name);
        if (!running) {
            write(step, progress(scene).when);
            return;
        }
        const elapsed = Math.max(0, now-running.started), remaining = average && average-elapsed;
        write(step, work ? task(work) : stage(running));
        const percent = average ? Math.min(97, Math.round(100*elapsed/average)) : 0;
        set(fill, 'style', `width:${percent}%`);
        meter.hidden = !!work || !average;
        write(left, !average ? 'No estimate yet' : remaining > 60 ? `About ${roughly(remaining)} left` :
            elapsed < 1.3*average ? 'Almost done' : 'Longer than usual');
        set(meter, 'aria-label', 'Progress for '+scene.name);
        set(meter, 'aria-valuenow', String(percent));
        set(meter, 'aria-valuetext', `${spent.textContent}, ${left.textContent}`);
    };
})();

const form = $('#scenes form');
const fields = ['search', 'state', 'collection', 'country', 'sort'];
function choices(name, everything, options) {
    const select = form.elements[name];
    const signature = JSON.stringify(options);
    // Changing the options would close an open menu.
    if (select.dataset.options === signature || document.activeElement === select) return;
    const value = select.dataset.options ? select.value : select.dataset.wanted ?? '';
    select.replaceChildren(new Option(everything, ''), ...options.map(([key,label]) => new Option(label, key)));
    select.dataset.options = signature;
    select.value = value;
    if (select.selectedIndex < 0) select.value = '';
}
function showScenes() {
    const states = new Set(scenes.map(scene => scene.state));
    states.add('live');
    choices('state', 'Any state', Object.entries(STATES).filter(([key]) => states.has(key)));
    choices('collection', 'All collections', [...new Set(scenes.map(scene => scene.collection))].map(name => [name,name]));
    choices('country', 'All countries', [...new Set(scenes.map(scene => scene.country).filter(Boolean))].sort().map(name => [name,name]));
    const {search,state,collection,country,sort} = Object.fromEntries(fields.map(name => [name, form.elements[name].value]));
    const words = plain(search).split(/\s+/).filter(Boolean);
    const found = scenes.filter(scene =>
        (!state || (state === 'live' ? scene.live : scene.state === state)) &&
        (!collection || scene.collection === collection) && (!country || scene.country === country) &&
        words.every(word => scene.words.includes(word)));
    const byName = (a,b) => a.name.localeCompare(b.name, 'en');
    found.sort(sort === 'name' ? byName : sort === 'population' ?
        (a,b) => (b.population ?? 0)-(a.population ?? 0) || byName(a,b) : (a,b) => (b.updated ?? 0)-(a.updated ?? 0) || byName(a,b));
    fill('scenes', 'tbody', found, row);
    $('#scenes table').hidden = !found.length;
    heading('scenes', found.length === scenes.length ? plural(scenes.length, 'scene') : `${found.length} of ${plural(scenes.length, 'scene')}`, !found.length);
}

function render() {
    if (data) now = data.now+(performance.now()-data.clock)/1000;
    showNotices();
    if (!data) return;
    const {queue,coming,roadmap} = data;
    $('#content').hidden = false;
    // Country and population come from the roadmap.
    $('#content').classList.toggle('unlisted', !roadmap);
    const byId = new Map(scenes.map(scene => [scene.id,scene]));
    const recent = (a,b) => (b.updated ?? 0)-(a.updated ?? 0);
    const having = (...states) => states.flatMap(state => scenes.filter(scene => scene.state === state).sort(recent));
    showCounts();
    const first = queue.running?.id ?? queue.encoding[0];
    job(byId.get(first));
    sync($('#parallel'), queue.encoding.filter(id => id !== first).map(id => byId.get(id)), parallel);
    const pending = queue.pending.map(id => byId.get(id));
    performanceStats(pending);
    for (const [i, scene] of pending.entries()) {
        const prep = queue.preparing ?? queue.activity?.[first]?.preparing;
        const source = prep?.id === scene.id ? (prep.camera === 'both' ? 'Both cameras ready' :
            prep.camera === 'portrait' ? 'CPU preparing portrait' : 'CPU preparing wide view') :
            queue.prepared?.includes(scene.id) ? (queue.portraitReady ? 'Both cameras ready' : 'Wide geometry ready') :
            queue.scripts?.includes(scene.id) ? 'Script ready' : 'Queued';
        const previous = i ? pending[i-1] : byId.get(queue.running?.id);
        const reason = queue.paused ? 'Queue paused' : queue.full ? 'Waiting for disk space' :
            queue.worker === false ? 'Waiting for a worker' : !i && queue.hold ? queue.hold :
            previous ? 'After '+previous.name : 'Next to start';
        scene.wait = source+' · '+reason;
    }
    const arrival = scene => scene.state === 'ready' ? 'Not queued' : scene.starts ? around(scene.starts) : '';
    sync($('#next ol'), pending.slice(0, 4), line(arrival));
    $('#next').hidden = !pending.length;
    write($('#next small'), pending[0]?.starts ? 'Estimated start' : '');

    const current = having('rendering', 'encoding', 'review');
    $('#now').hidden = !current.length;
    fill('now', '.cards', current, card(progress));
    heading('now', '', !current.length);

    const fresh = having('drawing', 'held').filter(scene => !scene.live), revised = having('revising', 'held', 'planned').filter(scene => scene.live);
    const heldOnly = fresh.length + revised.length > 0 && [...fresh, ...revised].every(scene => scene.state === 'held');
    $('#drawing').classList.toggle('held', heldOnly);
    write($('#drawing h2'), heldOnly ? 'On hold' : 'Being drawn');
    fill('drawing', '.tiles', fresh, card(progress));
    fill('drawing', '.lines', revised, line(scene => ({held: 'On hold', planned: 'Planned'})[scene.state] ?? ago(scene.updated)), 4);
    $('#drawing > h3').hidden = !revised.length;
    heading('drawing', '', !fresh.length && !revised.length);

    const queued = [...pending, ...having('ready')];
    fill('waiting', '.lines', queued, line(arrival), 8);
    heading('waiting', queue.pace && pending.length && pending[0].starts ? 'Estimated start times, done around '+around(pending.at(-1).starts+queue.average) : '', !queued.length);

    for (const scene of scenes) scene.changed = Math.max(scene.published ?? 0, scene.result?.ok ? scene.result.finished : 0);
    const finished = scenes.filter(scene => scene.changed > now-3*86400).sort((a,b) => b.changed-a.changed);
    const failed = having('failed');
    fill('finished', '.failures', failed, failure);
    fill('finished', '.tiles', finished, card(outcome), 2);
    heading('finished', '', !finished.length && !failed.length);

    const candidates = coming.filter(item => !item.suburb_of), suburbs = coming.filter(item => item.suburb_of);
    for (const item of coming) item.id = item.scene ?? `${item.city}, ${item.country}`;
    fill('cities', 'tbody', candidates, city, 12);
    $('#cities table').hidden = !candidates.length;
    heading('cities', roadmap?.paused ?? '', !roadmap);
    const parent = item => byId.get(item.suburb_of)?.name ?? item.suburb_of;
    write($('#suburbs'), suburbs.length ? 'Suburbs of larger cities: '+suburbs.map(item => `${item.city} (${parent(item)})`).join(', ') : '');
    $('#cities details').hidden = !roadmap?.method && !roadmap?.sources?.length;
    write($('#cities details p'), roadmap?.method);
    sync($('#cities details ul'), (roadmap?.sources ?? []).filter(source => /^https?:/.test(source.url)).map(source => ({...source, id: source.url})), () => {
        const link = make('a');
        return {node: make('li', '', link), update({title,url}) {
            write(link, title || url);
            set(link, 'href', url);
        }};
    });
    showScenes();
    write($('#fresh'), trouble ? '' : 'Updated '+hours.format(received));
}

// Only the elapsed counters tick between polls. A background tab stays idle.
setInterval(() => {
    if (document.hidden || !data || trouble) return;
    now = data.now+(performance.now()-data.clock)/1000;
    for (const node of document.querySelectorAll('#work [data-start]')) {
        write(node, elapsedTime(Number(node.dataset.start))+' elapsed');
    }
}, 1000);

async function refresh() {
    clearTimeout(timer);
    if (busy) return;
    busy = true;
    let problem = 'The studio server is not responding.';
    try {
        const response = await fetch('/status.json');
        if (!response.ok) {
            problem = 'The studio server could not put the status together. Its output says why.';
            throw new Error(response.statusText);
        }
        data = {...await response.json(), clock: performance.now()};
        scenes = data.scenes;
        for (const scene of scenes) scene.words = plain([scene.name, scene.id, scene.description, scene.country, scene.collection].join(' '));
        received = Date.now();
        trouble = '';
    } catch (error) {
        console.error(error);
        trouble = problem;
    }
    busy = false;
    render();
    if (!document.hidden) timer = setTimeout(refresh, REFRESH);
}
// A hidden tab stops asking and catches up when it is shown again.
document.addEventListener('visibilitychange', () => document.hidden ? clearTimeout(timer) : refresh());

window.addEventListener('resize', render);

// Keep the filters in the address so that a reload restores them.
const query = new URLSearchParams(location.search);
for (const name of fields) {
    form.elements[name].value = query.get(name) ?? '';
    form.elements[name].dataset.wanted = query.get(name) ?? '';
}
form.addEventListener('input', () => {
    const chosen = fields.map(name => [name, form.elements[name].value]).filter(([,value]) => value);
    history.replaceState(null, '', location.pathname+(chosen.length ? '?'+new URLSearchParams(chosen) : '')+location.hash);
    showScenes();
});
form.addEventListener('submit', event => event.preventDefault());
$('[data-count=live]').addEventListener('click', () => {
    form.elements.state.value = 'live';
    form.dispatchEvent(new Event('input'));
});
refresh();
