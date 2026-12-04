#!/usr/bin/env node
// voiceover.mjs — 9Router TTS + 9Router STT word timestamps.
// Supports both standalone usage (any directory, direct text/file input)
// and HyperFrames audio engine project workflows (<project>/audio_request.json).
//
// Standalone:
//   node voiceover.mjs --text "Xin chào" --out output.wav
//   node voiceover.mjs --file script.txt --voice-dir ./voices
//
// Project mode:
//   node voiceover.mjs --project path/to/project [flags]
//
// Run with --help for all options.

import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const argv = process.argv.slice(2);
const flag = (name, def) => {
  const i = argv.indexOf(`--${name}`);
  return i >= 0 && i + 1 < argv.length ? argv[i + 1] : def;
};
const has = (name) => argv.includes(`--${name}`);
const die = (msg) => {
  console.error(`✗ voiceover: ${msg}`);
  process.exit(1);
};
const r3 = (x) => Number(x.toFixed(3));

const HELP = `voiceover — 9Router TTS + STT word timings, standalone & HyperFrames metadata

Usage:
  # Standalone text:
  node voiceover.mjs --text "Xin chào các bạn." --out speech.wav
  node voiceover.mjs --text "Dòng 1\\nDòng 2" --voice-dir ./dist

  # Standalone file:
  node voiceover.mjs --file script.txt --voice-dir ./voices

  # HyperFrames / Project mode:
  node voiceover.mjs --project <dir> [flags]

Flags:
  --text <string>     direct text to synthesize (single or multi-line)
  --file <path>       read text lines from .txt or structured JSON
  --project <dir>     project root holding audio_request.json (default: current directory)
  --request <path>    request JSON file (default: <project>/audio_request.json)
  --out <path>        destination (.wav for single line, or .json for metadata)
  --voice-dir <dir>   output directory for wav files (default: <project>/assets/voice or ./assets/voice)
  --env <path>        path to explicit .env file to load
  --only 01,03        regenerate only these IDs; preserve others
  --force             re-synthesize even if destination wav already exists
  --model <id>        9Router TTS model/voice ID (required unless in audio_request.json)
  --tts-model <id>    alias for --model
  --voice <id>        override voice (e.g. JBFqnCBsd6RMkjVDRZzb, or full provider/voice ID)
  --stt-model <id>    9Router STT model ID (required unless --no-stt or in audio_request.json)
  --lang <code>       STT language code (default: vi)
  --no-stt            skip STT transcription (audio + duration only, words: [])
  -h, --help          show this help message

Environment:
  NINEROUTER_URL (default: http://localhost:20128), NINEROUTER_KEY (optional),
  NINEROUTER_TTS_MODEL, NINEROUTER_STT_MODEL, TTS_CONCURRENCY

  Loaded automatically from:
  1. Process environment (OS variables)
  2. --env <path>
  3. .env in current/parent directories (up to 6 levels)
  4. Skill-level .env (.agents/skills/voiceover/.env)
  5. Global user .env (~/.agents/.env, ~/.voiceover/.env, ~/.gemini-voiceover/.env, ~/.env)

Exit: 0 when successful; 1 on failure.`;

if (has('help') || argv.includes('-h')) {
  console.log(HELP);
  process.exit(0);
}

// ── Environment Loading ──────────────────────────────────────────────────────
function parseEnvFile(filePath) {
  if (!fs.existsSync(filePath)) return false;
  try {
    const content = fs.readFileSync(filePath, 'utf8');
    for (const raw of content.split(/\r?\n/)) {
      let line = raw.trim();
      if (!line || line.startsWith('#')) continue;
      if (line.startsWith('export ')) line = line.slice(7).trim();
      const eq = line.indexOf('=');
      if (eq < 1) continue;
      const key = line.slice(0, eq).trim();
      let val = line.slice(eq + 1).trim();
      if (val.startsWith('"') || val.startsWith("'")) {
        const quote = val[0];
        const end = val.indexOf(quote, 1);
        val = end > 0 ? val.slice(1, end) : val.slice(1);
      }
      if (!(key in process.env)) process.env[key] = val;
    }
    return true;
  } catch {
    return false;
  }
}

