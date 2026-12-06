// selfcast studio: the browser half of the capture director.
// Live: MediaPipe face + pose landmarks (local wasm), light/sharpness/mic meters, pose targets with auto-shoot.
// Takes: burst stills (sharpest kept), MediaRecorder clips, raw-PCM WAV voice; each is checked by the server (qc.py).
import { FilesetResolver, FaceLandmarker, PoseLandmarker } from './vendor/vision_bundle.mjs';

const $ = (s) => document.querySelector(s);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const S = {
  cfg: null, i18n: {}, en: {}, lang: 'en', plan: null, sess: null, idx: 0, script: null,
  video: null, audio: null, ain: null, face: null, pose: null,
  live: { face: null, pose: null, light: null, sharp: 0, micDb: -90 },
  baseline: { yaw: 0, pitch: 0, pr: null, set: false },
  busy: false, armed: false, holdStart: 0, stepStart: 0, recording: null, stopRec: null, pcm: null,
  hint: { last: '', at: 0, spokenAt: 0 }, clip: null, lightSamples: [], lightLabel: null, lastTake: null,
};

// ------------------------------------------------------------------ i18n + speech
async function loadLang(l) {
  if (!S.en['ui.title']) S.en = await (await fetch('/static/i18n/en.json')).json();
  S.i18n = l === 'en' ? S.en : await (await fetch(`/static/i18n/${l}.json`)).json();
  S.lang = l;
  try { localStorage.setItem('selfcast.lang', l); } catch {}
  document.querySelectorAll('[data-i]').forEach((el) => { el.textContent = t(el.dataset.i); });
  document.documentElement.lang = l;
  if (S.plan) { renderStepList(); renderStep(); }
}
function t(k, p = {}) {
  let s = S.i18n[k] ?? S.en[k] ?? k;
  for (const [a, b] of Object.entries(p)) s = s.replaceAll(`{${a}}`, b);
  return s;
}
const tx = (o) => (!o ? '' : typeof o === 'string' ? o : (o[S.lang] ?? o.en ?? ''));

function speak(text) {
  if (!text || !$('#voiceOn').checked || S.recording) return;
  try {
    speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    const prefs = S.i18n._speech || ['en'];
    const vs = speechSynthesis.getVoices();
    let v = null;
    for (const p of prefs) { v = vs.find((x) => x.lang.toLowerCase().startsWith(p.toLowerCase())); if (v) break; }
    if (v) { u.voice = v; u.lang = v.lang; } else u.lang = prefs[0];
    u.rate = 1.05;
    speechSynthesis.speak(u);
  } catch {}
}
function director(text, say = true) { $('#director').textContent = text || ''; if (say) speak(text); }

let outCtx;
function beep(freq = 880, ms = 110, vol = 0.12) {
  try {
    outCtx = outCtx || new AudioContext();
    const o = outCtx.createOscillator(), g = outCtx.createGain();
    o.frequency.value = freq; g.gain.value = vol; o.connect(g).connect(outCtx.destination);
    o.start(); o.stop(outCtx.currentTime + ms / 1000);
  } catch {}
}

// ------------------------------------------------------------------ API
const api = {
  get: async (u) => (await fetch(u)).json(),
  post: async (u, body) => (await fetch(u, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })).json(),
};
const media = (file) => `/media/${S.sess.id}/${file}`;

// ------------------------------------------------------------------ devices
async function ensurePermission() {
  // Ask separately: with no webcam plugged in (iPhone mode) a joint video+audio request fails and the mic was never granted.
  try { const s = await navigator.mediaDevices.getUserMedia({ audio: true }); s.getTracks().forEach((x) => x.stop()); } catch (e) { console.warn('mic permission', e); }
  try { const s = await navigator.mediaDevices.getUserMedia({ video: true }); s.getTracks().forEach((x) => x.stop()); } catch {}
}
async function listDevices() {
  const devs = await navigator.mediaDevices.enumerateDevices();
  return { cams: devs.filter((d) => d.kind === 'videoinput'), mics: devs.filter((d) => d.kind === 'audioinput') };
}
async function openCamera(id) {
  if (id === IPHONE) return openIphone();
  closeIphone();
  S.video?.getTracks().forEach((x) => x.stop());
  S.video = await navigator.mediaDevices.getUserMedia({
    video: { deviceId: id ? { exact: id } : undefined, width: { ideal: 1920 }, height: { ideal: 1080 }, frameRate: { ideal: 30 } },
    audio: false,
  });
  const v = $('#cam'); v.srcObject = S.video; v.onresize = showCamInfo; await v.play();
  showCamInfo();
}
function camSettings() {
  const tr = S.video?.getVideoTracks()[0];
  if (!tr) return {};
  const s = tr.getSettings(), v = $('#cam');
  if (S.ip.on) return { label: 'iPhone (Camera Studio)', width: v.videoWidth || s.width, height: v.videoHeight || s.height,
    fps: Math.round(s.frameRate || 0), deviceId: IPHONE };
  return { label: tr.label, width: s.width, height: s.height, fps: Math.round(s.frameRate || 0), deviceId: s.deviceId };
}

// ------------------------------------------------------------------ iPhone camera (C:\Users\nitis\camera)
// The phone page of the user's Local 4K Camera Studio sends a WebRTC offer to every "studio" that registers.
// We register as one through the selfcast server's relay (/iphone/ws) and answer it ourselves; video goes
// phone -> this browser over Wi-Fi. Mic stays the PC mic (raw), so the phone is asked for video only.
// Keep the Camera Studio's own window closed while this runs, or both pages answer the phone.
const IPHONE = 'iphone';
// audioMode 'studio' = the phone page's raw mic (no echo cancel / noise suppression / AGC); used as the clip mic.
const IP_STREAM = { preset: '4k30', codec: 'H264', bitrateMbps: 28, audioMode: 'studio' };
const IP_START = 'Start selfcast\\capture\\run-iphone.cmd (it starts the camera server too). Close the Camera Studio window if it is open.';
S.ip = { on: false, ws: null, pc: null, onStream: null, audio: null };
// Ask the phone for near-transparent Opus (mono, 256 kb/s, no DTX) instead of the 32 kb/s speech default.
const hiFiOpus = (sdp) => {
  const pt = (sdp.match(/a=rtpmap:(\d+) opus\/48000/i) || [])[1];
  if (!pt) return sdp;
  return sdp.replace(new RegExp(`a=fmtp:${pt} ([^\\r\\n]*)`), (_m, p) => `a=fmtp:${pt} ${p.split(';').filter((x) => !/^(maxaveragebitrate|usedtx|stereo|cbr)=/.test(x)).concat(['maxaveragebitrate=256000', 'usedtx=0', 'stereo=0', 'cbr=1']).join(';')}`);
};
const ipSend = (m) => { if (S.ip.ws?.readyState === 1) S.ip.ws.send(JSON.stringify(m)); };

