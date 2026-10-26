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

const HELP = `search-assets — Global Media Asset Search & Downloader (Stock & Historical)

Usage:
  # Stock search & download (Pexels, Pixabay, Unsplash, Wikimedia):
  search-assets stock --type <photo|video> --query "<text>" [options]

  # Historical / Public Domain search & download (Wikimedia Commons):
  search-assets historical --search "<query>"
  search-assets historical --auto "<query>" --dest "<path>"

  # Setup & Diagnostic:
  search-assets setup [--sync-from <path-to-.env>]
  search-assets doctor

Options:
  --type <photo|video>  Asset type for stock search (default: photo)
  --query <text>        Keywords to search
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
} else if (firstArg === 'historical') {
  targetScript = path.join(__dirname, 'search-historical-assets.mjs');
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