function loadEnv(startDir, customEnv) {
  if (customEnv) {
    parseEnvFile(path.resolve(customEnv));
  }

  let dir = path.resolve(startDir);
  for (let i = 0; i < 6; i++) {
    parseEnvFile(path.join(dir, '.env'));
    const parent = path.dirname(dir);
    if (parent === dir) break;
    dir = parent;
  }

  let cwd = process.cwd();
  if (cwd !== startDir) {
    for (let i = 0; i < 6; i++) {
      parseEnvFile(path.join(cwd, '.env'));
      const parent = path.dirname(cwd);
      if (parent === cwd) break;
      cwd = parent;
    }
  }

  const skillDir = path.resolve(__dirname, '..');
  parseEnvFile(path.join(skillDir, '.env'));

  const home = os.homedir();
  if (home) {
    parseEnvFile(path.join(home, '.agents', '.env'));
    parseEnvFile(path.join(home, '.voiceover', '.env'));
    parseEnvFile(path.join(home, '.gemini-voiceover', '.env'));
    parseEnvFile(path.join(home, '.gemini', '.env'));
    parseEnvFile(path.join(home, '.env'));
  }
}

// ── Parse Arguments & Input Resolution ───────────────────────────────────────
const customProject = flag('project', null);
const projectDir = customProject ? path.resolve(customProject) : process.cwd();
const customEnv = flag('env', null);
loadEnv(projectDir, customEnv);

const textArg = flag('text', null);
const fileArg = flag('file', null);
const customRequest = flag('request', null);
const customOut = flag('out', null);

let request = {
  lang: flag('lang', 'vi'),
  lines: [],
};

let singleWavOut = null;

if (textArg !== null) {
  const rawLines = textArg
    .split(/\r?\n|\\n/)
    .map((s) => s.trim())
    .filter(Boolean);
  request.lines = rawLines.map((t, idx) => ({
    id: String(idx + 1).padStart(2, '0'),
    text: t,
  }));

  if (customOut && customOut.toLowerCase().endsWith('.wav') && request.lines.length === 1) {
    singleWavOut = path.resolve(customOut);
  }
} else if (fileArg !== null) {
  const fileAbs = path.resolve(fileArg);
  if (!fs.existsSync(fileAbs)) die(`input file not found at ${fileAbs}`);
  const content = fs.readFileSync(fileAbs, 'utf8');

  if (fileAbs.endsWith('.json')) {
    try {
      const parsed = JSON.parse(content);
      if (Array.isArray(parsed)) {
        request.lines = parsed.map((item, idx) =>
          typeof item === 'string'
            ? { id: String(idx + 1).padStart(2, '0'), text: item }
            : { id: String(item.id || idx + 1).padStart(2, '0'), text: item.text, model: item.model, voice: item.voice },
        );
      } else if (typeof parsed === 'object') {
        request = { ...request, ...parsed };
      }
    } catch (e) {
      die(`failed to parse JSON file ${fileAbs}: ${e.message}`);
    }
  } else {
    const rawLines = content
      .split(/\r?\n/)
      .map((s) => s.trim())
      .filter(Boolean);
    request.lines = rawLines.map((t, idx) => ({
      id: String(idx + 1).padStart(2, '0'),
      text: t,
    }));
  }
} else {
  const requestPath = path.resolve(customRequest || path.join(projectDir, 'audio_request.json'));
  if (fs.existsSync(requestPath)) {
    try {
      request = { ...request, ...JSON.parse(fs.readFileSync(requestPath, 'utf8')) };
    } catch (e) {
      die(`audio_request.json parse error at ${requestPath}: ${e.message}`);
    }
  } else {
    die(
      `No input found. Provide:\n  --text "..." to speak directly\n  --file <path> to read from file\n  --project <dir> pointing to a folder with audio_request.json\n\nRun with --help for examples.`,
    );
  }
}