async function openIphone() {
  S.video?.getTracks().forEach((x) => x.stop());
  S.video = null; S.ip.on = true;
  const got = new Promise((r) => { S.ip.onStream = r; });
  ipConnect();
  ipPairing(true);
  const ok = await Promise.race([got.then(() => true), sleep(180000).then(() => false)]);
  if (!ok) throw new Error('the iPhone did not start streaming within 3 minutes');
}
function closeIphone() {
  if (!S.ip.on) return;
  S.ip.on = false; S.ip.onStream = null;
  S.ip.pc?.close(); S.ip.pc = null;
  try { S.ip.ws?.close(); } catch {}
  S.ip.ws = null;
  ipPairing(false);
}
function ipConnect() {
  if (S.ip.ws && S.ip.ws.readyState <= 1) return;
  const ws = new WebSocket(`ws://${location.host}/iphone/ws`); S.ip.ws = ws;
  ws.onopen = () => ws.send(JSON.stringify({ type: 'register', role: 'studio' }));
  ws.onmessage = async (ev) => {
    let msg; try { msg = JSON.parse(ev.data); } catch { return; }
    if (msg.type === 'bridge-error') { ipNote(`${msg.message}. ${IP_START}`); return; }
    if (msg.type === 'registered' || msg.type === 'peer-status') {
      // No request-stream here: the phone offers its running stream by itself when a studio registers, which keeps
      // the lens / zoom / focus / exposure the user set in the Camera Studio app (a request-stream re-opens the camera
      // with defaults). Its default config already is 4K30 H.264 with the raw 'studio' mic.
      if (msg.phoneConnected) ipNote('iPhone found, starting video… (if nothing comes, tap Start 4K Camera Link on the phone)');
      else if (!S.video) ipPairing(true);
      return;
    }
    if (msg.type === 'offer') { await ipAnswer(msg.sdp); return; }
    if (msg.type === 'ice-candidate' && msg.candidate && S.ip.pc) { try { await S.ip.pc.addIceCandidate(msg.candidate); } catch {} }
  };
  ws.onclose = () => { if (S.ip.ws === ws && S.ip.on) { S.ip.ws = null; setTimeout(() => S.ip.on && ipConnect(), 1500); } };
}
async function ipAnswer(sdp) {
  S.ip.pc?.close();
  const pc = new RTCPeerConnection({ iceServers: [] }); S.ip.pc = pc;
  pc.onicecandidate = (e) => { if (e.candidate) ipSend({ type: 'ice-candidate', candidate: e.candidate }); };
  pc.ontrack = (e) => {
    if (e.track.kind === 'audio') {
      S.ip.audio = new MediaStream([e.track]);
      // Chrome only feeds remote WebRTC audio into WebAudio while a media element is playing it.
      if (!S.ip.sink) { S.ip.sink = new Audio(); S.ip.sink.muted = true; }
      S.ip.sink.srcObject = S.ip.audio; S.ip.sink.play().catch(() => {});
      if (S.audioId === IPHONE) openMic(IPHONE).catch(() => {});
      if ($('#micSel')) fillDevices();
      return;
    }
    if (e.track.kind !== 'video') return;
    S.video = new MediaStream([e.track]);
    const v = $('#cam'); v.srcObject = S.video; v.play().catch(() => {});
    v.onresize = () => { showCamInfo(); if (S.sess) updateSessInfo(); };
    ipPairing(false);
    const ready = () => { showCamInfo(); S.ip.onStream?.(); S.ip.onStream = null; };
    if (v.videoWidth) ready(); else v.addEventListener('loadedmetadata', ready, { once: true });
  };
  pc.onconnectionstatechange = () => {
    if (pc !== S.ip.pc) return;
    if (pc.connectionState === 'failed') ipNote('Video link dropped. Keep the iPhone page open and on the same Wi-Fi; it reconnects by itself.');
  };
  await pc.setRemoteDescription({ type: 'offer', sdp });
  const ans = await pc.createAnswer();
  await pc.setLocalDescription({ type: 'answer', sdp: hiFiOpus(ans.sdp) });
  ipSend({ type: 'answer', sdp: pc.localDescription.sdp });
}
function ipNote(text) { const n = $('#ipNote'); if (n) n.textContent = text; }
async function ipPairing(show) {
  const el = $('#ipPair'); if (!el) return;
  el.hidden = !show; if (!show) return;
  el.innerHTML = `<h3>Connect your iPhone</h3><div id="ipQr"></div>
    <ol><li>iPhone on the same Wi-Fi as this PC.</li><li>Scan this with the iPhone camera, open it in Safari, tap <b>Start 4K Camera Link</b>.</li>
    <li>Use the back camera at 1× (not 0.5×), phone on a tripod in landscape, right next to this screen.</li></ol>
    <p id="ipNote" class="muted small">Looking for the camera server…</p>`;
  const info = await api.get('/api/iphone/info').catch(() => ({ ok: false, error: 'selfcast server did not answer' }));
  if (el.hidden) return;
  if (!info.ok) { ipNote(`${info.error}. ${IP_START}`); setTimeout(() => !el.hidden && S.ip.on && !S.video && ipPairing(true), 4000); return; }
  $('#ipQr').innerHTML = `<img src="${info.phoneQr}" alt="iPhone link QR"><div class="muted small">${info.phoneUrl}<br>pairing code <b>${info.token}</b></div>`;
  ipNote('Waiting for the iPhone…');
}
function showCamInfo() {
  const c = camSettings();
  $('#camInfo').textContent = c.width ? `${t('ui.resolution')}: ${c.width}×${c.height} @ ${c.fps} fps · ${c.label || ''}` : '';
}
const WORKLET = `class Rec extends AudioWorkletProcessor { process(i) { const c = i[0] && i[0][0]; if (c) this.port.postMessage(c.slice(0)); return true; } } registerProcessor('rec', Rec);`;
// Two mic roles: "voice" (voice lines, passage, room tone: the near mic, e.g. the Razer headset) and "clip" (talking
// clips: a mic that is not in the shot; with the iPhone camera, the iPhone mic, which stays in sync with its video).
// Streams are kept open per device and the recorder is re-pointed at the right one on each step.
S.mic = { voice: null, clip: null }; S.micCache = new Map(); S.audioId = null;
const micRole = (st) => (st && (st.kind === 'voice' || st.kind === 'roomtone') ? 'voice' : 'clip');
async function micStream(id) {
  if (id === IPHONE) {
    if (!S.ip.audio) throw new Error('the iPhone is not sending audio yet');
    return S.ip.audio;
  }
  const key = id || 'default', hit = S.micCache.get(key);
  if (hit && hit.getAudioTracks()[0]?.readyState === 'live') return hit;
  // Raw mic: Windows/Chrome voice processing (echo cancel, noise suppression, AGC) smears voice-clone data.
  const s = await navigator.mediaDevices.getUserMedia({
    audio: { deviceId: id ? { exact: id } : undefined, echoCancellation: false, noiseSuppression: false, autoGainControl: false, channelCount: 1 },
  });
  S.micCache.set(key, s);
  return s;
}
function micLabel(id) {
  if (id === IPHONE) return 'iPhone mic';
  const s = S.micCache.get(id || 'default');
  return s?.getAudioTracks()[0]?.label || 'default mic';
}
async function useMicFor(st) {
  const id = S.mic[micRole(st)] ?? S.mic.voice ?? S.mic.clip;
  if (id === undefined || id === null) return;
  if (id === S.audioId && S.audio) return;
  try { await openMic(id); } catch (e) { director(`Mic problem (${micLabel(id)}): ${e.message}`); }
}
async function openMic(id) {
  S.audio = await micStream(id); S.audioId = id ?? null;
  if (!S.ain) {
    S.ain = new AudioContext();
    await S.ain.audioWorklet.addModule(URL.createObjectURL(new Blob([WORKLET], { type: 'application/javascript' })));
  }
  await S.ain.resume();
  S.micNode?.disconnect(); S.micSrc?.disconnect();
  const src = S.ain.createMediaStreamSource(S.audio); S.micSrc = src;
  const node = new AudioWorkletNode(S.ain, 'rec');
  const mute = S.ain.createGain(); mute.gain.value = 0;
  src.connect(node); node.connect(mute).connect(S.ain.destination);
  S.micNode = node;
  let acc = 0, n = 0;
  node.port.onmessage = (e) => {
    const c = e.data;
    if (S.recording === 'voice' && S.pcm) S.pcm.push(c);
    for (let i = 0; i < c.length; i++) acc += c[i] * c[i];
    n += c.length;
    if (n >= 2400) { S.live.micDb = 10 * Math.log10(acc / n + 1e-12); acc = 0; n = 0; }
  };
}
function wavBlob(chunks, sr) {
  const n = chunks.reduce((a, c) => a + c.length, 0);
  const buf = new ArrayBuffer(44 + n * 2), v = new DataView(buf);
  const w = (o, s) => { for (let i = 0; i < s.length; i++) v.setUint8(o + i, s.charCodeAt(i)); };
  w(0, 'RIFF'); v.setUint32(4, 36 + n * 2, true); w(8, 'WAVE'); w(12, 'fmt ');
  v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true); v.setUint32(24, sr, true);
  v.setUint32(28, sr * 2, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true); w(36, 'data'); v.setUint32(40, n * 2, true);
  let o = 44;
  for (const c of chunks) for (let i = 0; i < c.length; i++) { const s = Math.max(-1, Math.min(1, c[i])); v.setInt16(o, s < 0 ? s * 0x8000 : s * 0x7fff, true); o += 2; }
  return new Blob([buf], { type: 'audio/wav' });
}

