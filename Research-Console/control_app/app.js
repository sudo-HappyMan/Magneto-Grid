const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];
let latest = { connected: false, ready: false, board: null, events: [] };
let speedDirty = false;
let gateSliderEditing = false;
let quickFeedActive = false;
let quickFeedTaskRunning = false;
const QUICK_FEED_HALF_CYCLE_MS = 120;
let toastTimer;
let feedAnglesDirty = false;

function feedAnglesPayload() {
  const ids = ['feed-low-angle', 'feed-high-angle', 'trial-feed-low-angle', 'trial-feed-high-angle'];
  const values = ids.map(id => Number($(`#${id}`).value));
  if (ids.some((id, index) => $(`#${id}`).value.trim() === '' || !Number.isInteger(values[index])) ||
      values[0] < 0 || values[1] > 43 || values[0] >= values[1] ||
      values[2] < 0 || values[3] > 43 || values[2] >= values[3]) {
    throw new Error('Set whole-number feed angles from 0° to 43°, with low below high');
  }
  return { quick_low: values[0], quick_high: values[1], trial_low: values[2], trial_high: values[3] };
}

async function saveFeedAngles() {
  const result = await postJson('/api/feed/settings', feedAnglesPayload());
  feedAnglesDirty = false;
  return result.settings;
}

async function loadFeedAngles() {
  const data = await getJson('/api/feed/settings');
  if (feedAnglesDirty) return;
  for (const [key, id] of Object.entries({quick_low: 'feed-low-angle', quick_high: 'feed-high-angle',
      trial_low: 'trial-feed-low-angle', trial_high: 'trial-feed-high-angle'})) $(`#${id}`).value = data.settings[key];
  render(latest);
}

function toast(message, error = false) {
  const el = $('#toast');
  el.textContent = message;
  el.classList.toggle('error', error);
  el.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('show'), 3800);
}

async function getJson(url) {
  const response = await fetch(url, { cache: 'no-store' });
  if (!response.ok) throw new Error(`Request failed (${response.status})`);
  return response.json();
}

async function postJson(url, payload) {
  const response = await fetch(url, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  const data = await response.json();
  if (!response.ok || !data.ok) throw new Error(data.error || 'Command failed');
  return data;
}

async function action(name, value) {
  try {
    if (['stop', 'gate_open', 'gate_close', 'gate_angle'].includes(name)) quickFeedActive = false;
    await postJson('/api/action', { action: name, value });
    if (name === 'speed') speedDirty = false;
    await refreshStatus();
  } catch (error) { toast(error.message, true); }
}

async function quickFeed() {
  if (quickFeedTaskRunning) {
    quickFeedActive = false;
    $('#feed-button').textContent = 'STOPPING…';
    return;
  }
  if (!latest.ready) return;
  let low, high;
  try { ({quick_low: low, quick_high: high} = feedAnglesPayload()); }
  catch (error) { toast(error.message, true); return; }
  quickFeedTaskRunning = true;
  quickFeedActive = true;
  $('#feed-button').textContent = 'STOP FEED';
  try {
    let angle = low;
    while (quickFeedActive && latest.ready) {
      await postJson('/api/action', { action: 'gate_angle', value: angle });
      angle = angle === low ? high : low;
      await new Promise(resolve => setTimeout(resolve, QUICK_FEED_HALF_CYCLE_MS));
    }
  } catch (error) {
    toast(error.message, true);
  } finally {
    quickFeedActive = false;
    try { if (latest.ready) await postJson('/api/action', { action: 'gate_close' }); }
    catch (error) { toast(error.message, true); }
    quickFeedTaskRunning = false;
    await refreshStatus();
  }
}

window.addEventListener('pagehide', () => {
  if (!quickFeedTaskRunning) return;
  quickFeedActive = false;
  fetch('/api/action', {
    method: 'POST', keepalive: true,
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ action: 'gate_close' })
  }).catch(() => {});
});

function selectView(name) {
  $$('.view').forEach(el => el.classList.toggle('active', el.id === name));
  $$('.nav-item').forEach(el => el.classList.toggle('active', el.dataset.view === name));
  if (name === 'results') renderResearchResults().catch(error => toast(error.message, true));
  if (name === 'predictive') {
    const frame = $('#predictive-frame');
    if (!frame.src) frame.src = frame.dataset.src;
  }
}