// Destination paths
let outPath;
let voiceDir;

if (singleWavOut) {
  outPath = path.join(path.dirname(singleWavOut), `${path.parse(singleWavOut).name}_meta.json`);
  voiceDir = path.dirname(singleWavOut);
} else if (customOut) {
  const resolvedOut = path.resolve(customOut);
  if (resolvedOut.toLowerCase().endsWith('.json')) {
    outPath = resolvedOut;
    voiceDir = path.resolve(flag('voice-dir', path.join(path.dirname(resolvedOut), 'assets/voice')));
  } else {
    outPath = path.join(resolvedOut, 'audio_meta.json');
    voiceDir = path.resolve(flag('voice-dir', path.join(resolvedOut, 'assets/voice')));
  }
} else {
  outPath = path.resolve(path.join(projectDir, 'audio_meta.json'));
  voiceDir = path.resolve(projectDir, flag('voice-dir', 'assets/voice'));
}

if (flag('voice-dir', null)) {
  voiceDir = path.resolve(flag('voice-dir'));
}

const onlyIds = new Set(flag('only', '').split(',').map((s) => s.trim()).filter(Boolean));
const force = has('force');
const noStt = has('no-stt');
const concurrency = Math.max(1, Number(process.env.TTS_CONCURRENCY) || 2);

const ninerouterUrl = (process.env.NINEROUTER_URL || 'http://localhost:20128').replace(/\/+$/, '');
const ninerouterKey = process.env.NINEROUTER_KEY || '';
const groqKey = (process.env.GROQ_API_KEY || '').split(',')[0].trim();
const groqDirectModel = process.env.GROQ_STT_MODEL || 'whisper-large-v3-turbo';
const lang = flag('lang', request.lang || 'vi');
const sttModel = flag('stt-model', request.stt_model || process.env.NINEROUTER_STT_MODEL || null);

if (!noStt && !sttModel) {
  die(
    'STT mode is required (no default). Pass --stt-model <id> (e.g. groq/whisper-large-v3-turbo) or --no-stt.',
  );
}
if (!noStt && /^(?:el|elevenlabs)\//i.test(sttModel)) {
  die(`ElevenLabs (${sttModel}) is reserved for TTS only; use a Whisper STT model (e.g. groq/whisper-large-v3-turbo) or --no-stt`);
}

function resolveTtsModel(baseModel, voiceOverride) {
  if (!voiceOverride) return baseModel;
  if (voiceOverride.includes('/')) return voiceOverride;
  const parts = baseModel.split('/');
  if (parts.length === 2 && !baseModel.startsWith('edge-tts/') && !baseModel.startsWith('google-tts/')) {
    return `${baseModel}/${voiceOverride}`;
  }
  return `${parts[0]}/${voiceOverride}`;
}

const baseTtsModel = flag(
  'model',
  flag('tts-model', request.tts_model || request.model || process.env.NINEROUTER_TTS_MODEL || null),
);
const defaultVoice = flag('voice', request.voice || null);
const ttsModel = baseTtsModel
  ? resolveTtsModel(baseTtsModel, defaultVoice)
  : defaultVoice && defaultVoice.includes('/')
    ? defaultVoice
    : null;

if (!ttsModel) {
  die(
    `TTS model is required (no default). Pass --model <provider/model> (or set tts_model in audio_request.json).\n  Discover models: ${ninerouterUrl}/v1/models/tts`,
  );
}

const allLines = (Array.isArray(request.lines) ? request.lines : []).filter((l) =>
  String(l.text ?? '').trim(),
);
const lines = onlyIds.size
  ? allLines.filter((l) => onlyIds.has(String(l.id)))
  : allLines;