// ------------------------------------------------------------------ vision
async function initVision() {
  const fs = await FilesetResolver.forVisionTasks('/static/vendor/wasm');
  const mk = async (cls, opts) => {
    try { return await cls.createFromOptions(fs, { ...opts, baseOptions: { ...opts.baseOptions, delegate: 'GPU' } }); }
    catch { return cls.createFromOptions(fs, { ...opts, baseOptions: { ...opts.baseOptions, delegate: 'CPU' } }); }
  };
  S.face = await mk(FaceLandmarker, {
    baseOptions: { modelAssetPath: '/static/vendor/face_landmarker.task' }, runningMode: 'VIDEO', numFaces: 1,
    outputFaceBlendshapes: true, outputFacialTransformationMatrixes: true,
  });
  S.pose = await mk(PoseLandmarker, {
    baseOptions: { modelAssetPath: '/static/vendor/pose_landmarker_lite.task' }, runningMode: 'VIDEO', numPoses: 1,
  });
}
const R2D = 180 / Math.PI;
function analyzeFace(fr) {
  const lm = fr?.faceLandmarks?.[0];
  if (!lm) { S.live.face = null; return; }
  let x0 = 1, y0 = 1, x1 = 0, y1 = 0;
  for (const p of lm) { if (p.x < x0) x0 = p.x; if (p.x > x1) x1 = p.x; if (p.y < y0) y0 = p.y; if (p.y > y1) y1 = p.y; }
  const box = { x: Math.max(0, x0), y: Math.max(0, y0), w: Math.min(1, x1) - Math.max(0, x0), h: Math.min(1, y1) - Math.max(0, y0) };
  const b = {};
  for (const c of fr.faceBlendshapes?.[0]?.categories || []) b[c.categoryName] = c.score;
  const avg = (a, c) => ((b[a] || 0) + (b[c] || 0)) / 2;
  const blend = {
    smile: avg('mouthSmileLeft', 'mouthSmileRight'), jaw: b.jawOpen || 0,
    blink: Math.max(b.eyeBlinkLeft || 0, b.eyeBlinkRight || 0), brow: b.browInnerUp || 0,
    wide: avg('eyeWideLeft', 'eyeWideRight'), frown: avg('mouthFrownLeft', 'mouthFrownRight'), squint: avg('eyeSquintLeft', 'eyeSquintRight'),
  };
  // Angles: magnitude from the face transform matrix; sign from landmarks (unambiguous on the raw, unmirrored frame).
  let yaw = 0, pitch = 0, roll = 0;
  const m = fr.facialTransformationMatrixes?.[0]?.data;
  if (m) { const fx = m[8], fy = m[9], fz = m[10]; yaw = Math.atan2(fx, fz) * R2D; pitch = Math.atan2(fy, Math.hypot(fx, fz)) * R2D; roll = Math.atan2(m[1], m[0]) * R2D; }
  const a = lm[234], c = lm[454], nose = lm[1];
  const lx = Math.min(a.x, c.x), rx = Math.max(a.x, c.x);
  const ratio = (nose.x - lx) / (rx - lx || 1e-6); // > 0.5: nose toward image-right = the user's own left
  if (Math.abs(ratio - 0.5) > 0.03) yaw = Math.sign(ratio - 0.5) * Math.abs(yaw);
  const eyeY = (lm[33].y + lm[263].y) / 2;
  const pr = (nose.y - eyeY) / ((lm[152].y - eyeY) || 1e-6); // smaller when the chin goes up
  let pitchRel = pitch - S.baseline.pitch;
  if (S.baseline.pr != null && Math.abs(S.baseline.pr - pr) > 0.02) pitchRel = Math.sign(S.baseline.pr - pr) * Math.abs(pitchRel);
  S.live.face = { box, blend, yawAbs: yaw, pitchAbs: pitch, roll, pr, yaw: yaw - S.baseline.yaw, pitch: pitchRel };
}

const lc = document.createElement('canvas'); lc.width = 160; lc.height = 90;
const lx = lc.getContext('2d', { willReadFrequently: true });
function lightMeter(v) {
  lx.drawImage(v, 0, 0, 160, 90);
  const d = lx.getImageData(0, 0, 160, 90).data, f = S.live.face;
  const bx = f ? { x0: f.box.x * 160, x1: (f.box.x + f.box.w) * 160, y0: f.box.y * 90, y1: (f.box.y + f.box.h) * 90 } : null;
  const ex = bx ? { x0: bx.x0 - (bx.x1 - bx.x0), x1: bx.x1 + (bx.x1 - bx.x0), y0: bx.y0 - (bx.y1 - bx.y0), y1: bx.y1 + (bx.y1 - bx.y0) } : null;
  let fs = 0, fn = 0, ls = 0, ln = 0, rs = 0, rn = 0, bs = 0, bn = 0, rr = 0, bb = 0, clip = 0, all = 0;
  for (let y = 0; y < 90; y++) for (let x = 0; x < 160; x++) {
    const i = (y * 160 + x) * 4, L = 0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2];
    all += L;
    if (bx && x >= bx.x0 && x < bx.x1 && y >= bx.y0 && y < bx.y1) {
      fs += L; fn++; rr += d[i]; bb += d[i + 2]; if (L >= 250) clip++;
      if (x < (bx.x0 + bx.x1) / 2) { ls += L; ln++; } else { rs += L; rn++; }
    } else if (!ex || !(x >= ex.x0 && x < ex.x1 && y >= ex.y0 && y < ex.y1)) { bs += L; bn++; }
  }
  if (fn > 20 && ln && rn) {
    const l = ls / ln + 1, r = rs / rn + 1;
    S.live.light = { face: fs / fn, balance: Math.max(l, r) / Math.min(l, r), backlight: (bs / (bn || 1) + 1) / (fs / fn + 1),
      warmth: (rr + fn) / (bb + fn), clip: clip / fn, frame: all / (160 * 90) };
  } else S.live.light = { face: null, frame: all / (160 * 90) };
}

const sc = document.createElement('canvas');
const sx = sc.getContext('2d', { willReadFrequently: true });
function sharpOf(src, box, W, H) {
  const r = box ? [box.x * W, box.y * H, box.w * W, box.h * H] : [W / 3, H / 4, W / 3, H / 2];
  if (r[2] < 4 || r[3] < 4) return 0;
  const h = 128, w = Math.max(8, Math.round((r[2] / r[3]) * h));
  sc.width = w; sc.height = h; sx.drawImage(src, r[0], r[1], r[2], r[3], 0, 0, w, h);
  const d = sx.getImageData(0, 0, w, h).data, g = new Float32Array(w * h);
  for (let i = 0; i < w * h; i++) g[i] = 0.299 * d[i * 4] + 0.587 * d[i * 4 + 1] + 0.114 * d[i * 4 + 2];
  let s = 0, s2 = 0, n = 0;
  for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x++) {
    const i = y * w + x, l = -4 * g[i] + g[i - 1] + g[i + 1] + g[i - w] + g[i + w]; s += l; s2 += l * l; n++;
  }
  const mu = s / n; return s2 / n - mu * mu;
}

const mc = document.createElement('canvas'); mc.width = 64; mc.height = 36;
const mx = mc.getContext('2d', { willReadFrequently: true });
function motionSample(v) {
  mx.drawImage(v, 0, 0, 64, 36);
  const d = mx.getImageData(0, 0, 64, 36).data, g = new Float32Array(64 * 36);
  for (let i = 0; i < g.length; i++) g[i] = (d[i * 4] + d[i * 4 + 1] + d[i * 4 + 2]) / 765;
  let m = null;
  if (S.clip.prev) { let s = 0; for (let i = 0; i < g.length; i++) s += Math.abs(g[i] - S.clip.prev[i]); m = s / g.length; }
  S.clip.prev = g; return m;
}

let frameN = 0, lastTs = -1;
function loop() {
  requestAnimationFrame(loop);
  const v = $('#cam');
  if (!S.face || !v.videoWidth || v.readyState < 2) return;
  const ts = performance.now(); if (ts <= lastTs) return; lastTs = ts; frameN++;
  try { analyzeFace(S.face.detectForVideo(v, ts)); } catch { return; }
  if (frameN % 3 === 0) { try { S.live.pose = S.pose.detectForVideo(v, ts).landmarks?.[0] || null; } catch {} }
  if (frameN % 6 === 0) lightMeter(v);
  if (frameN % 10 === 0) S.live.sharp = sharpOf(v, S.live.face?.box, v.videoWidth, v.videoHeight);
  if (S.recording === 'clip' && S.clip) {
    S.clip.frames++;
    if (S.live.face) { S.clip.face++; S.clip.boxes.push(S.live.face.box); }
    if (frameN % 6 === 0) { const m = motionSample(v); if (m != null) S.clip.motion.push(m); }
  }
  if (S.recording === 'clip' || S.recording === 'voice') $('#recTime').textContent = ((performance.now() - S.recStart) / 1000).toFixed(1);
  draw(); meters(); tick();
}

