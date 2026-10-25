#!/usr/bin/env node
// tts-gemini-groq.mjs — Gemini TTS + Groq word timestamps.
// Supports both standalone usage (any directory, direct text/file input)
// and HyperFrames audio engine project workflows (<project>/audio_request.json).
//
// Standalone:
//   node tts-gemini-groq.mjs --text "Xin chào" --out output.wav
//   node tts-gemini-groq.mjs --file script.txt --out-dir ./audio
//
// Project mode:
//   node tts-gemini-groq.mjs --project path/to/project [flags]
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
  console.error(`✗ tts-gemini-groq: ${msg}`);
  process.exit(1);
};
const r3 = (x) => Number(x.toFixed(3));

const HELP = `tts-gemini-groq — Gemini voice, Groq word timings, standalone & engine-shaped metadata

Usage:
  # Standalone text:
  node tts-gemini-groq.mjs --text "Xin chào các bạn." --out speech.wav
  node tts-gemini-groq.mjs --text "Dòng 1\\nDòng 2" --voice-dir ./dist

  # Standalone file:
  node tts-gemini-groq.mjs --file script.txt --voice-dir ./voices

  # HyperFrames / Project mode:
  node tts-gemini-groq.mjs --project <dir> [flags]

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
  --voice <id>        override voice (default: Kore, Achird, Aoede, Puck, Charon, Fenrir)
  --tts-model <id>    override model (default: gemini-3.8-flash-tts)
  --lang <code>       Groq STT language code (default: vi)
  --style <text>      delivery style instruction for speech
  --provider gemini   accepted; Gemini is the primary engine
  -h, --help          show this help message

Environment:
  GEMINI_API_KEY (or GOOGLE_API_KEY), GROQ_API_KEY, GEMINI_TTS_VOICE,
  GROQ_STT_MODEL, TTS_CONCURRENCY

  Loaded automatically from:
  1. Process environment (OS variables)
  2. --env <path>
  3. .env in current/parent directories (up to 6 levels)
  4. Skill-level .env (.agents/skills/gemini-voiceover/.env)
  5. Global user .env (~/.agents/.env, ~/.gemini-voiceover/.env, ~/.env)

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

  // Walk up from target directory
  let dir = path.resolve(startDir);
  for (let i = 0; i < 6; i++) {
    parseEnvFile(path.join(dir, '.env'));
    const parent = path.dirname(dir);
    if (parent === dir) break;
    dir = parent;
  }

  // Walk up from current working directory if different
  let cwd = process.cwd();
  if (cwd !== startDir) {
    for (let i = 0; i < 6; i++) {
      parseEnvFile(path.join(cwd, '.env'));
      const parent = path.dirname(cwd);
      if (parent === cwd) break;
      cwd = parent;
    }
  }

  // Check skill directory .env
  const skillDir = path.resolve(__dirname, '..');
  parseEnvFile(path.join(skillDir, '.env'));

  // Global user configs
  const home = os.homedir();
  if (home) {
    parseEnvFile(path.join(home, '.agents', '.env'));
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
  provider: 'gemini',
  lang: flag('lang', 'vi'),
  tts_model: flag('tts-model', 'gemini-3.8-flash-tts'),
  voice: flag('voice', process.env.GEMINI_TTS_VOICE || 'Kore'),
  style: flag('style', undefined),
  lines: [],
};

let isStandaloneText = false;
let singleWavOut = null;

if (textArg !== null) {
  isStandaloneText = true;
  const rawLines = textArg
    .split(/\r?\n|\\n/)
    .map((s) => s.trim())
    .filter(Boolean);
  request.lines = rawLines.map((t, idx) => ({
    id: String(idx + 1).padStart(2, '0'),
    text: t,
    style: flag('style', undefined),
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
            : { id: String(item.id || idx + 1).padStart(2, '0'), text: item.text, style: item.style },
        );
      } else if (typeof parsed === 'object') {
        request = { ...request, ...parsed };
      }
    } catch (e) {
      die(`failed to parse JSON file ${fileAbs}: ${e.message}`);
    }
  } else {
    // Plain text lines
    const rawLines = content
      .split(/\r?\n/)
      .map((s) => s.trim())
      .filter(Boolean);
    request.lines = rawLines.map((t, idx) => ({
      id: String(idx + 1).padStart(2, '0'),
      text: t,
      style: flag('style', undefined),
    }));
  }
} else {
  // Project request mode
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
} else {
  if (customOut) {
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
}

if (flag('voice-dir', null)) {
  voiceDir = path.resolve(flag('voice-dir'));
}

const onlyIds = new Set(flag('only', '').split(',').map((s) => s.trim()).filter(Boolean));
const force = has('force');
const concurrency = Math.max(1, Number(process.env.TTS_CONCURRENCY) || 2);

const provider = flag('provider', request.provider || 'gemini');
if (provider !== 'gemini' && provider !== 'auto') {
  die(`this script is Gemini-only; got provider "${provider}"`);
}

const lang = flag('lang', request.lang || 'vi');
const model = flag('tts-model', request.tts_model || 'gemini-3.8-flash-tts');
const voice = flag('voice', request.voice || process.env.GEMINI_TTS_VOICE || 'Kore');
const geminiKey = process.env.GEMINI_API_KEY || process.env.GOOGLE_API_KEY;
const groqKey = process.env.GROQ_API_KEY;
const groqModel = process.env.GROQ_STT_MODEL || 'whisper-large-v3-turbo';

if (!geminiKey) {
  die(
    'GEMINI_API_KEY (or GOOGLE_API_KEY) is not set.\n' +
    '  Set it in environment or in a .env file:\n' +
    '  - Project .env: ./.env\n' +
    '  - Global .env: ~/.agents/.env or ~/.gemini-voiceover/.env',
  );
}
if (!groqKey) {
  die(
    'GROQ_API_KEY is not set.\n' +
    '  Set it in environment or in a .env file:\n' +
    '  - Project .env: ./.env\n' +
    '  - Global .env: ~/.agents/.env or ~/.gemini-voiceover/.env',
  );
}

const allLines = (Array.isArray(request.lines) ? request.lines : []).filter((l) =>
  String(l.text ?? '').trim(),
);
const lines = onlyIds.size
  ? allLines.filter((l) => onlyIds.has(String(l.id)))
  : allLines;
if (!lines.length) die('no lines to synthesize (check "lines" and --only)');

// ── Gemini TTS API ───────────────────────────────────────────────────────────
const PCM_RATE = /(?:^|;\s*)rate=(\d+)/i;

function pcmToWav(pcm, mime) {
  const rate = Number(PCM_RATE.exec(mime)?.[1]);
  if (!Number.isInteger(rate) || rate < 8000 || rate > 96000 || pcm.length % 2) {
    throw new Error(`unsupported Gemini PCM format (${mime})`);
  }
  const h = Buffer.alloc(44);
  h.write('RIFF');
  h.writeUInt32LE(36 + pcm.length, 4);
  h.write('WAVEfmt ', 8);
  h.writeUInt32LE(16, 16);
  h.writeUInt16LE(1, 20);
  h.writeUInt16LE(1, 22);
  h.writeUInt32LE(rate, 24);
  h.writeUInt32LE(rate * 2, 28);
  h.writeUInt16LE(2, 32);
  h.writeUInt16LE(16, 34);
  h.write('data', 36);
  h.writeUInt32LE(pcm.length, 40);
  return Buffer.concat([h, pcm]);
}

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

async function synthesizeGemini({ text, style, outAbs }) {
  const modern = model.startsWith('gemini-3.8-');
  const content = { type: 'text', text };
  if (modern) {
    if (style) content.annotations = [{ type: 'speech_metadata', style }];
  } else if (style) {
    content.text = `Read the following text with this delivery: ${style}\n\n${text}`;
  }

  const body = JSON.stringify({
    model,
    input: [{ type: 'user_input', content: [content] }],
    response_format: modern ? { type: 'audio', mime_type: 'audio/wav' } : { type: 'audio' },
    generation_config: { speech_config: [{ voice }] },
    store: false,
  });

  const res = await fetch('https://generativelanguage.googleapis.com/v1beta/interactions', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'x-goog-api-key': geminiKey },
    signal: AbortSignal.timeout(120_000),
    body,
  });
  const raw = await res.text();
  if (!res.ok) {
    const err = new Error(`Gemini TTS HTTP ${res.status}: ${raw.slice(0, 300)}`);
    err.retryable = res.status === 429 || res.status >= 500;
    const ra = Number(res.headers.get('retry-after'));
    if (Number.isFinite(ra) && ra > 0) err.retryAfterMs = ra * 1000;
    throw err;
  }

  const payload = JSON.parse(raw);
  if (payload.status !== 'completed') {
    throw new Error(`Gemini TTS did not complete (${payload.status ?? 'missing status'})`);
  }
  const audio = (payload.steps ?? [])
    .filter((s) => s.type === 'model_output')
    .flatMap((s) => s.content ?? [])
    .filter((p) => p.type === 'audio');
  if (audio.length !== 1 || !audio[0].data) {
    throw new Error('Gemini TTS returned no single audio block');
  }

  let bytes = Buffer.from(audio[0].data, 'base64');
  const mime = audio[0].mime_type ?? 'audio/wav';
  if (/^audio\/l16(?:;|$)/i.test(mime)) bytes = pcmToWav(bytes, mime);
  else if (mime !== 'audio/wav') throw new Error(`Gemini TTS returned unsupported format ${mime}`);

  fs.mkdirSync(path.dirname(outAbs), { recursive: true });
  fs.writeFileSync(outAbs, bytes);
}

// ── Groq STT Transcription ──────────────────────────────────────────────────
async function groqWords(absPath) {
  const form = new FormData();
  form.append('file', new Blob([fs.readFileSync(absPath)], { type: 'audio/wav' }), path.basename(absPath));
  form.append('model', groqModel);
  form.append('language', lang);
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
    const err = new Error(`Groq HTTP ${res.status}: ${raw.slice(0, 300)}`);
    err.retryable = res.status === 429 || res.status >= 500;
    const ra = Number(res.headers.get('retry-after'));
    if (Number.isFinite(ra) && ra > 0) err.retryAfterMs = ra * 1000;
    throw err;
  }
  const data = JSON.parse(raw);
  return {
    duration: typeof data.duration === 'number' ? data.duration : null,
    words: (data.words ?? [])
      .filter((w) => typeof w.word === 'string' && isFinite(w.start) && isFinite(w.end))
      .map((w) => ({ text: w.word.trim(), start: r3(w.start), end: r3(w.end) }))
      .filter((w) => w.text),
  };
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

  if (fs.existsSync(abs) && !force) {
    console.error(`  ♻ ${id}: reusing ${rel} (pass --force to regenerate)`);
  } else {
    await withRetry(`tts ${id}`, () =>
      synthesizeGemini({ text, style: line.style ?? request.style, outAbs: abs }),
    );
    console.error(`  ♪ ${id}: ${rel}`);
  }

  const { duration, words } = await withRetry(`stt ${id}`, () => groqWords(abs));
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
  `· tts: gemini · model ${model} · voice ${voice} · lang ${lang} · ${lines.length} line(s)`,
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
  tts_provider: 'gemini',
  voice_id: voice,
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
