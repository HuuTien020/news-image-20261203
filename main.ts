// News-image entry (Node 22, standard library only).
//
// The finished picture is entry.png beside this file: a one-page newspaper
// front page summing up Thursday 3 December 2026, drawn by draw_image.py
// in the same session that wrote this program. This program only copies it
// to the grader's output directory, and checks it against the gate's
// limits (at most 1 MiB, at most 1024 by 1024 pixels) on stderr.
//
// Run it locally:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, existsSync, statSync } from 'node:fs';
import { closeSync, fstatSync, openSync, readSync } from 'node:fs';
import { join } from 'node:path';

const src = new URL('./entry.png', import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const dst = join(outDir, 'entry.png');

if (!existsSync(src)) {
  console.error('main.ts: entry.png is missing from the repository');
  process.exit(1);
}
copyFileSync(src, dst);

const fd = openSync(dst, 'r');
try {
  const bytes = fstatSync(fd).size;
  const head = Buffer.alloc(Math.min(bytes, 24));
  readSync(fd, head, 0, head.length, 0);
  const pngSig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  const isPng = pngSig.every((v, i) => head[i] === v);
  if (!isPng) {
    console.error('main.ts: entry.png is not a PNG file');
  } else {
    const width = head.readUInt32BE(16);
    const height = head.readUInt32BE(20);
    if (bytes > 1048576) console.error(`picture cap: entry.png is ${bytes} bytes (max 1048576)`);
    if (width > 1024 || height > 1024) console.error(`picture cap: entry.png is ${width}x${height} pixels (max 1024x1024)`);
    console.log(`main.ts: wrote entry.png (${bytes} bytes, ${width}x${height})`);
  }
} finally {
  closeSync(fd);
}