// ------------------------------------------------------------------ targets
function vis(i) { const p = S.live.pose; return !!(p && p[i] && (p[i].visibility ?? 1) > 0.5); }
function framingHint(fr) {
  const f = S.live.face;
  switch (fr) {
    case 'face': if (!f) return 'no_face'; if (f.box.h < 0.25) return 'closer'; if (f.box.h > 0.75) return 'further'; break;
    case 'waist': if (!f) return 'no_face'; if (!(vis(11) && vis(12)) || f.box.h > 0.26) return 'show_shoulders'; if (f.box.h < 0.06) return 'closer'; break;
    case 'full': if (!(vis(27) || vis(28)) || !(vis(0) || f)) return 'show_feet'; break;
    case 'none': if (f || vis(0) || vis(11) || vis(12)) return 'leave_frame'; return null;
    default: break;
  }
  if (f) { const cx = f.box.x + f.box.w / 2; if (cx < 0.25 || cx > 0.75) return 'centre'; }
  return null;
}
const LOW = { smile: 'smile_more', jaw: 'open_mouth', brow: 'brows_up', wide: 'brows_up', frown: 'relax', squint: 'relax', blink: 'eyes_open' };
const HIGH = { smile: 'relax', jaw: 'close_mouth', brow: 'relax', wide: 'relax', frown: 'relax', squint: 'relax', blink: 'eyes_open' };
function targetHint(st) {
  const tg = st.target || {};
  const h = framingHint(tg.framing || 'face'); if (h) return h;
  const f = S.live.face;
  if (!f) return tg.framing === 'full' || tg.framing === 'none' ? null : 'no_face';
  const yaw = st.calibrate ? f.yawAbs : f.yaw;
  if (tg.yaw && !(st.calibrate && Math.abs(yaw) <= 10)) { if (yaw < tg.yaw[0]) return 'turn_left'; if (yaw > tg.yaw[1]) return 'turn_right'; }
  if (tg.pitch && !st.calibrate) { if (f.pitch < tg.pitch[0]) return 'chin_up'; if (f.pitch > tg.pitch[1]) return 'chin_down'; }
  for (const [k, [lo, hi]] of Object.entries(tg.blend || {})) {
    const v = f.blend[k] ?? 0; if (v < lo) return LOW[k] || 'relax'; if (v > hi) return HIGH[k] || 'relax';
  }
  return null;
}
function showHint(h) {
  const el = $('#hintLine');
  if (!h) { el.textContent = ''; return; }
  const txt = t('hint.' + h); el.textContent = txt;
  const now = performance.now();
  if (h !== S.hint.last) { S.hint.last = h; S.hint.at = now; }
  // speak a hint once it has been stable for 0.9 s, and not more often than every 3.5 s
  if (now - S.hint.at > 900 && now - S.hint.spokenAt > 3500) { speak(txt); S.hint.spokenAt = now; S.hint.at = now + 4000; }
}

function tick() {
  const st = cur(); if (!st || S.busy) return;
  if ((st.kind === 'still' || st.kind === 'plate') && st.auto && S.armed) {
    const h = targetHint(st), now = performance.now();
    if (h) {
      S.holdStart = 0; showHint(h);
      if (st.fallback_after && (now - S.stepStart) / 1000 > st.fallback_after) $('#hintLine').textContent = t('hint.' + h) + ' · ' + t('ui.shoot_anyway');
    } else {
      if (!S.holdStart) { S.holdStart = now; $('#hintLine').textContent = t('hint.hold'); }
      if ((now - S.holdStart) / 1000 >= (st.target?.hold ?? 0.5)) { S.armed = false; shootStill(st); }
    }
  } else if (st.kind === 'lighting' && S.live.light?.face != null) {
    S.lightSamples.push(S.live.light); if (S.lightSamples.length > 60) S.lightSamples.shift();
    if (frameN % 30 === 0) renderLightReport();
  }
}

// ------------------------------------------------------------------ drawing + meters
function draw() {
  const c = $('#overlay'), v = $('#cam');
  if (c.width !== v.videoWidth) { c.width = v.videoWidth; c.height = v.videoHeight; }
  const g = c.getContext('2d'); g.clearRect(0, 0, c.width, c.height);
  const f = S.live.face, st = cur();
  if (f) {
    const ok = st && st.kind === 'still' && !targetHint(st);
    g.strokeStyle = ok ? '#3ecf7a' : '#f0b43c'; g.lineWidth = Math.max(2, c.width / 400);
    g.strokeRect(f.box.x * c.width, f.box.y * c.height, f.box.w * c.width, f.box.h * c.height);
  }
  const p = S.live.pose;
  if (p) {
    g.fillStyle = 'rgba(90,169,255,.9)';
    for (const i of [0, 11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28]) if (vis(i)) { g.beginPath(); g.arc(p[i].x * c.width, p[i].y * c.height, c.width / 220, 0, 7); g.fill(); }
  }
}
function setBar(id, frac, zone) {
  const el = $(id); if (!el) return;
  el.querySelector('b').style.width = `${Math.max(0, Math.min(1, frac)) * 100}%`;
  const s = el.querySelector('s'); s.style.left = `${zone[0] * 100}%`; s.style.width = `${(zone[1] - zone[0]) * 100}%`;
}
function meters() {
  if (frameN % 4) return;
  const L = S.live.light || {};
  setBar('#mFace', (L.face ?? 0) / 255, [95 / 255, 185 / 255]);
  setBar('#mBal', ((L.balance ?? 1) - 1) / 1.5, [0, 0.45 / 1.5]);
  setBar('#mBack', (L.backlight ?? 0) / 2.5, [0, 1.35 / 2.5]);
  setBar('#mMic', (S.live.micDb + 60) / 60, [30 / 60, 51 / 60]);
  // pose meter: x = yaw (your left -> left on screen, since the preview is a mirror), y = pitch (chin up -> up)
  const pc = $('#poseMeter'), g = pc.getContext('2d'), W = pc.width, H = pc.height;
  g.clearRect(0, 0, W, H);
  const X = (yaw) => W / 2 - (yaw / 90) * (W / 2), Y = (p) => H / 2 - (p / 40) * (H / 2);
  g.strokeStyle = '#262a31'; g.beginPath(); g.moveTo(W / 2, 0); g.lineTo(W / 2, H); g.moveTo(0, H / 2); g.lineTo(W, H / 2); g.stroke();
  const st = cur(), tg = st?.target;
  if (tg && (tg.yaw || tg.pitch)) {
    const y0 = tg.yaw?.[0] ?? -90, y1 = tg.yaw?.[1] ?? 90, p0 = tg.pitch?.[0] ?? -40, p1 = tg.pitch?.[1] ?? 40;
    g.fillStyle = 'rgba(62,207,122,.22)'; g.fillRect(X(y1), Y(p1), X(y0) - X(y1), Y(p0) - Y(p1));
  }
  const f = S.live.face;
  if (f) {
    const yy = st?.calibrate ? f.yawAbs : f.yaw;
    g.fillStyle = '#5aa9ff'; g.beginPath(); g.arc(X(yy), Y(st?.calibrate ? 0 : f.pitch), 5, 0, 7); g.fill();
  }
  const bb = $('#blendBars'); const keys = Object.keys(st?.target?.blend || {});
  if (bb.dataset.keys !== keys.join()) {
    bb.dataset.keys = keys.join();
    bb.innerHTML = keys.map((k) => `<div class="bar" data-k="${k}"><label>${k}</label><i><b></b><s></s></i></div>`).join('');
  }
  for (const el of bb.children) {
    const k = el.dataset.k, [lo, hi] = st.target.blend[k];
    el.querySelector('b').style.width = `${(f?.blend[k] ?? 0) * 100}%`;
    const s = el.querySelector('s'); s.style.left = `${lo * 100}%`; s.style.width = `${(hi - lo) * 100}%`;
  }
}

// ------------------------------------------------------------------ captures
const nextFrame = (v) => new Promise((r) => (v.requestVideoFrameCallback ? v.requestVideoFrameCallback(() => r()) : setTimeout(r, 70)));
function liveMeta() {
  const f = S.live.face;
  return f ? { yaw: +f.yaw.toFixed(1), pitch: +f.pitch.toFixed(1), roll: +f.roll.toFixed(1),
    yaw_abs: +f.yawAbs.toFixed(2), pitch_abs: +f.pitchAbs.toFixed(2), pr: +f.pr.toFixed(4),
    blend: Object.fromEntries(Object.entries(f.blend).map(([k, v]) => [k, +v.toFixed(3)])), face_box: f.box, camera: camSettings() }
    : { camera: camSettings() };
}
function flash() { const el = $('#flash'); el.classList.add('on'); setTimeout(() => el.classList.remove('on'), 60); }
async function countdown(n) {
  const el = $('#countdown'); el.hidden = false;
  for (let i = n; i > 0; i--) { el.textContent = i; beep(660, 90); await sleep(1000); }
  el.hidden = true;
}
function flags(st) {
  return { need_face: st.need_face !== false && st.kind !== 'plate', framing: st.target?.framing || st.tags?.framing || 'face',
    side_light_ok: !!st.side_light_ok, low_light_ok: !!st.low_light_ok, tags: st.tags || {} };
}