async function renderResearchResults() {
  const root = $('#research-results');
  const data = await getJson('/results/results_summary.json');
  root.replaceChildren();
  function section(title, subtitle) {
    const panel = document.createElement('section'); panel.className = 'panel results-panel';
    const heading = document.createElement('h3'); heading.textContent = title; panel.append(heading);
    if (subtitle) { const note = document.createElement('p'); note.className = 'video-help'; note.textContent = subtitle; panel.append(note); }
    root.append(panel); return panel;
  }
  function link(parent, label, path) {
    const a = document.createElement('a'); a.className = 'video-link'; a.href = `/results/${path}`;
    a.textContent = label; a.target = '_blank'; a.rel = 'noopener'; parent.append(a);
  }
  const u = data.unit_cell, g = data.full_grid;
  const hero = section('What I measured', 'I ran 85 Y-junction trials. For the larger grid, I checked the last visible frame of each video. Those frames show groups of balls, but they do not give an exact retained count.');
  const cards = document.createElement('div'); cards.className = 'results-metrics';
  for (const [value, label] of [
    [String(u.trials), 'Y-junction trials'],
    [`${(u.branch_a_share_mean*100).toFixed(1)}%`, 'Branch A baseline share · n=25'],
    [`${u.queue_slope_balls_per_mm.toFixed(3)}`, 'Stored balls per mm · 60 gated trials'],
    [String(g.logged_unique_trials), 'Unique logged full-grid trials']
  ]) {
    const card = document.createElement('div'); card.className = 'results-metric';
    const strong = document.createElement('strong'); strong.textContent = value;
    const small = document.createElement('span'); small.textContent = label;
    card.append(strong, small); cards.append(card);
  }
  hero.append(cards);
  const finding = document.createElement('p'); finding.className = 'research-copy';
  const audit = data.end_frame_audit;
  finding.textContent = `I checked the final visible frames one trial at a time. All ${g.logged_baseline_trials} no-magnet runs cleared. Of the magnet runs with a settled ending, ${audit.settled_magnet_visible_group} kept a visible group of balls and ${audit.settled_magnet_clear} cleared. Another ${audit.magnet_incomplete_endings} videos ended too early to classify. In ${audit.dense_groups_at_least_20_visible} settled magnet runs, I could see at least 20 balls still in the grid. Every full-grid run used 160 balls, a 25° tilt and 3 seconds of feeding. “At least 20” is a visible lower bound, not an exact retained count.`;
  hero.append(finding);
  if (audit.exploratory_fisher_one_sided_p_settled != null) {
    const retention = document.createElement('p'); retention.className = 'research-copy';
    retention.textContent = `A retained group appeared in ${audit.settled_magnet_visible_group}/${audit.settled_magnet_visible_group + audit.settled_magnet_clear} settled magnet runs, compared with 0/${audit.settled_baseline_clear} no-magnet runs. An exploratory one-sided Fisher test gives p=${audit.exploratory_fisher_one_sided_p_settled.toFixed(4)}. That is a pattern in these recordings. I did not randomize the targets, so it does not by itself prove the magnet caused the difference.`;
    hero.append(retention);
  }
  if (data.corridor_target_comparison) {
    const c = data.corridor_target_comparison;
    const target = document.createElement('p'); target.className = 'research-copy';
    target.textContent = `C6 kept a visible group in ${c.c6_visible_group}/${c.c6_settled} settled runs; C7 did so in ${c.c7_visible_group}/${c.c7_settled}. They have the same simple edge-betweenness score, which made this difference interesting to me. The groups are small and the two-sided Fisher p-value is ${c.fisher_two_sided_p.toFixed(3)}, so I treat it as a question for more trials. Six later C7 tables record crossings but have no end-state video labels.`;
    hero.append(target);
  }
  if (data.c7_crossing_comparison) {
    const c7 = data.c7_crossing_comparison;
    const comparison = document.createElement('p'); comparison.className = 'research-copy';
    comparison.textContent = `I compared ${c7.total_c7_n} C7 magnet-on crossing tables with ${c7.no_magnet_n} no-magnet tables. C1 took ${(c7.combined_c7_mean*100).toFixed(1)}% of the recorded C1+C7 crossings with the magnet, versus ${(c7.no_magnet_mean*100).toFixed(1)}% without it. The difference is ${c7.difference_percentage_points >= 0 ? '+' : ''}${c7.difference_percentage_points.toFixed(1)} percentage points (two-sided permutation p=${c7.permutation_p_two_sided.toFixed(3)}). I cannot claim a repeatable routing shift from this comparison. Six C7 tables have no matching videos, so I cannot classify their endings.`;
    hero.append(comparison);
  }
  if (data.c9_clear_case) {
    const c9 = data.c9_clear_case;
    const context = document.createElement('p'); context.className = 'research-copy';
    context.textContent = `C9 carried less traffic than C1 and C7 in all ${c9.no_magnet_trials} no-magnet runs. Their median recorded crossings were ${c9.no_magnet_c9_median_crossings}, ${c9.no_magnet_c1_median_crossings} and ${c9.no_magnet_c7_median_crossings}, respectively. The one C9 magnet-on run had ${c9.recorded_crossings.C9} C9 crossings and cleared. Low local traffic might matter, but one targeted run is not enough to find a clog threshold.`;
    hero.append(context);
  }

  const figures = section('Graphs from the trials', 'Start with the full-grid endings. Open a graph to see its axes and notes.');
  const grid = document.createElement('div'); grid.className = 'results-figures';
  for (const figure of data.figures) {
    const card = document.createElement('figure'); card.className = 'results-figure';
    const anchor = document.createElement('a'); anchor.href = `/results/${figure.file}`; anchor.target = '_blank';
    const img = document.createElement('img'); img.src = anchor.href; img.alt = figure.title; img.loading = 'lazy';
    anchor.append(img);
    const caption = document.createElement('figcaption');
    const bold = document.createElement('strong'); bold.textContent = figure.title;
    const detail = document.createElement('span'); detail.textContent = figure.caption;
    caption.append(bold, detail); card.append(anchor, caption); grid.append(card);
  }
  figures.append(grid);

  const processed = section('Five example trials', 'These are processed recordings from the full grid. The crossing values count detected events; the captions describe what I saw at the end.');
  const processedGrid = document.createElement('div'); processedGrid.className = 'results-evidence';
  for (const item of (data.processed_trial_clips || [])) {
    const card = document.createElement('figure'); card.className = 'results-evidence-card';
    const source = `/results/${item.file.split('/').map(encodeURIComponent).join('/')}`;
    const player = document.createElement('video');
    player.src = source; player.controls = true; player.preload = 'metadata'; player.playsInline = true;
    const caption = document.createElement('figcaption');
    const stage = document.createElement('small'); stage.textContent = item.stage;
    const title = document.createElement('strong'); title.textContent = item.title;
    const detail = document.createElement('span'); detail.textContent = item.caption;
    const open = document.createElement('a'); open.className = 'video-link'; open.href = source;
    open.target = '_blank'; open.rel = 'noopener'; open.textContent = 'Open clip';
    caption.append(stage, title, detail, open); card.append(player, caption); processedGrid.append(card);
  }
  processed.append(processedGrid);

  const evidence = section('Visual evidence', data.visual_evidence_note);
  const findings = document.createElement('ul'); findings.className = 'results-limits';
  for (const finding of (data.visual_findings || [])) {
    const item = document.createElement('li'); item.textContent = finding; findings.append(item);
  }
  evidence.append(findings);
  const evidenceGrid = document.createElement('div'); evidenceGrid.className = 'results-evidence';
  for (const item of (data.visual_evidence || [])) {
    const card = document.createElement('figure'); card.className = 'results-evidence-card';
    const source = `/results/${item.file.split('/').map(encodeURIComponent).join('/')}`;
    if (item.kind === 'video') {
      const player = document.createElement('video');
      player.src = source; player.controls = true; player.preload = 'metadata'; player.playsInline = true;
      card.append(player);
    } else {
      const anchor = document.createElement('a'); anchor.href = source; anchor.target = '_blank'; anchor.rel = 'noopener';
      const img = document.createElement('img'); img.src = source; img.alt = item.title; img.loading = 'lazy';
      anchor.append(img); card.append(anchor);
    }
    const caption = document.createElement('figcaption');
    const stage = document.createElement('small'); stage.textContent = item.stage;
    const title = document.createElement('strong'); title.textContent = item.title;
    const detail = document.createElement('span'); detail.textContent = item.caption;
    caption.append(stage, title, detail); card.append(caption); evidenceGrid.append(card);
  }
  evidence.append(evidenceGrid);

  const visual = section('Two C7 endings side by side', 'One trial cleared and one kept a group of balls. The full videos are in Video analysis.');
  const visualLinks = document.createElement('div'); visualLinks.className = 'video-links';
  link(visualLinks, 'C7 clear end frame', 'c7_clear_end_frame.png');
  link(visualLinks, 'C7 retained end frame', 'c7_retained_end_frame.png');
  link(visualLinks, 'Numbered corridor map', 'network_corridor_map.jpg');
  for (const [label, file] of [
    ['Original split figure', 'fig1_baseline_split.png'],
    ['Original queue fit', 'fig2_queue_vs_gate.png'],
    ['Original redistribution figure', 'fig3_load_redistribution.png'],
    ['Original sensor-state figure', 'fig4_sensor_states.png'],
    ['Original baseline flux figure', 'fig5_baseline_flux.png'],
    ['Magnetic bench schematic', 'fig7_magnet_card.png']
  ]) link(visualLinks, label, `proposal_figures/${file}`);
  visual.append(visualLinks);

  const hypotheses = section('Questions I tested', 'Each row states the question, the comparison I made, and what the current data supports.');
  const scroller = document.createElement('div'); scroller.className = 'results-table-scroll';
  const table = document.createElement('table'); table.className = 'video-table';
  const head = document.createElement('tr');
  for (const title of ['ID', 'Question', 'Null (H₀)', 'Alternative (H₁)', 'Test direction / method', 'Current result']) {
    const cell = document.createElement('th'); cell.textContent = title; head.append(cell);
  }
  table.append(head);
  for (const row of data.hypotheses) {
    const tr = document.createElement('tr');
    for (const value of [row.id, row.question, row.null, row.alternative, row.test, row.status]) {
      const cell = document.createElement('td'); cell.textContent = value; tr.append(cell);
    }
    table.append(tr);
  }
  scroller.append(table); hypotheses.append(scroller);

  const limits = section('Limits and original data', 'These points matter when explaining what the results do and do not show.');
  const list = document.createElement('ul'); list.className = 'results-limits';
  for (const item of data.limitations) { const li = document.createElement('li'); li.textContent = item; list.append(li); }
  limits.append(list);
  const downloads = document.createElement('div'); downloads.className = 'video-links';
  link(downloads, 'Read the results guide', 'README.md');
  link(downloads, 'Unit-cell trial rows · JSON', 'unit_cell_trials.json');
  link(downloads, 'All full-grid trial records · JSON', 'full_grid_trials.json');
  link(downloads, 'Full-grid trial table · CSV', 'source_tables/current_trials.csv');
  link(downloads, 'Full-grid corridor table · CSV', 'source_tables/current_corridors.csv');
  link(downloads, 'Early full-grid trial table · CSV', 'source_tables/early_trials.csv');
  link(downloads, 'Early IRIS metrics · CSV', 'source_tables/early_iris_metrics.csv');
  link(downloads, 'Manual end-frame audit · CSV', 'end_frame_visual_audit.csv');
  if (data.c7_crossing_comparison) {
    link(downloads, 'C7 versus no-magnet crossing comparison · CSV', data.c7_crossing_comparison.csv_file);
    link(downloads, 'Six manually supervised C7 source tables · CSV', 'source_tables/manually_supervised_6_trials.csv');
  }
  limits.append(downloads);
}

