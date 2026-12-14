#!/usr/bin/env node
'use strict';
const {spawnSync} = require('node:child_process');
const {join} = require('node:path');
const {homedir} = require('node:os');
const {createHash} = require('node:crypto');
const fs = require('node:fs');
const args = process.argv.slice(2);
if (!args.length || ['--help', '-h'].includes(args[0])) {
  console.log('webextract-studio demo --out NEW_DIR | run PROJECT.json --out DIR [--resume]\nFirst execution downloads locked Python dependencies and Chromium Headless Shell. Requires Python 3.11.');
  process.exit(0);
}
if (!['demo', 'run'].includes(args[0])) process.exit(2);
const windows = process.platform === 'win32';
const root = join(__dirname, '..');
const lock = join(root, 'requirements.lock');
const id = createHash('sha256').update(fs.readFileSync(lock)).digest('hex').slice(0,16);
const dir = join(homedir(), '.webextract-studio', `${process.platform}-${process.arch}-${id}`);
const python = join(dir, windows ? 'Scripts/python.exe' : 'bin/python');
const marker = join(dir, 'ready');
function run(command, argv) {
  const result = spawnSync(command, argv, {stdio: 'inherit', shell: false});
  if (result.error) console.error('Cannot launch interpreter. Check WES_PYTHON and Python 3.11.');
  if (result.status !== 0) process.exit(result.status ?? 1);
}
if (!fs.existsSync(marker) || !fs.existsSync(python)) {
  fs.mkdirSync(dir, {recursive: true, mode: 0o700});
  const base = process.env.WES_PYTHON || (windows ? 'py' : 'python3.11');
  const prefix = windows && !process.env.WES_PYTHON ? ['-3.11'] : [];
  run(base, [...prefix, '-I', '-c', 'import sys; sys.exit(sys.version_info[:2] != (3,11))']);
  run(base, [...prefix, '-I', '-m', 'venv', dir]);
  run(python, ['-I', '-m', 'pip', 'install', '--isolated', '--only-binary=:all:', '-r', lock]);
  run(python, ['-I', '-m', 'playwright', 'install', '--only-shell', 'chromium']);
  fs.writeFileSync(marker, '1');
}
run(python, ['-I', '-B', '-c', 'import sys, runpy; sys.path.insert(0,sys.argv.pop(1)); runpy.run_module("webextract",run_name="__main__")', join(root,'src'), ...args]);