if (!lines.length) die('no lines to synthesize (check "lines" and --only)');

// ── Retry Helper ─────────────────────────────────────────────────────────────
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const MAX_RETRY_WAIT_MS = 60_000;

async function withRetry(label, fn, attempts = 4) {
  let last;
  for (let i = 0; i < attempts; i++) {
    try {
      return await fn();
    } catch (e) {
      last = e;
      const retryable = e?.retryable !== false;
      if (!retryable || i === attempts - 1) break;
      const wait = e?.retryAfterMs ?? 1200 * 2 ** i;
      if (wait > MAX_RETRY_WAIT_MS) break;
      console.error(`  ↻ ${label}: ${e.message} — retry in ${Math.round(wait / 1000)}s`);
      await sleep(wait);
    }
  }
  throw last;
}

function authHeaders(extra = {}) {
  const headers = { ...extra };
  if (ninerouterKey) headers.Authorization = `Bearer ${ninerouterKey}`;
  return headers;
}

// ── Audio Conversion ─────────────────────────────────────────────────────────
function convertToWav(rawBytes, contentType, outAbs) {
  fs.mkdirSync(path.dirname(outAbs), { recursive: true });
  const isWav =
    /audio\/(?:x-)?wav/i.test(contentType) ||
    (rawBytes.length >= 12 && rawBytes.subarray(0, 4).toString('ascii') === 'RIFF');

  if (isWav) {
    fs.writeFileSync(outAbs, rawBytes);
    return;
  }

  let ext = '.mp3';
  if (/ogg/i.test(contentType)) ext = '.ogg';
  else if (/flac/i.test(contentType)) ext = '.flac';
  else if (/aac|mp4|m4a/i.test(contentType)) ext = '.m4a';

  const tmpPath = `${outAbs}.${process.pid}.${Date.now()}.tmp${ext}`;
  fs.writeFileSync(tmpPath, rawBytes);
  try {
    const r = spawnSync(
      'ffmpeg',
      ['-y', '-loglevel', 'error', '-i', tmpPath, '-acodec', 'pcm_s16le', outAbs],
      { encoding: 'utf8' },
    );
    if (r.error) throw new Error(`ffmpeg failed to start: ${r.error.message}`);
    if (r.status !== 0) throw new Error(`ffmpeg conversion failed: ${(r.stderr || '').trim()}`);
  } finally {
    if (fs.existsSync(tmpPath)) fs.unlinkSync(tmpPath);
  }
}

// ── 9Router TTS API ──────────────────────────────────────────────────────────
async function synthesize9Router({ text, modelId, outAbs }) {
  const res = await fetch(`${ninerouterUrl}/v1/audio/speech`, {
    method: 'POST',
    headers: authHeaders({ 'Content-Type': 'application/json' }),
    signal: AbortSignal.timeout(120_000),
    body: JSON.stringify({ model: modelId, input: text }),
  });

  if (!res.ok) {
    const raw = await res.text();
    const err = new Error(`9Router TTS HTTP ${res.status}: ${raw.slice(0, 300)}`);
    err.retryable = res.status === 429 || res.status >= 500;
    const ra = Number(res.headers.get('retry-after'));
    if (Number.isFinite(ra) && ra > 0) err.retryAfterMs = ra * 1000;
    throw err;
  }

  const contentType = res.headers.get('content-type') || '';
  const bytes = Buffer.from(await res.arrayBuffer());
  if (!bytes.length) throw new Error('9Router TTS returned empty audio');
  convertToWav(bytes, contentType, outAbs);
}

// ── 9Router STT Transcription (with direct Groq fallback) ───────────────────
function parseSttResponse(data) {
  return {
    duration: typeof data.duration === 'number' ? data.duration : null,
    words: (data.words ?? [])
      .filter((w) => typeof w.word === 'string' && isFinite(w.start) && isFinite(w.end))
      .map((w) => ({ text: w.word.trim(), start: r3(w.start), end: r3(w.end) }))
      .filter((w) => w.text),
  };
}