async function refreshPorts() {
  const select = $('#port-select');
  const selected = select.value;
  try {
    const data = await getJson('/api/ports');
    select.replaceChildren();
    if (!data.ports.length) {
      const option = new Option('No COM ports detected', '');
      select.add(option);
    } else {
      select.add(new Option('Select motion COM port', ''));
      for (const port of data.ports) {
        select.add(new Option(`${port.device} · ${port.description}`, port.device));
      }
      if (data.ports.some(port => port.device === selected)) select.value = selected;
    }
  } catch (error) { toast(error.message, true); }
}

function formatAngle(value) {
  return Number.isFinite(value) ? `${value >= 0 ? '+' : ''}${Number(value).toFixed(1)}°` : '—';
}

function renderEvents(events) {
  const list = $('#event-list');
  list.replaceChildren();
  if (!events.length) {
    const empty = document.createElement('div');
    empty.className = 'empty-log';
    empty.textContent = 'Connect to the ATmega1284P motion board to begin.';
    list.append(empty);
    return;
  }
  for (const entry of [...events].reverse().slice(0, 8)) {
    const row = document.createElement('div');
    row.className = `event ${entry.level || ''}`;
    const time = document.createElement('time');
    time.textContent = entry.time;
    const dot = document.createElement('i');
    const description = document.createElement('span');
    description.textContent = entry.text;
    row.append(time, dot, description);
    list.append(row);
  }
}