async function shootStill(st) {
  S.busy = true;
  const v = $('#cam'), W = v.videoWidth, H = v.videoHeight, n = st.burst || 5, frames = [];
  for (let k = 0; k < n; k++) {
    await nextFrame(v);
    const c = document.createElement('canvas'); c.width = W; c.height = H; c.getContext('2d').drawImage(v, 0, 0, W, H);
    const box = S.live.face?.box;
    frames.push({ c, s: sharpOf(c, box, W, H), blink: S.live.face?.blend.blink ?? 0, meta: liveMeta(), seen: !!S.live.face || vis(0) || vis(11) });
  }
  flash(); beep(1320, 60);
  const laugh = st.tags?.expr === 'laughing';
  frames.sort((a, b) => (laugh ? 0 : (a.blink > 0.45) - (b.blink > 0.45)) || b.s - a.s);
  const best = frames[0];
  const blob = await new Promise((r) => best.c.toBlob(r, 'image/png'));
  const meta = { ...best.meta, ...flags(st), burst: n, eyes_closed: !laugh && st.kind !== 'plate' && best.blink > 0.55,
    person_seen: st.kind === 'plate' ? frames.some((x) => x.seen) : undefined };
  await upload(st, st.kind, 'png', blob, meta);
}

async function recordClip(st) {
  S.busy = true; speechSynthesis.cancel();
  if (st.audio) await useMicFor(st);
  await countdown(3);
  const tracks = [...S.video.getVideoTracks()];
  if (st.audio && S.audio) tracks.push(...S.audio.getAudioTracks());
  const ms = new MediaStream(tracks);
  const mime = ['video/webm;codecs=vp9,opus', 'video/webm;codecs=vp8,opus', 'video/webm'].find((m) => MediaRecorder.isTypeSupported(m));
  const big = ($('#cam').videoWidth * $('#cam').videoHeight) > 2_500_000; // 4K from the iPhone gets more bits
  const rec = new MediaRecorder(ms, { mimeType: mime, videoBitsPerSecond: big ? 40_000_000 : 16_000_000, audioBitsPerSecond: 192_000 });
  const chunks = []; rec.ondataavailable = (e) => e.data.size && chunks.push(e.data);
  S.clip = { frames: 0, face: 0, boxes: [], motion: [], prev: null };
  S.recording = 'clip'; S.recStart = performance.now(); $('#rec').hidden = false;
  rec.start(1000); renderStep(true);
  await Promise.race([sleep(st.seconds * 1000), new Promise((r) => { S.stopRec = r; })]);
  S.stopRec = null;
  const stopped = new Promise((r) => { rec.onstop = r; }); rec.stop(); await stopped;
  S.recording = null; $('#rec').hidden = true; beep(520, 120); renderStep(true);
  const secs = (performance.now() - S.recStart) / 1000;
  const C = S.clip, med = (arr, k) => { const a = arr.map((b) => b[k]).sort((x, y) => x - y); return a.length ? a[a.length >> 1] : 0; };
  const box = C.boxes.length ? { x: med(C.boxes, 'x'), y: med(C.boxes, 'y'), w: med(C.boxes, 'w'), h: med(C.boxes, 'h') } : null;
  const meta = { ...flags(st), face_ratio: C.frames ? +(C.face / C.frames).toFixed(3) : 0, face_box: box,
    motion: C.motion.length ? +(C.motion.reduce((a, b) => a + b, 0) / C.motion.length).toFixed(4) : 0,
    seconds: st.seconds, seconds_recorded: +secs.toFixed(2), min_motion: st.min_motion || 0, camera: camSettings() };
  await upload(st, 'clip', 'webm', new Blob(chunks, { type: mime }), meta);
}

async function recordVoice(st) {
  await useMicFor(st);
  if (!S.audio) { director('No microphone. Go back to step 1 (press B) and pick your mic.'); return; }
  S.busy = true; speechSynthesis.cancel();
  const room = st.kind === 'roomtone';
  await countdown(3); await sleep(250); // let the last beep die before recording
  S.pcm = []; S.recording = 'voice'; S.recStart = performance.now(); $('#rec').hidden = false;
  renderStep(true);
  if (room || !st.manual_stop) await sleep((st.seconds || 8) * 1000);
  else await Promise.race([new Promise((r) => { S.stopRec = r; }), sleep(6 * 60 * 1000)]);
  S.stopRec = null;
  const chunks = S.pcm; S.pcm = null; S.recording = null; $('#rec').hidden = true;
  renderStep(true);
  const meta = { script_ref: st.script || null, tags: st.tags || {}, min_seconds: st.min_seconds || 0, transcribe: !room };
  await upload(st, room ? 'roomtone' : 'voice', 'wav', wavBlob(chunks, S.ain.sampleRate), meta);
}

async function upload(st, kind, ext, blob, meta) {
  const idxAtTake = S.idx;
  $('#hintLine').textContent = kind === 'voice' ? t('ui.listening_back') : t('ui.checking');
  director(kind === 'voice' || kind === 'clip' ? t('say.stopped') : t('say.got_it'));
  if (kind === 'voice' || kind === 'roomtone' || (kind === 'clip' && st.audio)) meta = { ...meta, mic: micLabel(S.audioId) };
  const hdr =btoa(unescape(encodeURIComponent(JSON.stringify(meta))));
  let res;
  try {
    const r = await fetch(`/api/take?session=${encodeURIComponent(S.sess.id)}&step=${encodeURIComponent(st.id)}&kind=${kind}&ext=${ext}`,
      { method: 'POST', headers: { 'X-Meta': hdr, 'Content-Type': 'application/octet-stream' }, body: blob });
    res = await r.json();
  } catch (e) { S.busy = false; director('Upload failed: ' + e); return; }
  S.busy = false;
  if (!res.take) { director('Error: ' + JSON.stringify(res)); return; }
  (S.sess.steps[st.id] ??= { takes: [] }).takes.push(res.take);
  S.lastTake = res.take;
  await afterTake(st, res.take, idxAtTake);
}

function bestTake(id) {
  const ts = S.sess.steps[id]?.takes || [];
  const ok = ts.filter((x) => x.qc?.verdict !== 'retake');
  const pool = ok.length ? ok : [];
  return pool.reduce((a, b) => (!a || (b.qc?.score ?? 0) >= (a.qc?.score ?? 0) ? b : a), null);
}
async function keepBest(st, fallbackLatest = false) {
  let b = bestTake(st.id);
  const ts = S.sess.steps[st.id]?.takes || [];
  if (!b && fallbackLatest && ts.length) b = ts[ts.length - 1];
  if (!b) return null;
  const r = await api.post(`/api/session/${S.sess.id}/step/${encodeURIComponent(st.id)}`, { keep: b.file, only: true, done: true });
  S.sess.steps[st.id] = { ...S.sess.steps[st.id], ...r };
  if (st.calibrate) await setBaseline(b);
  renderStepList();
  return b;
}
async function setBaseline(take) {
  const live = take.live || {};
  // Baseline = the face_front take's absolute angles (camera height/offset), so later targets are relative to "straight".
  if (live.yaw_abs == null) return;
  // Facing the lens is ~0 by definition; the baseline only absorbs personal habit + lens offset, so cap it.
  // (A "shoot anyway" frame taken while turned away must not shift every later target.)
  const cap = (v) => Math.max(-12, Math.min(12, v));
  S.baseline = { yaw: cap(live.yaw_abs), pitch: cap(live.pitch_abs), pr: Math.abs(live.yaw_abs) <= 12 ? (live.pr ?? null) : null, set: true };
  const devices = { ...(S.sess.devices || {}), baseline: S.baseline };
  S.sess.devices = devices;
  await api.post(`/api/session/${S.sess.id}/set`, { devices });
}

