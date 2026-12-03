/* IR screen displays reduced live traces; the backend records every received frame. */
(() => {
  let state = null, polling = false, lastTrialId = null;
  window.irRecording = false;
  const cells = [];
  const fmt = (v, digits=2) => Number.isFinite(v) ? v.toFixed(digits) : '—';
  const grid = $('#sensor-grid');
  for (let i=0;i<12;i++) {
    $('#trial-target').add(new Option(`Corridor ${i+1} / R${i+1}`, String(i+1)));
    const card = document.createElement('article');
    card.className = 'panel sensor-card';
    card.innerHTML = `<div class="sensor-heading"><b>R${i+1} <small>A${i}</small></b><span class="sensor-state">OFFLINE</span></div><div class="sensor-reading"><strong>—</strong><span>RAW ADC / 1023</span></div><svg viewBox="0 0 240 45" aria-label="Recent raw ADC signal"><path fill="none" stroke="currentColor" stroke-width="1.5"/></svg><div class="beam-meter"><i></i></div><div class="sensor-reference"></div><label class="direction-control">Signal direction<select aria-label="R${i+1} signal direction"><option value="auto">Auto</option><option value="fall">Falls with bead</option><option value="rise">Rises with bead</option></select></label><div class="sensor-quality"></div>`;
    card.querySelector('select').addEventListener('change', e=>call('/api/ir/direction',{channel:i+1,direction:e.target.value}));
    grid.append(card); cells.push(card);
  }
  async function refreshIRPorts() {
    const select = $('#ir-port'), previous=select.value;
    try {
      const data = await getJson('/api/ports');
      select.replaceChildren(new Option('Select Mega COM port',''));
      data.ports.forEach(p => select.add(new Option(`${p.device} · ${p.description}`,p.device)));
      if (data.ports.some(p => p.device===previous)) select.value=previous;
      else {
        const other=data.ports.find(p => /Mega/i.test(p.description));
        if(other) select.value=other.device;
      }
    } catch(e) { toast(e.message,true); }
  }
  async function call(path,payload={}) {
    try { const result=await postJson(path,payload); await poll(); return result; }
    catch(e) { toast(e.message,true); return null; }
  }
  function renderIR(s) {
    state=s; const active=!!s.trial; window.irRecording=active;
    $('#ir-link').textContent=s.ready ? `${s.port} ONLINE` : s.connected ? 'WAITING FOR DATA' : 'OFFLINE';
    if(s.connected && s.port) $('#ir-port').value=s.port;
    $('#ir-error').textContent=s.error || '';
    $('#ir-port').disabled=s.connected || active;
    $('#ir-connect').disabled=s.connected || active || !$('#ir-port').value;
    $('#ir-disconnect').disabled=!s.connected || active;
    $('#ir-stream-info').textContent=s.ready ? `${fmt(s.effective_received_hz,1)} SCANS/S · ${s.missing_frames} MISSING · ${s.crc_errors} CRC ERRORS` : 'WAITING FOR MEGA';
    $('#cal-ready').textContent=s.calibration_ready ? '12 / 12 BASELINES READY' : `${s.channels.filter(c=>c.quality.valid).length} / 12 BASELINES READY`;
    $('#ir-clear').disabled=!s.ready || !!s.capture || active;
    $('#capture-status').textContent=s.capture_message || 'Keep the corridors empty when connecting the Mega.';
    $('#capture-progress').value=s.capture?.progress || 0;
    s.channels.forEach((c,i)=>{
      const card=cells[i];
      card.querySelector('.sensor-reading strong').textContent=c.raw ?? '—';
      const labels={uncalibrated:'BASELINE INVALID',variable_signal:'VARIABLE SIGNAL',stable_occlusion_candidate:'STABLE OCCLUSION',beam_deviated:'BEAM DEVIATED',near_baseline:'NEAR BASELINE'};
      const status=!s.ready ? 'OFFLINE' : labels[c.signal_state] || 'UNKNOWN';
      card.querySelector('.sensor-state').textContent=status;
      card.classList.toggle('blocked',s.ready && c.blocked===true);
      card.classList.toggle('uncalibrated',!c.quality.valid);
      card.querySelector('.beam-meter i').style.width=`${Math.max(0,Math.min(1,c.level || 0))*100}%`;
      card.querySelector('.sensor-reference').textContent=`Baseline ${fmt(c.quality.baseline_adc,0)} · Enter ${fmt(c.quality.threshold_enter_adc,0)} · Noise ${fmt(c.quality.noise_adc,1)} ADC`;
      card.querySelector('select').value=c.calibration.direction || 'auto';
      card.querySelector('select').disabled=active || !!s.capture;
      card.querySelector('.sensor-quality').textContent=c.quality.valid ? `${c.quality.direction} (${c.quality.direction_source}) · last 1 s span ${fmt(c.recent_span_adc,0)} ADC · ${fmt(c.continuous_block_s,2)} s deviated` : c.quality.reason;
      const trace=s.history.slice(-125);
      card.querySelector('path').setAttribute('d',trace.map((p,n)=>`${n?'L':'M'}${(n*240/Math.max(1,trace.length-1)).toFixed(1)},${(43-p.raw[i]/1023*40).toFixed(1)}`).join(' '));
    });
    $('#recording-banner').hidden=!active;
    $('#recording-clock').textContent=`${fmt(s.trial?.elapsed_s,1)} s`;
    $('#recording-quality').textContent=active ? `${s.trial.samples} scans · ${s.trial.missing_frames} missing · ${s.trial.gaps} gaps` : '';
    $('#trial-fields').disabled=active;
    $('#trial-start').disabled=active || !s.ready || !s.calibration_ready || !s.clear_verified || !!s.capture;
    $('#trial-stop').disabled=!active;
    $$('[data-marker]').forEach(b=>b.disabled=!active);
    $('#trial-start-hint').textContent=active ? 'Recording to disk. Finish before changing chassis position. Automatic duration stops recording only.' : !s.ready ? 'Connect the Mega and wait for live data.' : !s.clear_verified ? 'Wait for the automatic empty-track baseline.' : !s.calibration_ready ? 'Check unstable/near-rail channels and set their signal direction.' : 'Ready. Validate bead passages and compare trials under the same lighting.';
    $('#trial-status').textContent=active ? 'RECORDING' : s.last_trial ? `${s.last_trial.status.toUpperCase()} / ${s.last_trial.reason}` : 'READY TO SET UP';
    $('#trial-frames').textContent=active ? `${s.trial.samples} SCANS / ${s.trial.missing_frames} MISSING` : 'NO RECORDING';
    const body=$('#trial-summary'); body.replaceChildren();
    if(active) s.trial.summary.forEach(r=>{
      const tr=document.createElement('tr');
      [`R${r.channel} / ${r.pin}`,r.blocked_fraction===null?'—':fmt(r.blocked_fraction*100),r.interruptions,
       fmt(r.interruptions_per_s),fmt(r.longest_observed_block_s,3),fmt(r.first_observed_block_s,3)].forEach(v=>{
        const td=document.createElement('td'); td.textContent=v; tr.append(td);
      }); body.append(tr);
    });
    else { const tr=document.createElement('tr'), td=document.createElement('td'); td.colSpan=6; td.textContent='Start a trial for live metrics. Completed measurements are in the saved reports below.'; tr.append(td); body.append(tr); }
    if(s.last_trial?.id!==lastTrialId) { lastTrialId=s.last_trial?.id; refreshTrials(); }
  }
  async function poll() {
    if(polling) return; polling=true;
    try { renderIR(await getJson('/api/ir/status')); }
    catch(e) { $('#ir-error').textContent='IR service unavailable. Restart the Python application after updating it.'; }
    finally { polling=false; }
  }
  async function refreshTrials() {
    try {
      const data=await getJson('/api/trials'), list=$('#saved-trials'); list.replaceChildren();
      if(!data.trials.length) { list.textContent='No trials recorded yet.'; return; }
      data.trials.slice(0,50).forEach(t=>{
        const row=document.createElement('div'); row.className='saved-trial';
        const info=document.createElement('div'), title=document.createElement('b'), detail=document.createElement('small');
        title.textContent=t.label || t.id;
        detail.textContent=`${t.id} · ${t.condition} · ${t.status} · ${fmt(t.duration_s,2)} s${t.quality_flags.length?' · '+t.quality_flags.join(', '):''}`;
        info.append(title,detail); row.append(info);
        if(t.has_report) { const a=document.createElement('a'); a.className='button button-outline'; a.textContent='View report'; a.href=`/api/trials/${t.id}/report.html`; a.target='_blank'; a.rel='noopener'; row.append(a); }
        if(t.status!=='recording') { const a=document.createElement('a'); a.className='button button-outline'; a.textContent='Data ZIP ↓'; a.href=`/api/trials/${t.id}/download.zip`; row.append(a); }
        list.append(row);
      });
    } catch(e) { $('#saved-trials').textContent='Restart the Python app to load trial records.'; }
  }
  $('#ir-refresh').addEventListener('click',refreshIRPorts);
  $('#ir-port').addEventListener('change',()=>{if(state)renderIR(state);});
  $('#ir-connect').addEventListener('click',()=>call('/api/ir/connect',{port:$('#ir-port').value}));
  $('#ir-disconnect').addEventListener('click',()=>call('/api/ir/disconnect'));
  $('#ir-clear').addEventListener('click',()=>call('/api/ir/calibrate',{kind:'clear',channel:null}));
  $('#trial-form').addEventListener('submit',async e=>{
    e.preventDefault();
    const result=await call('/api/trial/start',{
      label:$('#trial-label').value,condition:$('#trial-condition').value,target_corridor:$('#trial-target').value,
      batch_beads:$('#trial-batch').value,field_mT:$('#trial-field').value,duration_s:$('#trial-duration').value,
      sustained_ms:$('#trial-sustained').value,reset_method:$('#trial-reset').value,notes:$('#trial-notes').value,
      open_gate:$('#trial-open-gate').checked,magnet_pulse_ms:$('#trial-magnet-pulse').value
    });
    if(result) toast('Trial recording started. Raw data is being saved.');
  });
  const stop=async()=>{if(await call('/api/trial/stop')){toast('Trial saved. Open its report below.'); await refreshTrials();}};
  $('#trial-stop').addEventListener('click',stop); $('#banner-stop').addEventListener('click',stop);
  $$('[data-marker]').forEach(b=>b.addEventListener('click',async()=>{
    if(await call('/api/trial/marker',{name:b.dataset.marker,note:$('#marker-note').value})) toast('Observation marker recorded.');
  }));
  refreshIRPorts(); poll(); refreshTrials();
  setInterval(poll,400); setInterval(refreshTrials,5000);
})();