function render(data) {
  latest = data;
  const board = data.board || {};
  const connected = data.connected;
  const ready = data.ready;
  const zero = ready && board.zero;
  const moving = ready && board.moving;
  const trialActive = ['tilting', 'settling', 'armed', 'flowing'].includes(board.trial_phase);
  $('#link-dot').classList.toggle('on', ready);
  $('#link-state').textContent = !connected ? 'DISCONNECTED' : ready ? `${data.port} ONLINE` : 'CONNECTING';
  $('#zero-state').textContent = zero ? 'ZERO SET' : 'ZERO UNKNOWN';
  $('#motion-pill').textContent = moving ? 'MOVING' : 'IDLE';
  $('#motion-pill').classList.toggle('moving', moving);
  $('#angle-main').textContent = formatAngle(ready ? board.angle : null);
  $('#current-angle').textContent = formatAngle(ready ? board.angle : null);
  $('#target-angle').textContent = formatAngle(ready ? board.target : null);
  $('#speed-overview').textContent = ready ? `${board.speed}%` : '—';
  $('#reference-overview').textContent = zero ? 'HORIZONTAL' : 'UNSET';
  $('#cal-offset').textContent = formatAngle(ready ? board.cal_offset : null);
  $('#gate-mini-title').textContent = ready ? `Gate ${board.gate}` : 'Gate unknown';
  $('#gate-toggle').textContent = !ready ? 'TOGGLE GATE' : board.gate === 'open' ? 'CLOSE GATE' : 'OPEN GATE';
  $('#gate-state').textContent = ready ? String(board.gate).toUpperCase() : '—';
  $('#gate-angle').textContent = ready ? `${board.gate_angle}°` : '—';
  $('#servo-output').textContent = ready ? String(board.servo_output || '—').toUpperCase() : '—';
  $('#magnet-state').textContent = ready ? String(board.magnet || 'UNKNOWN').toUpperCase() : 'OFFLINE';
  $('#magnet-toggle').textContent = ready && board.magnet === 'on' ? 'TURN OFF' : 'TURN ON';
  $('#feed-button').textContent = quickFeedActive ? 'STOP FEED' : quickFeedTaskRunning ? 'STOPPING…' : 'PULSE FEED';
  $('#feed-range-summary').textContent = `Pulse ${$('#feed-low-angle').value}°–${$('#feed-high-angle').value}° until stopped`;
  if (ready && !gateSliderEditing) {
    $('#gate-slider').value = board.gate_angle;
    $('#gate-slider-value').textContent = `${board.gate_angle}°`;
  }
  $('#gate-symbol').classList.toggle('open', ready && board.gate === 'open');
  $('#gate-blade').classList.toggle('open', ready && board.gate === 'open');
  $('#tilt-rig').style.transform = `rotate(${zero ? board.angle : 0}deg)`;
  $('#cal-rig').style.transform = `rotate(${ready && !zero ? Math.max(-25, Math.min(25, board.cal_offset || 0)) : 0}deg)`;
  $('#connect-button').disabled = connected || !$('#port-select').value;
  if (connected && data.port) $('#port-select').value = data.port;
  $('#disconnect-button').disabled = !connected;
  $('#port-select').disabled = connected;
  if (ready && !speedDirty) {
    $('#speed-slider').value = board.speed;
    $('#speed-value').textContent = `${board.speed}%`;
  }
  for (const button of $$('[data-requires]')) {
    const condition = button.dataset.requires;
    button.disabled = condition === 'ready' ? !ready
      : condition === 'zero' ? !zero
      : condition === 'cal' ? !ready || zero
      : condition === 'cal-still' ? !ready || zero || moving
      : true;
    if (trialActive && button.dataset.action !== 'stop' && button.dataset.action !== 'magnet_off') button.disabled = true;
  }
  $('#feed-button').disabled = !ready || !!board.feed_active || trialActive || quickFeedTaskRunning && !quickFeedActive;
  $('#gate-toggle').disabled = !ready || !!board.feed_active || trialActive || quickFeedTaskRunning;
  $('#gate-slider').disabled = !ready || !!board.feed_active || trialActive || quickFeedTaskRunning;
  $('#feed-low-angle').disabled = quickFeedTaskRunning || trialActive;
  $('#feed-high-angle').disabled = quickFeedTaskRunning || trialActive;
  $('#trial-feed-low-angle').disabled = quickFeedTaskRunning || trialActive;
  $('#trial-feed-high-angle').disabled = quickFeedTaskRunning || trialActive;
  $('#save-feed-angles').disabled = quickFeedTaskRunning || trialActive;
  $('#magnet-on').disabled = !ready || trialActive;
  $('#magnet-off').disabled = !ready;
  $('#move-button').disabled = !zero || trialActive;
  $('#apply-speed').disabled = !ready || trialActive;
  $('#disconnect-button').disabled = !connected || trialActive || quickFeedTaskRunning;
  renderTrial(data);
  renderEvents(data.events || []);
  $('#activity-time').textContent = new Date().toLocaleTimeString();
}

let polling = false;
async function refreshStatus() {
  if (polling) return;
  polling = true;
  try { render(await getJson('/api/status')); }
  catch (error) { $('#link-state').textContent = 'APP OFFLINE'; }
  finally { polling = false; }
}

$$('[data-view]').forEach(button => button.addEventListener('click', () => selectView(button.dataset.view)));
$$('[data-action]').forEach(button => button.addEventListener('click', () => {
  if (button.dataset.action === 'gate_feed') {
    quickFeed();
    return;
  }
  if (button.dataset.action === 'gate_toggle') {
    action(latest.board?.gate === 'open' ? 'gate_close' : 'gate_open');
    return;
  }
  if (button.dataset.action === 'magnet_toggle') {
    if (latest.board?.magnet === 'on') action('magnet_off');
    else action('magnet_on');
    return;
  }
  const value = button.dataset.value === undefined ? undefined : Number(button.dataset.value);
  action(button.dataset.action, value);
}));
$('#refresh-ports').addEventListener('click', refreshPorts);
$('#port-select').addEventListener('change', () => { $('#connect-button').disabled = !$('#port-select').value; });
$('#connect-button').addEventListener('click', async () => {
  try { await postJson('/api/connect', { port: $('#port-select').value }); toast('Connected. Waiting for controller status…'); await refreshStatus(); }
  catch (error) { toast(error.message, true); }
});
$('#disconnect-button').addEventListener('click', async () => {
  try { await postJson('/api/disconnect', {}); await refreshStatus(); }
  catch (error) { toast(error.message, true); }
});

