#!/usr/bin/env node
/**
 * scripts/search-assets.mjs
 *
 * Master Unified CLI for search-assets global skill.
 * Dispatches to stock, historical, or setup subcommands.
 */

import { spawn } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);

const HELP = `search-assets — Global Media Asset Search & Downloader (Stock, Bio, Historical & Web)

Usage:
  # Stock search & download (Pexels, Pixabay, Unsplash, Wikimedia):
  search-assets stock --type <photo|video> --query "<q1 | q2 | q3>" [options]

  # Biological / Agricultural field specimens (iNaturalist & GBIF, no API key):
  search-assets bio --taxon "<scientific name>" [--context "<crop/habitat>"] [--preview-dir <dir>]
  search-assets bio --download "<image-url>" --dest "<path>"

  # Historical / Public Domain search & download (Wikimedia Commons):
  search-assets historical --search "<query>"
  search-assets historical --auto "<query>" --dest "<path>"

  # Web / Product / News image search via 9Router (/v1/search & /v1/web/fetch):
  search-assets web --search "<query>" [--deep] [--min-width 800] [--preview-dir <dir>]
  search-assets web --download "<image-url>" --dest "<path>"

  # Setup & Diagnostic:
  search-assets setup [--sync-from <path-to-.env>]
  search-assets doctor

Options:
  --type <photo|video>  Asset type for stock search (default: photo)
  --query, --queries    Keywords or pipe-separated fallbacks ("q1 | q2 | q3")
  --preview-dir <dir>   Batch-download top candidate previews for quick inspection
  --dest, --out <path>  Destination file or folder
  --slug <slug>         Remotion project slug
  --name <name>         Output file base name
  --duration <sec>      Video duration trim (seconds)
  --provider <name>     pexels | unsplash | pixabay | wikimedia | auto
  --no-blur             Do not generate 120px blur thumbnail
  --env <path>          Custom .env file path
  -h, --help            Show this help message
`;

if (args.length === 0 || args.includes('-h') || args.includes('--help')) {
  console.log(HELP);
  process.exit(0);
}

const firstArg = args[0];

let targetScript = null;
let forwardArgs = args;

if (firstArg === 'stock') {
  targetScript = path.join(__dirname, 'search-stock-assets.mjs');
  forwardArgs = args.slice(1);
} else if (firstArg === 'bio') {
  targetScript = path.join(__dirname, 'search-bio-assets.mjs');
  forwardArgs = args.slice(1);
} else if (firstArg === 'historical') {
  targetScript = path.join(__dirname, 'search-historical-assets.mjs');
  forwardArgs = args.slice(1);
} else if (firstArg === 'web') {
  targetScript = path.join(__dirname, 'search-web-assets.mjs');
  forwardArgs = args.slice(1);
} else if (firstArg === 'setup' || firstArg === 'doctor') {
  targetScript = path.join(__dirname, 'setup.mjs');
  forwardArgs = args.slice(1);
} else if (args.some((a) => a === '--search' || a === '--auto')) {
  targetScript = path.join(__dirname, 'search-historical-assets.mjs');
} else {
  // Default to stock search
  targetScript = path.join(__dirname, 'search-stock-assets.mjs');
}

const proc = spawn(process.execPath, [targetScript, ...forwardArgs], {
  stdio: 'inherit',
});

proc.on('close', (code) => {
  process.exit(code ?? 0);
});
