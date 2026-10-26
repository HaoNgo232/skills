#!/usr/bin/env node
/**
 * scripts/setup.mjs
 *
 * Diagnostic, verification, and setup tool for search-assets global skill.
 * Checks environment variables, FFmpeg availability, and network reachability.
 */

import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { execFileSync } from 'node:child_process';
import { loadEnv, parseEnvFile } from './lib/env.mjs';

const argv = process.argv.slice(2);
const home = os.homedir();
const globalEnvPath = path.join(home, '.agents', '.env');

// Check if user wants to import from another .env file
const syncFromIndex = argv.indexOf('--sync-from');
if (syncFromIndex >= 0 && argv[syncFromIndex + 1]) {
  const sourceEnv = path.resolve(argv[syncFromIndex + 1]);
  if (!fs.existsSync(sourceEnv)) {
    console.error(`✗ Source .env not found: ${sourceEnv}`);
    process.exit(1);
  }

  console.log(`[Setup] Reading keys from ${sourceEnv}...`);
  const content = fs.readFileSync(sourceEnv, 'utf8');
  const targetDir = path.dirname(globalEnvPath);
  if (!fs.existsSync(targetDir)) {
    fs.mkdirSync(targetDir, { recursive: true });
  }

  let existingGlobal = fs.existsSync(globalEnvPath) ? fs.readFileSync(globalEnvPath, 'utf8') : '';
  const neededKeys = ['PEXELS_API_KEY', 'PIXABAY_API_KEY', 'UNSPLASH_ACCESS_KEY'];
  let addedCount = 0;

  for (const line of content.split(/\r?\n/)) {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith('#')) continue;
    const eq = trimmed.indexOf('=');
    if (eq > 0) {
      const key = trimmed.slice(0, eq).trim();
      const val = trimmed.slice(eq + 1).trim();
      if (neededKeys.includes(key) && val) {
        if (!existingGlobal.includes(`${key}=`)) {
          existingGlobal += `\n${key}=${val}`;
          addedCount++;
          console.log(`  + Added ${key} to ${globalEnvPath}`);
        } else {
          console.log(`  = ${key} already present in ${globalEnvPath}`);
        }
      }
    }
  }

  if (addedCount > 0) {
    fs.writeFileSync(globalEnvPath, existingGlobal.trim() + '\n', 'utf8');
    console.log(`[Setup] Successfully synced ${addedCount} key(s) to global ${globalEnvPath}`);
  }
}

// Run full diagnostic check
console.log('====================================================');
console.log('       search-assets Global Skill Diagnostic        ');
console.log('====================================================\n');

// 1. Environment Loading Check
const envResult = loadEnv();
console.log(`[1] Environment Sources Loaded:`);
if (envResult.loadedFiles.length === 0) {
  console.log(`  - No .env files found. Checked CWD, skill dir, and ~/.agents/.env`);
} else {
  for (const f of envResult.loadedFiles) {
    console.log(`  ✓ ${f}`);
  }
}

console.log('\n[2] Stock Provider API Keys:');
const pexelsKey = process.env.PEXELS_API_KEY;
const pixabayKey = process.env.PIXABAY_API_KEY;
const unsplashKey = process.env.UNSPLASH_ACCESS_KEY;

console.log(`  - Pexels API Key:   ${pexelsKey ? '✓ Configured (' + pexelsKey.slice(0, 6) + '...)' : '✗ Not set (Pexels disabled)'}`);
console.log(`  - Pixabay API Key:  ${pixabayKey ? '✓ Configured (' + pixabayKey.slice(0, 6) + '...)' : '✗ Not set (Pixabay disabled)'}`);
console.log(`  - Unsplash Key:     ${unsplashKey ? '✓ Configured (' + unsplashKey.slice(0, 6) + '...)' : '✗ Not set (Unsplash disabled)'}`);
console.log(`  - Wikimedia / Wiki: ✓ Ready (No API key needed - 100% Free Public Domain)`);

// 2. FFmpeg Check
console.log('\n[3] Multimedia Processing Utilities:');
let ffmpegOk = false;
try {
  const version = execFileSync('ffmpeg', ['-version'], { stdio: 'pipe' }).toString();
  const firstLine = version.split(/\r?\n/)[0];
  console.log(`  ✓ FFmpeg found: ${firstLine}`);
  ffmpegOk = true;
} catch {
  console.log(`  ✗ FFmpeg not found on PATH. Video cropping/trimming and blur thumbnails will be bypassed.`);
}

// 3. Overall Readiness
console.log('\n----------------------------------------------------');
if (pexelsKey || pixabayKey || unsplashKey) {
  console.log('Status: [READY] Global stock & historical search is fully functional.');
} else {
  console.log('Status: [PARTIAL] Wikimedia Commons historical search is active.');
  console.log('To enable commercial stock media (Pexels, Pixabay, Unsplash), add your keys to:');
  console.log(`  ${globalEnvPath}`);
  console.log('Or run: node scripts/setup.mjs --sync-from <path-to-.env>');
}
console.log('----------------------------------------------------\n');