const angleInput = $('#angle-input');
const angleSlider = $('#angle-slider');
angleInput.addEventListener('input', () => {
  const angle = Number(angleInput.value);
  if (Number.isFinite(angle)) angleSlider.value = Math.max(-40, Math.min(40, angle));
});
angleSlider.addEventListener('input', () => { angleInput.value = angleSlider.value; });
$('#move-button').addEventListener('click', () => {
  const angle = Number(angleInput.value);
  if (!Number.isFinite(angle) || angle < -40 || angle > 40 || angleInput.value === '') {
    toast('Enter an angle from −40° to +40°', true); return;
  }
  action('move', angle);
});
$('#speed-slider').addEventListener('input', () => {
  speedDirty = true;
  $('#speed-value').textContent = `${$('#speed-slider').value}%`;
});
$('#apply-speed').addEventListener('click', () => action('speed', Number($('#speed-slider').value)));
$('#magnet-on').addEventListener('click', () => action('magnet_on'));
$('#magnet-off').addEventListener('click', () => action('magnet_off'));
$('#gate-slider').addEventListener('input', event => {
  gateSliderEditing = true;
  $('#gate-slider-value').textContent = `${event.target.value}°`;
});
$('#gate-slider').addEventListener('change', async event => {
  await action('gate_angle', Number(event.target.value));
  gateSliderEditing = false;
  await refreshStatus();
});
for (const id of ['feed-low-angle', 'feed-high-angle', 'trial-feed-low-angle', 'trial-feed-high-angle']) {
  $(`#${id}`).addEventListener('input', () => { feedAnglesDirty = true; render(latest); });
}
$('#save-feed-angles').addEventListener('click', async () => {
  try { await saveFeedAngles(); toast('Quick Action and automated trial feed angles saved.'); }
  catch (error) { toast(error.message, true); }
});

let selectedCorridor = null;
let trialSubmitting = false;
let phoneReady = false;
let phoneShutterReady = false;
let phoneCaptureActive = false;
function trialMagnetMode() { return document.querySelector('input[name="trial-magnet"]:checked')?.value; }
function renderTrial(data) {
  const board = data.board || {};
  const trial = data.trial;
  if (trial?.state === 'complete' && renderTrial.lastCompletedId !== trial.id) {
    renderTrial.lastCompletedId = trial.id;
    $('#trial-loaded').checked = false;
  }
  const phase = board.trial_phase || 'idle';
  const active = ['tilting', 'settling', 'armed', 'flowing'].includes(phase);
  const magnetMode = trialMagnetMode();
  $('#trial-map-wrap').hidden = magnetMode !== 'yes';
  $('#trial-zero-status').textContent = !data.ready ? 'Board status unavailable' :
    board.trial_protocol !== 4 ? 'Upload the updated automated-trial firmware' :
    !board.zero ? 'Horizontal zero is not set' : board.moving ? 'Waiting for motion to stop' :
    'Board reference set · stationary · ready';
  $('#trial-zero-status').classList.toggle('ok', !!(data.ready && board.trial_protocol === 4 && board.zero && !board.moving));
  const count = Number($('#trial-count').value);
  const countValid = /^\d+$/.test($('#trial-count').value) && count >= 1 && count <= 1000000;
  const setup = data.ready && board.trial_protocol === 4 && board.zero && !board.moving && !board.feed_active && !quickFeedTaskRunning &&
    $('#trial-horizontal').checked && $('#trial-loaded').checked && countValid && !!magnetMode &&
    (magnetMode === 'no' || (selectedCorridor && $('#trial-magnet-attached').checked));
  $('#trial-start').disabled = !setup || active || trialSubmitting || phoneCaptureActive;
  $('#phone-auto-trial').disabled = !setup || !phoneReady || !phoneShutterReady || phoneCaptureActive || active || trialSubmitting;
  $('#trial-stop').disabled = !data.ready || !active;
  $('#trial-home-after').disabled = !data.ready || !board.zero || active || board.moving || trialSubmitting || phoneCaptureActive;
  const refillReady = data.ready && board.zero && !board.moving && Math.abs(board.angle || 0) < 0.5 && board.gate === 'closed' && board.magnet === 'off';
  $('#trial-refill-status').textContent = phoneCaptureActive ? 'Recording or transfer in progress. Keep the chassis stationary until the video is saved.' :
    refillReady ? 'At horizontal · gate closed · magnet off. Refill the feeder for the next trial.' :
    active ? 'Trial in progress. Do not refill.' :
    trial?.state === 'complete' ? 'Trial complete. Return to 0° before refilling.' :
    'Set horizontal zero before refilling.';
  $('#trial-refill-status').classList.toggle('ok', refillReady && !phoneCaptureActive);
  $$('#trials input, #trials select, #trials .trial-map button').forEach(el => { el.disabled = active || trialSubmitting; });
  const canConfirmFeeder = trial?.state === 'complete' && !!trial.video_file && !trial.feeder_empty_verified;
  $('#trial-confirm-feeder').disabled = !canConfirmFeeder || !$('#trial-feeder-empty').checked || trialSubmitting;
  $('#trial-feeder-empty').disabled = !canConfirmFeeder;
  if (trial?.feeder_empty_verified) $('#trial-feeder-status').textContent = 'Feeder empty confirmed. Outlet estimate will use the entered batch size and retained count.';
  if (trial) $('#trial-id').textContent = `TRIAL ID ${trial.id} · ${trial.loaded_balls} ${trial.count_type} beads`;
  const copy = {
    tilting: ['Tilting to +25°', 'Gate closed. Waiting for the commanded motor position.'],
    settling: ['Settling at +25°', 'The board is waiting 1 second before release.'],
    armed: ['Ready for release', 'Gate closed. Starting the camera, then releasing after 0.5 seconds.'],
    flowing: ['Release and flow in progress', `Gate pulsing ${trial?.feed_sequence?.angles_deg?.[0] ?? board.trial_feed_low}°–${trial?.feed_sequence?.angles_deg?.[1] ?? board.trial_feed_high}° for 3 seconds. ${trial?.magnet ? `Electromagnet ON at corridor C${trial.corridor}.` : 'No electromagnet selected.'}`],
    complete: ['Trial Completed', 'Electromagnet off. Gate commanded closed.'],
    aborted: ['Trial stopped', 'Gate commanded closed. Electromagnet off.']
  };
  const effective = trial?.state === 'running' || trial?.state === 'complete' || trial?.state === 'aborted' ? phase : 'idle';
  const [headline, description] = copy[effective] || ['Ready for setup', 'Complete the checks and start your recording before launching the trial.'];
  $('#trial-headline').textContent = headline;
  $('#trial-description').textContent = description;
  const trialAngles = trial?.feed_sequence?.angles_deg || [$('#trial-feed-low-angle').value, $('#trial-feed-high-angle').value];
  $('#trial-feed-phase').textContent = `Pulse gate ${trialAngles[0]}°–${trialAngles[1]}° for 3 seconds`;
  $('#trial-countdown').textContent = ['settling', 'flowing'].includes(effective) ? `${(Math.max(0, board.trial_remaining_ms || 0) / 1000).toFixed(1)} s remaining` : '—';
  const order = ['tilting', 'settling', 'armed', 'flowing', 'complete'];
  const current = order.indexOf(effective);
  $$('.trial-phases li').forEach(item => {
    const index = order.indexOf(item.dataset.phase);
    item.classList.toggle('current', index === current);
    item.classList.toggle('done', index >= 0 && current > index);
  });
}