async function afterTake(st, take, idxAtTake) {
  $('#hintLine').textContent = '';
  renderResult(take); renderTakes(st);
  const q = take.qc || {}, issues = (q.issues || []).map((i) => t('issue.' + i.code));
  if (q.verdict === 'retake') {
    director(t('say.retake') + ' ' + (issues[0] || ''));
    if (st.auto) setTimeout(() => { if (S.idx === idxAtTake) arm(st, 2200); }, 400);
    return;
  }
  await keepBest(st);
  if (q.verdict === 'good') {
    director(t('say.great'));
    if ($('#autoAdv').checked) setTimeout(() => { if (S.idx === idxAtTake && !S.busy) go(S.idx + 1); }, 1500);
  } else {
    director(t('say.usable') + ' ' + issues.join(' '));
  }
}

// ------------------------------------------------------------------ steps
const cur = () => S.plan?.steps[S.idx];
function arm(st, delay = 1200) {
  S.armed = false; S.holdStart = 0;
  setTimeout(() => { if (cur() === st && !S.busy) { S.armed = true; S.stepStart = performance.now(); } }, delay);
}
async function go(i) {
  if (S.recording) return;
  if (i >= S.plan.steps.length) { S.idx = S.plan.steps.length - 1; director(t('say.all_done')); $('#hintLine').textContent = t('ui.done_all'); return; }
  S.idx = Math.max(0, i); S.armed = false; S.busy = false; S.lightSamples = []; S.lightLabel = null; S.lastTake = null;
  $('#result').hidden = true; $('#hintLine').textContent = '';
  const st = cur();
  renderStepList(); renderStep(); renderTakes(st);
  // Mic role for this step; when the voice mic is a separate (headset) mic, cue putting it on / taking it off.
  const role = micRole(st), prev = S.lastRole; S.lastRole = role;
  let cue = '';
  if (st.kind !== 'devices' && S.mic.voice && S.mic.voice !== S.mic.clip && role !== prev && (prev || role === 'voice')) {
    cue = role === 'voice' ? ` Headset on now. This one records on ${micLabel(S.mic.voice)}.` : ' Headset off now, so it is not in the shot.';
  }
  if (st.kind !== 'devices') useMicFor(st);
  director(tx(st.say) + cue);
  S.stepStart = performance.now();
  if ((st.kind === 'still') && st.auto) arm(st, 2500);
}
function action() {
  const st = cur(); if (!st) return;
  if (S.recording) { S.stopRec?.(); return; }
  if (S.busy) return;
  switch (st.kind) {
    case 'still': S.armed = false; countdown(st.auto ? 1 : 3).then(() => shootStill(st)); break;
    case 'plate':
      director(t('say.step_out_now'));
      countdown(5).then(() => { S.armed = true; S.stepStart = performance.now(); });
      break;
    case 'clip': recordClip(st); break;
    case 'voice': case 'roomtone': recordVoice(st); break;
    default: accept(); break;
  }
}
async function accept() {
  const st = cur(); if (!st || S.recording || S.busy) return;
  if (st.kind === 'devices') {
    for (const role of ['voice', 'clip']) {
      try { await openMic(S.mic[role]); } catch (e) {
        director(`I can't use the ${role} mic (${micLabel(S.mic[role])}): ${e.message}. Allow the mic for this page (lock icon in the address bar), then press Refresh devices.`);
        return;
      }
    }
    if (!S.video) { director(t('ui.no_camera')); return; }
    await api.post(`/api/session/${S.sess.id}/set`, { devices: { ...(S.sess.devices || {}), camera: camSettings(),
      mic: micLabel(S.mic.voice), voice_mic: micLabel(S.mic.voice), clip_mic: micLabel(S.mic.clip) } });
    await markDone(st);
  } else if (st.kind === 'lighting') {
    const label = S.lightLabel || $('#lightName')?.value?.trim() || st.presets?.[0] || 'light';
    const avg = lightAvg();
    S.sess = await api.post(`/api/session/${S.sess.id}/lighting`, { label, metrics: avg, camera: camSettings() });
    await markDone(st);
  } else if (st.kind === 'outfit') {
    const name = $('#outfitName')?.value?.trim() || S.sess.outfit;
    S.sess = await api.post(`/api/session/${S.sess.id}/set`, { outfit: name });
    await markDone(st);
  } else if (st.kind === 'info') {
    await markDone(st);
  } else {
    const kept = await keepBest(st, true);
    if (!kept) { director(tx(st.say)); return; }
  }
  updateSessInfo();
  go(S.idx + 1);
}
async function markDone(st) {
  const r = await api.post(`/api/session/${S.sess.id}/step/${encodeURIComponent(st.id)}`, { done: true });
  S.sess.steps[st.id] = { ...(S.sess.steps[st.id] || {}), ...r };
}
async function skip() {
  const st = cur(); if (!st || S.recording) return;
  const r = await api.post(`/api/session/${S.sess.id}/step/${encodeURIComponent(st.id)}`, { skipped: true });
  S.sess.steps[st.id] = { ...(S.sess.steps[st.id] || {}), ...r };
  go(S.idx + 1);
}
function retake() {
  const st = cur(); if (!st || S.recording || S.busy) return;
  $('#result').hidden = true;
  if (st.kind === 'still' && st.auto) { director(tx(st.say)); arm(st, 800); } else action();
}

function lightAvg() {
  const xs = S.lightSamples.filter((x) => x.face != null);
  if (!xs.length) return {};
  const m = (k) => +(xs.reduce((a, b) => a + b[k], 0) / xs.length).toFixed(3);
  return { face: m('face'), balance: m('balance'), backlight: m('backlight'), warmth: m('warmth'), clip: m('clip') };
}
function lightIssues(a) {
  const out = [];
  if (a.face == null) return out;
  if (a.face < 95) out.push('too_dark'); else if (a.face > 185) out.push('too_bright');
  if (a.clip > 0.02) out.push('face_clipped');
  if (a.balance > 1.45) out.push('harsh_side_light');
  if (a.backlight > 1.35) out.push('backlit');
  return out;
}
function renderLightReport() {
  const el = $('#lightReport'); if (!el) return;
  const a = lightAvg(); if (a.face == null) { el.textContent = t('ui.measure_light'); return; }
  const temp = a.warmth > 1.75 ? 'warm' : a.warmth < 1.25 ? 'cool' : 'neutral';
  const iss = lightIssues(a);
  el.innerHTML = `${t('ui.face_exposure')}: <b>${a.face.toFixed(0)}</b>/255 · ${t('ui.balance')}: <b>${a.balance.toFixed(2)}</b> · ${t('ui.backlight')}: <b>${a.backlight.toFixed(2)}</b> · ${t('ui.temp')}: <b>${temp}</b>` +
    (iss.length ? `<ul>${iss.map((i) => `<li>${t('issue.' + i)}</li>`).join('')}</ul>` : `<div style="color:var(--good)">✓ ${t('say.great')}</div>`);
}