async function transcribeDirectGroq(absPath) {
  const form = new FormData();
  form.append('file', new Blob([fs.readFileSync(absPath)], { type: 'audio/wav' }), path.basename(absPath));
  form.append('model', groqDirectModel);
  if (lang) form.append('language', lang);
  form.append('response_format', 'verbose_json');
  form.append('temperature', '0');
  form.append('timestamp_granularities[]', 'word');
  form.append('timestamp_granularities[]', 'segment');

  const res = await fetch('https://api.groq.com/openai/v1/audio/transcriptions', {
    method: 'POST',
    headers: { Authorization: `Bearer ${groqKey}` },
    signal: AbortSignal.timeout(120_000),
    body: form,
  });

  const raw = await res.text();
  if (!res.ok) {
    const err = new Error(`Groq STT HTTP ${res.status}: ${raw.slice(0, 300)}`);
    err.retryable = res.status === 429 || res.status >= 500;
    const ra = Number(res.headers.get('retry-after'));
    if (Number.isFinite(ra) && ra > 0) err.retryAfterMs = ra * 1000;
    throw err;
  }
  return parseSttResponse(JSON.parse(raw));
}

async function transcribe9Router(absPath) {
  const form = new FormData();
  form.append('file', new Blob([fs.readFileSync(absPath)], { type: 'audio/wav' }), path.basename(absPath));
  form.append('model', sttModel);
  if (lang) form.append('language', lang);
  form.append('response_format', 'verbose_json');
  form.append('temperature', '0');
  form.append('timestamp_granularities[]', 'word');
  form.append('timestamp_granularities[]', 'segment');

  try {
    const res = await fetch(`${ninerouterUrl}/v1/audio/transcriptions`, {
      method: 'POST',
      headers: authHeaders(),
      signal: AbortSignal.timeout(120_000),
      body: form,
    });

    const raw = await res.text();
    if (!res.ok) {
      if (groqKey && (res.status === 400 || res.status === 404 || res.status === 422)) {
        return await transcribeDirectGroq(absPath);
      }
      const err = new Error(`9Router STT HTTP ${res.status}: ${raw.slice(0, 300)}`);
      err.retryable = res.status === 429 || res.status >= 500;
      const ra = Number(res.headers.get('retry-after'));
      if (Number.isFinite(ra) && ra > 0) err.retryAfterMs = ra * 1000;
      throw err;
    }

    const parsed = parseSttResponse(JSON.parse(raw));
    if (!parsed.words.length && groqKey) {
      return await transcribeDirectGroq(absPath);
    }
    return parsed;
  } catch (e) {
    if (groqKey && e?.retryable === undefined) {
      return await transcribeDirectGroq(absPath);
    }
    throw e;
  }
}

// ── Duration Check ───────────────────────────────────────────────────────────
function ffprobeDuration(absPath) {
  const r = spawnSync(
    'ffprobe',
    ['-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', absPath],
    { encoding: 'utf8' },
  );
  const value = Number(String(r.stdout).trim());
  return Number.isFinite(value) && value > 0 ? value : null;
}

// ── Process Line ─────────────────────────────────────────────────────────────
async function runLine(line) {
  const id = String(line.id);
  const text = String(line.text).trim();
  const abs = singleWavOut ? singleWavOut : path.join(voiceDir, `${id}.wav`);
  const rel = path.relative(projectDir, abs).split(path.sep).join('/');
  const lineModel = line.model || resolveTtsModel(ttsModel, line.voice);

  if (fs.existsSync(abs) && !force) {
    console.error(`  ♻ ${id}: reusing ${rel} (pass --force to regenerate)`);
  } else {
    await withRetry(`tts ${id}`, () =>
      synthesize9Router({ text, modelId: lineModel, outAbs: abs }),
    );
    console.error(`  ♪ ${id}: ${rel}`);
  }

  let duration = null;
  let words = [];
  if (!noStt) {
    const stt = await withRetry(`stt ${id}`, () => transcribe9Router(abs));
    duration = stt.duration;
    words = stt.words;
  }

  const dur = ffprobeDuration(abs) ?? duration;
  if (!dur) throw new Error(`could not read duration of ${rel}`);

  return {
    id,
    path: rel,
    duration_s: r3(dur),
    words: words.map((w, i) => ({ id: `w${id}-${i + 1}`, ...w })),
  };
}