$$('input[name="trial-magnet"]').forEach(input => input.addEventListener('change', () => renderTrial(latest)));
$$('.trial-map button').forEach(button => button.addEventListener('click', () => {
  selectedCorridor = Number(button.dataset.corridor);
  $$('.trial-map button').forEach(item => item.classList.toggle('selected', item === button));
  $('#trial-corridor-label').textContent = `Electromagnet at corridor C${selectedCorridor}`;
  renderTrial(latest);
}));
$$('#trials input, #trials select').forEach(input => input.addEventListener('input', () => renderTrial(latest)));
$('#trial-start').addEventListener('click', async () => {
  trialSubmitting = true; renderTrial(latest);
  try {
    if (feedAnglesDirty) await saveFeedAngles();
    const result = await postJson('/api/trial/start', trialPayload());
    toast(`Trial ${result.trial.id} started`);
    await refreshStatus();
  } catch (error) { toast(error.message, true); }
  finally { trialSubmitting = false; renderTrial(latest); }
});
$('#trial-stop').addEventListener('click', () => action('stop'));
$('#trial-home-after').addEventListener('click', () => action('home'));
$('#trial-confirm-feeder').addEventListener('click', async () => {
  const trialId = latest.trial?.id;
  if (!trialId) return;
  trialSubmitting = true; renderTrial(latest);
  try {
    const result = await postJson('/api/trial/confirm_feeder_empty', { trial_id: trialId, feeder_empty: true });
    $('#trial-feeder-status').textContent = result.analysis?.message || 'Confirmation saved.';
    toast('Feeder confirmation saved; CV result will refresh.');
    await refreshStatus();
  } catch (error) { toast(error.message, true); }
  finally { trialSubmitting = false; renderTrial(latest); }
});

function trialPayload() {
  const magnet = trialMagnetMode() === 'yes';
  return {
    horizontal_checked: $('#trial-horizontal').checked,
    beads_loaded: $('#trial-loaded').checked,
    loaded_balls: Number($('#trial-count').value),
    count_type: $('#trial-count-type').value,
    magnet, corridor: magnet ? selectedCorridor : null,
    magnet_attached: magnet && $('#trial-magnet-attached').checked
  };
}

async function refreshPhone() {
  try {
    const data = await getJson('/api/phone/status');
    phoneReady = !!data.device.ready;
    phoneShutterReady = !!data.device.shutter;
    if (!$('#phone-save-folder').dataset.loaded && data.device.save_dir) {
      $('#phone-save-folder').value = data.device.save_dir;
      $('#phone-save-folder').dataset.loaded = 'true';
    }
    const job = data.job || {};
    phoneCaptureActive = ['starting', 'tilting', 'recording', 'saving', 'transferred'].includes(job.state);
    $('#phone-status').textContent = `${data.device.message} ${job.state !== 'idle' ? `· ${job.message}` : ''}`;
    $('#phone-status').classList.toggle('failed', job.state === 'error');
    $('#phone-status').classList.toggle('busy', ['starting', 'tilting', 'recording', 'saving', 'transferred'].includes(job.state));
    $('#phone-shutter').textContent = phoneShutterReady ?
      `Shutter selected at ${data.device.shutter.x}, ${data.device.shutter.y}` : 'Shutter not selected';
    renderTrial(latest);
    if (job.state === 'complete' && job.video_file && !refreshPhone.lastVideo) {
      refreshPhone.lastVideo = job.video_file;
      toast('Phone video saved. CV analysis started.');
      refreshVideoLibrary().catch(() => {});
    }
    if (job.state !== 'complete') refreshPhone.lastVideo = '';
  } catch (error) {
    phoneReady = false;
    $('#phone-status').textContent = `Phone service unavailable: ${error.message}`;
  }
}