// ------------------------------------------------------------------ rendering
function renderStepList() {
  const ol = $('#stepList'); let sec = null, html = '';
  S.plan.steps.forEach((st, i) => {
    if (st.section !== sec) { sec = st.section; html += `<li class="sec">${t('section.' + sec)}</li>`; }
    const s = S.sess.steps[st.id] || {};
    const cls = [i === S.idx ? 'cur' : '', s.done ? 'done' : '', s.skipped ? 'skipped' : ''].join(' ');
    html += `<li class="${cls}" data-i="${i}" title="${tx(st.title)}">${s.done ? '✓ ' : ''}${tx(st.title)}${st.optional ? ' ·' : ''}</li>`;
  });
  ol.innerHTML = html;
  ol.querySelector('li.cur')?.scrollIntoView({ block: 'nearest', inline: 'center' });
}
function updateSessInfo() {
  const c = camSettings();
  $('#sessInfo').textContent = `${S.sess.id} · ${S.sess.outfit || ''} · ${S.sess.current_lighting || '—'} · ${c.width || '?'}×${c.height || '?'}`;
}
function scriptHtml(st) {
  if (!S.script || !st.script) return '';
  if (st.script === 'free') return `<div class="emo">${t('ui.free_talk')}</div><div>${S.script.free_prompt}</div>`;
  if (st.script === 'passage') return `<div class="emo">${t('ui.read_this')}</div><div>${S.script.passage.text}</div>`;
  if (st.script.startsWith('line:')) {
    const l = S.script.lines[+st.script.slice(5) - 1];
    return l ? `<div class="emo">${l.emotion}</div><div style="font-size:34px">${l.text}</div>` : '';
  }
  return '';
}
function renderStep(keepResult = false) {
  const st = cur(); if (!st) return;
  $('#stepSection').textContent = t('section.' + st.section) + (st.optional ? ` · ${t('ui.optional')}` : '');
  $('#stepCount').textContent = t('ui.step_of', { i: S.idx + 1, n: S.plan.steps.length });
  $('#stepTitle').textContent = tx(st.title);
  $('#stepSay').textContent = tx(st.say);
  const pr = $('#prompter'), sh = scriptHtml(st);
  pr.hidden = !sh; pr.innerHTML = sh;
  const act = $('#actBtn');
  const k = st.kind;
  act.hidden = ['devices', 'lighting', 'outfit', 'info'].includes(k);
  act.textContent = S.recording ? t('ui.stop') : k === 'still' || k === 'plate' ? t('ui.shoot') : t('ui.start_rec');
  $('#nextBtn').textContent = act.hidden ? t('ui.continue') : t('ui.next');
  $('#retakeBtn').hidden = act.hidden;
  const body = $('#stepBody');
  if (keepResult && body.dataset.step === st.id) return;
  body.dataset.step = st.id;
  if (k === 'devices') {
    body.innerHTML = `<label>${t('ui.camera')}<select id="camSel"></select></label>
      <label>Voice mic (voice lines, reading, room tone; your headset)<select id="micSel"></select></label>
      <label>Clip mic (talking clips; not in the shot, the iPhone mic is best)<select id="clipMicSel"></select></label>
      <div id="micNow" class="muted small"></div>
      <button id="refreshDev">${t('ui.refresh')}</button> <button id="lockBtn">${t('ui.lock_camera')}</button><div id="devNote" class="muted small"></div>`;
    fillDevices(); $('#refreshDev').onclick = fillDevices; $('#lockBtn').onclick = lockCamera;
  } else if (k === 'lighting') {
    body.innerHTML = `<div id="lightReport" class="lightReport">${t('ui.measure_light')}</div><div class="muted small">${t('ui.name_light')}</div>
      <div class="presets">${(st.presets || []).map((p) => `<button data-p="${p}">${t('preset.' + p)}</button>`).join('')}</div>
      <label>${t('ui.custom_light')}<input id="lightName" placeholder="e.g. night_neon"></label> <button id="lockBtn">${t('ui.lock_camera')}</button><div id="devNote" class="muted small"></div>`;
    body.querySelectorAll('.presets button').forEach((b) => { b.onclick = () => { S.lightLabel = b.dataset.p; body.querySelectorAll('.presets button').forEach((x) => x.classList.toggle('on', x === b)); }; });
    $('#lockBtn').onclick = lockCamera;
  } else if (k === 'outfit') {
    body.innerHTML = `<label>${t('ui.outfit_name')}<input id="outfitName" value="${(S.sess.outfit || '').replace(/"/g, '')}"></label>`;
  } else if (k === 'voice' && st.min_seconds) {
    body.innerHTML = `<div class="muted small">${t('ui.min_seconds', { s: st.min_seconds })}</div>`;
  } else body.innerHTML = '';
}
function pickMics(mics) {
  // Defaults: voice = a headset/USB mic if one is plugged in, clip = the iPhone mic when the iPhone is the camera.
  const ids = new Set(mics.map((m) => m.deviceId));
  let saved = {}; try { saved = { voice: localStorage.getItem('selfcast.mic'), clip: localStorage.getItem('selfcast.clipmic') }; } catch {}
  const ok = (id) => id === IPHONE ? S.ip.on : ids.has(id);
  const headset = mics.find((m) => /razer|headset|kraken|blackshark|barracuda|usb/i.test(m.label))?.deviceId;
  if (!ok(S.mic.voice)) S.mic.voice = ok(saved.voice) ? saved.voice : headset || mics[0]?.deviceId || null;
  if (!ok(S.mic.clip)) S.mic.clip = ok(saved.clip) ? saved.clip : S.ip.on ? IPHONE : S.mic.voice;
}
async function fillDevices() {
  if (!S.micCache.size) { await ensurePermission(); }
  const { cams, mics } = await listDevices();
  pickMics(mics);
  const cs = $('#camSel'), ms = $('#micSel'), cms = $('#clipMicSel'); if (!cs) return;
  const curCam = S.ip.on ? IPHONE : S.video?.getVideoTracks()[0]?.getSettings().deviceId;
  cs.innerHTML = cams.map((d, i) => `<option value="${d.deviceId}" ${d.deviceId === curCam ? 'selected' : ''}>${d.label || 'Camera ' + (i + 1)}</option>`).join('')
    + `<option value="${IPHONE}" ${curCam === IPHONE ? 'selected' : ''}>iPhone 4K (Camera Studio)</option>`;
  const opts = (cur) => mics.map((d, i) => `<option value="${d.deviceId}" ${d.deviceId === cur ? 'selected' : ''}>${d.label || 'Mic ' + (i + 1)}</option>`).join('')
    + (S.ip.on ? `<option value="${IPHONE}" ${cur === IPHONE ? 'selected' : ''}>iPhone mic (Camera Studio)${S.ip.audio ? '' : ' (waiting)'}</option>` : '');
  ms.innerHTML = opts(S.mic.voice); cms.innerHTML = opts(S.mic.clip);
  $('#devNote').textContent = '';
  const showMeter = () => { const n = $('#micNow'); if (n) n.textContent = `Mic bar is listening to: ${micLabel(S.audioId)}. Talk and watch it move.`; };
  if (S.audioId !== S.mic.voice) { try { await openMic(S.mic.voice); } catch {} }
  showMeter();
  cs.onchange = async () => {
    try { localStorage.setItem('selfcast.cam', cs.value); } catch {}
    try { await openCamera(cs.value); } catch (e) { director(t('ui.no_camera') + ' ' + e.message); }
    updateSessInfo(); fillDevices();
  };
  const onMic = (role, sel, key) => async () => {
    S.mic[role] = sel.value; try { localStorage.setItem(key, sel.value); } catch {}
    try { await openMic(sel.value); } catch (e) { director(`Mic problem: ${e.message}`); }
    showMeter();
  };
  ms.onchange = onMic('voice', ms, 'selfcast.mic');
  cms.onchange = onMic('clip', cms, 'selfcast.clipmic');
}
async function lockCamera() {
  const tr = S.video?.getVideoTracks()[0], note = $('#devNote');
  if (S.ip.on) { // remote track: ask the phone page; iOS Safari may ignore manual exposure/focus
    ipSend({ type: 'control-command', action: 'set-constraints', exposureMode: 'manual', focusMode: 'manual' });
    if (note) note.textContent = 'Lock sent to the iPhone. iOS may ignore it; if the picture still pumps, keep the light steady instead.';
    return;
  }
  const caps = tr?.getCapabilities?.() || {}, adv = {};
  if (caps.exposureMode?.includes('manual')) adv.exposureMode = 'manual';
  if (caps.whiteBalanceMode?.includes('manual')) adv.whiteBalanceMode = 'manual';
  if (!Object.keys(adv).length) { if (note) note.textContent = t('ui.lock_unsupported'); return; }
  try { await tr.applyConstraints({ advanced: [adv] }); if (note) note.textContent = t('ui.locked'); }
  catch { if (note) note.textContent = t('ui.lock_unsupported'); }
}
function renderResult(take) {
  const q = take.qc || {}, m = q.metrics || {}, el = $('#result'); el.hidden = false;
  let mediaHtml = '';
  if (take.kind === 'still' || take.kind === 'plate') mediaHtml = `<img src="${media(take.file)}">`;
  else if (take.kind === 'clip') mediaHtml = `<video controls src="${media(m.mp4 ? take.file.replace(/[^/]+$/, m.mp4) : take.file)}"></video>`;
  else mediaHtml = `<audio controls src="${media(take.file)}"></audio>`;
  const facts = [];
  if (m.face_lum != null) facts.push(`${t('ui.face_exposure')} ${Math.round(m.face_lum)}`);
  if (m.sharp != null) facts.push(`${t('ui.sharpness')} ${Math.round(m.sharp)}`);
  if (m.speech_db != null) facts.push(`voice ${m.speech_db} dBFS · SNR ${m.snr} dB`);
  if (m.room_db != null) facts.push(`room ${m.room_db} dBFS`);
  if (m.match != null) facts.push(`script match ${Math.round(m.match * 100)}%`);
  if (m.duration != null) facts.push(`${m.duration}s`);
  el.innerHTML = `<div class="verdict ${q.verdict}">${t('ui.verdict.' + q.verdict)} · ${q.score ?? ''}</div>
    ${(q.issues || []).length ? `<ul>${q.issues.map((i) => `<li class="${i.sev === 'bad' ? 'retake' : 'ok'}">${t('issue.' + i.code)}</li>`).join('')}</ul>` : ''}
    <div class="muted small">${facts.join(' · ')}</div>${mediaHtml}
    ${m.heard ? `<div class="heard">“${m.heard}”</div>` : ''}${m.whisper_error ? `<div class="heard">whisper: ${m.whisper_error}</div>` : ''}`;
}
function renderTakes(st) {
  const ts = S.sess.steps[st.id]?.takes || [];
  $('#takes').innerHTML = ts.map((x, i) => `<span class="tk ${x.kept ? 'kept' : ''}" data-f="${x.file}">#${i + 1} ${x.qc?.verdict || ''} ${x.qc?.score ?? ''}${x.kept ? ' ✓' : ''}</span>`).join('');
  $('#takes').querySelectorAll('.tk').forEach((el) => {
    el.onclick = async () => {
      const x = ts.find((y) => y.file === el.dataset.f); renderResult(x);
      const body = x.kept ? { discard: x.file } : { keep: x.file };
      const r = await api.post(`/api/session/${S.sess.id}/step/${encodeURIComponent(st.id)}`, body);
      S.sess.steps[st.id] = { ...S.sess.steps[st.id], ...r }; renderTakes(st); renderStepList();
    };
  });
}

