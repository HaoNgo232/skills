import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';

/**
 * Parse a .env file and set process.env variables if not already set.
 */
export function parseEnvFile(filePath) {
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
      if (!(key in process.env)) {
        process.env[key] = val;
      }
    }
    return true;
  } catch {
    return false;
  }
}

/**
 * Multi-tier environment loader:
 * 1. Explicit --env flag path
 * 2. CWD and up to 6 parent directories
 * 3. Target destination directory and parent directories (if provided)
 * 4. Local skill directory (.agents/skills/search-assets/.env)
 * 5. Global user directories (~/.agents/.env, ~/.gemini/.env, ~/.env)
 */
export function loadEnv(options = {}) {
  const loadedFiles = [];

  // 1. Explicit env path
  if (options.customEnv) {
    const explicitPath = path.resolve(options.customEnv);
    if (parseEnvFile(explicitPath)) loadedFiles.push(explicitPath);
  }

  // 2. Walk up from CWD
  let cwd = process.cwd();
  for (let i = 0; i < 6; i++) {
    const envFile = path.join(cwd, '.env');
    if (parseEnvFile(envFile)) loadedFiles.push(envFile);
    const parent = path.dirname(cwd);
    if (parent === cwd) break;
    cwd = parent;
  }

  // 3. Walk up from target dir if provided and distinct
  if (options.targetDir) {
    let tDir = path.resolve(options.targetDir);
    for (let i = 0; i < 6; i++) {
      const envFile = path.join(tDir, '.env');
      if (parseEnvFile(envFile) && !loadedFiles.includes(envFile)) {
        loadedFiles.push(envFile);
      }
      const parent = path.dirname(tDir);
      if (parent === tDir) break;
      tDir = parent;
    }
  }

  // 4. Skill directory .env
  const skillRoot = path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1')), '../..');
  const skillEnv = path.join(skillRoot, '.env');
  if (parseEnvFile(skillEnv) && !loadedFiles.includes(skillEnv)) {
    loadedFiles.push(skillEnv);
  }

  // 5. Global user directories
  const home = os.homedir();
  if (home) {
    const globalEnvs = [
      path.join(home, '.agents', '.env'),
      path.join(home, '.gemini', '.env'),
      path.join(home, '.env'),
    ];
    for (const gEnv of globalEnvs) {
      if (parseEnvFile(gEnv) && !loadedFiles.includes(gEnv)) {
        loadedFiles.push(gEnv);
      }
    }
  }

  return {
    loadedFiles,
    keys: {
      PEXELS_API_KEY: Boolean(process.env.PEXELS_API_KEY),
      PIXABAY_API_KEY: Boolean(process.env.PIXABAY_API_KEY),
      UNSPLASH_ACCESS_KEY: Boolean(process.env.UNSPLASH_ACCESS_KEY),
    },
  };
}