$('#phone-save-folder-button').addEventListener('click', async () => {
  try {
    const result = await postJson('/api/phone/save_folder', { save_dir: $('#phone-save-folder').value.trim() });
    $('#phone-save-folder').value = result.save_dir;
    toast(`Recordings will save to ${result.save_dir}`);
  } catch (error) { toast(error.message, true); }
});

$('#phone-refresh-screen').addEventListener('click', async () => {
  try {
    const response = await fetch(`/api/phone/screenshot?t=${Date.now()}`, { cache: 'no-store' });
    if (!response.ok) throw new Error('Connect and authorize the phone first');
    const blob = await response.blob();
    const img = $('#phone-screen');
    if (img.dataset.objectUrl) URL.revokeObjectURL(img.dataset.objectUrl);
    img.dataset.objectUrl = URL.createObjectURL(blob);
    img.src = img.dataset.objectUrl;
    img.hidden = false;
    toast('Click the red video shutter in the phone image once.');
  } catch (error) { toast(error.message, true); }
});

$('#phone-screen').addEventListener('click', async event => {
  const img = event.currentTarget;
  const box = img.getBoundingClientRect();
  const x = Math.round((event.clientX - box.left) * img.naturalWidth / box.width);
  const y = Math.round((event.clientY - box.top) * img.naturalHeight / box.height);
  try {
    await postJson('/api/phone/calibrate', { x, y, width: img.naturalWidth, height: img.naturalHeight });
    toast(`Shutter position saved: ${x}, ${y}`);
    await refreshPhone();
  } catch (error) { toast(error.message, true); }
});

$('#phone-auto-trial').addEventListener('click', async () => {
  trialSubmitting = true; renderTrial(latest);
  try {
    if (feedAnglesDirty) await saveFeedAngles();
    $('#trial-feeder-empty').checked = false;
    $('#trial-feeder-status').textContent = 'After the trial and video transfer, confirm the feeder emptied.';
    await postJson('/api/phone/start_trial', trialPayload());
    toast('Phone recording and automated trial starting.');
    await refreshPhone();
  } catch (error) { toast(error.message, true); }
  finally { trialSubmitting = false; renderTrial(latest); }
});

let videoUploading = false;
let lastVideoState = '';
let selectedVideoTrial = '';
function addVideoLink(parent, label, url) {
  if (!url) return;
  const link = document.createElement('a');
  link.href = url;
  link.target = '_blank';
  link.rel = 'noopener';
  link.textContent = label;
  link.className = 'video-link';
  parent.append(link);
}

function renderVideo(data) {
  const state = videoUploading ? 'uploading' : data.state;
  $('#video-file').disabled = state === 'uploading' || state === 'running';
  $('#video-status').textContent = data.message || 'Ready for a video.';
  $('#video-status').classList.toggle('busy', state === 'uploading' || state === 'running');
  $('#video-status').classList.toggle('failed', state === 'error');
  if (state !== 'complete' || !data.result) {
    if (lastVideoState !== state) $('#video-results').hidden = true;
    lastVideoState = state;
    return;
  }
  if (lastVideoState === 'complete' && $('#video-results').dataset.trial === data.result.trial.trial) return;
  lastVideoState = state;
  const { trial, corridors, files } = data.result;
  // Older results have only overlay.mp4; use the browser copy beside it.
  const reviewVideo = files.review_video || files.overlay?.replace(/\/overlay\.mp4$/, '/overlay_browser.mp4');
  const root = $('#video-results');
  root.replaceChildren(); root.hidden = false; root.dataset.trial = trial.trial;
  const heading = document.createElement('h3'); heading.textContent = trial.display_name || trial.trial; root.append(heading);
  const cards = document.createElement('div'); cards.className = 'video-cards';
  const metrics = [
    ['Loaded', trial.loaded_balls == null ? 'Unknown' : `${trial.loaded_balls}${trial.loaded_balls_verified ? ' counted' : ' estimated'}`],
    ['Magnet', trial.magnet_used === true ? `ON${trial.target_corridor ? ` · ${trial.target_corridor}` : ''}` : trial.magnet_used === false ? 'OFF' : 'Unverified'],
    ['Retained circle candidates', trial.retained_candidates == null ? 'Unavailable' : String(trial.retained_candidates)],
    ['Clog location', trial.dominant_retained_corridor || 'No retained cluster'],
    ['Accumulation onset', trial.accumulation_onset_s == null ? 'Unavailable' : `${trial.accumulation_onset_s} s`],
    ['Outlet quiet tail', `${trial.outlet_quiet_tail_s} s`]
  ];
  for (const [label, value] of metrics) {
    const card = document.createElement('div'); card.className = 'video-card';
    const small = document.createElement('span'); small.textContent = label;
    const strong = document.createElement('strong'); strong.textContent = value;
    card.append(small, strong); cards.append(card);
  }
  root.append(cards);
  const note = document.createElement('p'); note.className = 'video-help';
  note.textContent = 'Retained circles are image candidates, not a verified bead count. Corridor activity measures visible motion, not individual ball flux.';
  root.append(note);
  if (reviewVideo) {
    const reviewHeading = document.createElement('h3'); reviewHeading.textContent = 'Final review video'; root.append(reviewHeading);
    const player = document.createElement('video');
    player.className = 'video-player'; player.controls = true; player.playsInline = true;
    player.preload = 'metadata'; player.src = reviewVideo;
    root.append(player);
  }
  const links = document.createElement('div'); links.className = 'video-links';
  addVideoLink(links, 'Open review video', reviewVideo);
  for (const [label, key] of [['Download original overlay', 'overlay'], ['End-state circle review', 'end_circle_candidates'], ['End-state component review', 'end_candidates'], ['Activity heatmap', 'heatmap'], ['Trial JSON', 'trial_json'], ['Corridor CSV', 'trial_csv'], ['Frame CSV', 'frames_csv'], ['Time-series CSV', 'timeseries_csv'], ['All trials CSV', 'trials_csv'], ['IRIS metrics CSV', 'iris_metrics'], ['Clog growth chart', 'clog_growth'], ['Research report', 'report']]) addVideoLink(links, label, files[key]);
  root.append(links);
  if (files.heatmap) {
    const img = document.createElement('img'); img.className = 'video-plot'; img.src = files.heatmap; img.alt = 'Corridor activity heatmap'; root.append(img);
  }
  const title = document.createElement('h3'); title.textContent = 'Corridor activity'; root.append(title);
  const table = document.createElement('table'); table.className = 'video-table';
  const header = document.createElement('tr');
  for (const name of ['Corridor', 'First active (s)', 'Last active (s)', 'Relative motion', 'Retained candidates']) { const th = document.createElement('th'); th.textContent = name; header.append(th); }
  table.append(header);
  for (const corridor of corridors) {
    const row = document.createElement('tr');
    for (const value of [corridor.segment, corridor.first_visible_activity_s, corridor.last_visible_activity_s, corridor.integrated_motion_fraction_s, corridor.retained_candidates ?? '—']) {
      const cell = document.createElement('td'); cell.textContent = value === '' ? '—' : value; row.append(cell);
    }
    table.append(row);
  }
  root.append(table);
}