// ── Concurrency Runner ───────────────────────────────────────────────────────
async function mapWithConcurrency(items, limit, fn) {
  const results = new Array(items.length);
  let next = 0;
  const workers = Array.from({ length: Math.min(limit, items.length) }, async () => {
    while (next < items.length) {
      const i = next++;
      try {
        results[i] = { ok: true, value: await fn(items[i]) };
      } catch (e) {
        results[i] = { ok: false, id: String(items[i].id), error: e.message };
      }
    }
  });
  await Promise.all(workers);
  return results;
}

// ── Main Execution ───────────────────────────────────────────────────────────
console.error(
  `· voiceover: 9router (${ninerouterUrl}) · tts ${ttsModel} · stt ${noStt ? 'off' : sttModel} · lang ${lang} · ${lines.length} line(s)`,
);
const results = await mapWithConcurrency(lines, concurrency, runLine);

const fresh = [];
const anomalies = [];
for (const r of results) {
  if (r.ok) fresh.push(r.value);
  else anomalies.push(`line ${r.id}: ${r.error} — omitted`);
}

if (!fresh.length) {
  for (const a of anomalies) console.error(`  ✗ ${a}`);
  die('all lines failed');
}

// Merge into existing meta if present
let prev = {};
if (fs.existsSync(outPath)) {
  try {
    prev = JSON.parse(fs.readFileSync(outPath, 'utf8'));
  } catch (e) {
    die(`existing ${outPath} is not valid JSON (${e.message})`);
  }
}
if (!onlyIds.size && Array.isArray(prev.voices) && prev.voices.length) {
  console.error(`  ⚠ replacing ${prev.voices.length} existing voice record(s) in ${path.basename(outPath)}`);
}

const freshById = new Map(fresh.map((v) => [v.id, v]));
const previousById = new Map((prev.voices ?? []).map((v) => [String(v.id), v]));
const order = [];
for (const v of prev.voices ?? []) {
  const id = String(v.id);
  if (!order.includes(id)) order.push(id);
}
for (const l of allLines) {
  const id = String(l.id);
  if (!order.includes(id)) order.push(id);
}
const voices = order
  .map((id) => freshById.get(id) ?? previousById.get(id))
  .filter(Boolean);

const meta = {
  ...prev,
  tts_provider: '9router',
  tts_model: ttsModel,
  stt_model: noStt ? null : sttModel,
  voice_id: ttsModel,
  voices,
  total_duration_s: r3(voices.reduce((a, v) => a + (v.duration_s || 0), 0)),
};

fs.mkdirSync(path.dirname(outPath), { recursive: true });
fs.writeFileSync(outPath, JSON.stringify(meta, null, 2) + '\n', 'utf8');

if (singleWavOut) {
  console.error(`\n✓ Audio written directly to: ${singleWavOut}`);
  console.error(`✓ Metadata written to: ${outPath}`);
} else {
  console.error(`\n✓ ${fresh.length} voice(s) · ${meta.total_duration_s}s total → ${outPath}`);
  for (const v of fresh) console.error(`  ${v.id}: ${v.path} (${v.duration_s}s, ${v.words.length} words)`);
}

for (const a of anomalies) console.error(`  ✗ ${a}`);
if (anomalies.length) process.exitCode = 1;