// ------------------------------------------------------------------ library view
async function showLibrary() {
  const idx = await api.get('/api/library');
  const groups = {};
  for (const it of idx.items) (groups[it.kind] ??= []).push(it);
  const one = (it) => {
    const src = `/media/${it.file.split('/').slice(1).join('/')}`;
    const mp4 = it.mp4 ? `/media/${it.mp4.split('/').slice(1).join('/')}` : null;
    const m = it.kind === 'still' || it.kind === 'plate' ? `<img loading="lazy" src="${src}">`
      : it.kind === 'clip' ? `<video controls preload="none" src="${mp4 || src}"></video>` : `<audio controls preload="none" src="${src}"></audio>`;
    const tags = Object.entries(it.tags || {}).map(([k, v]) => `${k}:${v}`).join(' · ');
    return `<div class="it">${m}<div><b>${it.step}</b> · ${it.score ?? ''}</div><div class="muted">${tags}</div></div>`;
  };
  $('#libGrid').innerHTML = Object.entries(groups).map(([k, items]) => `<h3>${k} (${items.length})</h3>${items.map(one).join('')}`).join('')
    || '<p class="muted">—</p>';
}
function tab(which) {
  $('#tabStudio').classList.toggle('on', which === 'studio'); $('#tabLib').classList.toggle('on', which === 'lib');
  $('#libView').hidden = which !== 'lib';
  $('#studioView').hidden = which !== 'studio' || !S.sess;
  $('#startView').hidden = which !== 'studio' || !!S.sess;
  if (which === 'lib') showLibrary();
}

// ------------------------------------------------------------------ start
async function begin(sess) {
  S.sess = sess;
  S.plan = await api.get(`/api/plan/${encodeURIComponent(sess.plan)}`);
  S.script = await api.get(`/api/script/${encodeURIComponent(sess.script_lang || 'en')}`).catch(() => null);
  if (sess.devices?.baseline) S.baseline = sess.devices.baseline;
  $('#startView').hidden = true; $('#studioView').hidden = false;
  director('…', false);
  await ensurePermission();
  let camId = null;
  try { camId = localStorage.getItem('selfcast.cam'); } catch {}
  const { cams, mics } = await listDevices();
  if (new URLSearchParams(location.search).get('cam') === IPHONE) camId = IPHONE;
  if (camId !== IPHONE && !cams.some((c) => c.deviceId === camId)) camId = cams[0]?.deviceId;
  try { if (camId) await openCamera(camId); } catch (e) { director(t('ui.no_camera') + ' ' + e.message); }
  pickMics(mics);
  try { await openMic(S.mic.voice); } catch (e) { console.warn('mic', e); director('Microphone blocked: ' + e.message + '. Allow the mic for this page (lock icon in the address bar) and press Refresh devices.'); }
  if (!S.face) { try { await initVision(); } catch (e) { console.error(e); director('Face tracking failed to load: ' + e.message); } }
  updateSessInfo();
  let first = S.plan.steps.findIndex((st) => !(sess.steps[st.id]?.done || sess.steps[st.id]?.skipped));
  // Sessions saved before the voice/clip mic split have no mics recorded: send them back to the devices step once.
  const devIdx = S.plan.steps.findIndex((st) => st.kind === 'devices');
  if (devIdx >= 0 && sess.steps[S.plan.steps[devIdx].id]?.done && !sess.devices?.voice_mic) first = devIdx;
  go(first < 0 ? 0 : first);
  requestAnimationFrame(loop);
}

async function init() {
  let lang = 'en'; try { lang = localStorage.getItem('selfcast.lang') || 'en'; } catch {}
  S.cfg = await api.get('/api/config');
  const langs = S.cfg.ui_langs.length ? S.cfg.ui_langs : ['en'];
  $('#uiLang').innerHTML = langs.map((l) => `<option value="${l}">${l}</option>`).join('');
  if (!langs.includes(lang)) lang = 'en';
  $('#uiLang').value = lang;
  await loadLang(lang);
  $('#uiLang').onchange = async (e) => { await loadLang(e.target.value); if (S.sess) api.post(`/api/session/${S.sess.id}/set`, { ui_lang: S.lang }); };
  const ps = S.cfg.plans.filter((p) => !p.error);
  $('#planSel').innerHTML = ps.map((p) => `<option value="${p.name}">${tx(p.title) || p.name} · ${p.steps} · ~${p.minutes || '?'} min</option>`).join('');
  const about = () => { const p = ps.find((x) => x.name === $('#planSel').value); $('#planAbout').textContent = p?.about || ''; };
  $('#planSel').onchange = about; about();
  $('#scriptSel').innerHTML = S.cfg.script_langs.map((l) => `<option value="${l}">${l}</option>`).join('');
  $('#whisperState').textContent = `${t('ui.whisper')}: ${S.cfg.whisper.state}${S.cfg.whisper.error ? ' · ' + S.cfg.whisper.error : ''}`;
  const sessions = await api.get('/api/sessions');
  $('#sessList').innerHTML = sessions.map((s) => `<li><span>${s.id}<br><span class="muted small">${s.label || ''} · ${s.done}/${s.total}</span></span><button data-id="${s.id}">${t('ui.resume')}</button></li>`).join('');
  $('#sessList').querySelectorAll('button').forEach((b) => { b.onclick = async () => begin(await api.get(`/api/session/${b.dataset.id}`)); });
  $('#startBtn').onclick = async () => {
    const sess = await api.post('/api/session', { plan: $('#planSel').value, ui_lang: S.lang, script_lang: $('#scriptSel').value,
      outfit: $('#outfitIn').value.trim() || 'outfit-1', label: $('#labelIn').value.trim() });
    begin(sess);
  };
  $('#actBtn').onclick = action; $('#nextBtn').onclick = accept; $('#skipBtn').onclick = skip;
  $('#retakeBtn').onclick = retake; $('#backBtn').onclick = () => go(S.idx - 1);
  $('#stepList').onclick = (e) => { const li = e.target.closest('li[data-i]'); if (li) go(+li.dataset.i); };
  $('#tabStudio').onclick = () => tab('studio'); $('#tabLib').onclick = () => tab('lib');
  document.addEventListener('keydown', (e) => {
    if (!S.sess || $('#studioView').hidden) return;
    if (document.activeElement?.tagName === 'INPUT' && e.code === 'Enter') { e.preventDefault(); document.activeElement.blur(); accept(); return; }
    if (['INPUT', 'SELECT', 'TEXTAREA'].includes(document.activeElement?.tagName)) return;
    if (e.code === 'Space') { e.preventDefault(); action(); }
    else if (e.code === 'Enter') { e.preventDefault(); accept(); }
    else if (e.key === 'r' || e.key === 'R') retake();
    else if (e.key === 's' || e.key === 'S') skip();
    else if (e.key === 'b' || e.key === 'B') go(S.idx - 1);
    else if (e.key === 'm' || e.key === 'M') { $('#voiceOn').checked = !$('#voiceOn').checked; speechSynthesis.cancel(); }
  });
  speechSynthesis.getVoices();
  window.__selfcast = S; // for debugging in the console
  setInterval(async () => { // whisper status while it downloads/loads
    if (S.sess) return;
    const c = await api.get('/api/config'); $('#whisperState').textContent = `${t('ui.whisper')}: ${c.whisper.state}${c.whisper.error ? ' · ' + c.whisper.error : ''}`;
  }, 5000);
}
init();