async function refreshVideo() {
  try {
    if (selectedVideoTrial) {
      const saved = await getJson(`/api/cv/result?trial=${encodeURIComponent(selectedVideoTrial)}`);
      renderVideo({ state: 'complete', message: `Saved analysis: ${selectedVideoTrial}`, result: saved.result });
    } else renderVideo(await getJson('/api/cv/status'));
  }
  catch (error) { $('#video-status').textContent = `Video service unavailable: ${error.message}`; }
}

async function refreshVideoLibrary() {
  const select = $('#video-library-select');
  const previous = selectedVideoTrial || select.value;
  const corridor = $('#video-corridor-filter').value;
  const data = await getJson('/api/cv/trials');
  select.replaceChildren(new Option('Latest analysis', ''));
  const groups = new Map();
  for (const item of data.trials) {
    if (corridor && item.group !== corridor && item.group !== 'C00_No_Magnet') continue;
    const state = item.retained_candidates == null ? 'count unavailable' :
      item.retained_candidates ? `${item.retained_candidates} retained candidates` : 'clear network';
      const labels = {
        0: '01 · No magnet',
        2: '02 · Magnet on, clear network (all corridors)',
        3: '03 · Magnet on, retained cluster (by corridor and size)',
        4: '04 · Retained count unavailable',
        5: '05 · Magnet state unverified'
      };
      const label = labels[item.order] || 'Other trials';
    if (!groups.has(label)) {
      const group = document.createElement('optgroup'); group.label = label;
      select.add(group); groups.set(label, group);
    }
    groups.get(label).append(new Option(`${item.display_name} · ${state}`, item.id));
  }
  if ([...select.options].some(option => option.value === previous)) select.value = previous;
  $('#video-library-delete').disabled = !select.value.startsWith('processed_trials/');
}

$('#video-corridor-filter').addEventListener('change', () => {
  selectedVideoTrial = '';
  refreshVideoLibrary().catch(error => toast(error.message, true));
});

$('#video-library-open').addEventListener('click', async () => {
  selectedVideoTrial = $('#video-library-select').value;
  lastVideoState = '';
  await refreshVideo();
});

$('#video-library-select').addEventListener('change', event => {
  $('#video-library-delete').disabled = !event.target.value.startsWith('processed_trials/');
});

$('#video-library-delete').addEventListener('click', async () => {
  const id = $('#video-library-select').value;
  if (!id.startsWith('processed_trials/')) return;
  try {
    const preview = await postJson('/api/cv/delete_preview', { trial: id });
    const names = preview.files.join('\n');
    if (!window.confirm(`Move this trial and its local files to the Windows Recycle Bin?\n\n${names}\n\nShared comparison reports will be rebuilt from remaining trials.`)) return;
    $('#video-library-delete').disabled = true;
    const result = await postJson('/api/cv/delete', { trial: id });
    selectedVideoTrial = '';
    lastVideoState = '';
    $('#video-results').hidden = true;
    await refreshVideoLibrary();
    await refreshVideo();
    toast(`${result.moved.length} trial item(s) moved to Recycle Bin.`);
  } catch (error) {
    toast(error.message, true);
  } finally {
    $('#video-library-delete').disabled = !$('#video-library-select').value.startsWith('processed_trials/');
  }
});

$('#video-file').addEventListener('change', async event => {
  const file = event.target.files[0];
  if (!file) return;
  const raw = $('#video-sample-size').value.trim();
  if (raw && (!/^\d+$/.test(raw) || Number(raw) > 1000000)) {
    toast('Enter a whole-number sample size', true); event.target.value = ''; return;
  }
  if ($('#video-counted').checked && !raw) {
    toast('Enter the counted batch size first', true); event.target.value = ''; return;
  }
  videoUploading = true;
  selectedVideoTrial = '';
  renderVideo({ state: 'uploading', message: `Uploading ${file.name}…` });
  try {
    const response = await fetch('/api/cv/upload', { method: 'POST',
      headers: { 'Content-Type': 'application/octet-stream', 'X-File-Name': encodeURIComponent(file.name),
        'X-Loaded-Balls': raw, 'X-Loaded-Verified': String($('#video-counted').checked) }, body: file });
    const data = await response.json();
    if (!response.ok || !data.ok) throw new Error(data.error || 'Upload failed');
    toast('Video received. Analysis is running.');
  } catch (error) { toast(error.message, true); $('#video-status').textContent = error.message; }
  finally { videoUploading = false; event.target.value = ''; await refreshVideo(); await refreshVideoLibrary(); }
});

refreshPorts();
loadFeedAngles().catch(error => toast(error.message, true));
refreshStatus();
refreshVideo();
refreshPhone();
refreshVideoLibrary().catch(error => toast(error.message, true));
setInterval(refreshStatus, 350);
setInterval(refreshVideo, 1500);
setInterval(refreshPhone, 2000);
