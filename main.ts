// news-image-20261205 entry (Node 22, standard library only).
// The image is entry.png beside this file, drawn by build_image.py from
// verified reporting of Saturday 5 December 2026 (see SOURCES.md).
// The program copies it to /output/entry.png, so both runs write the
// same bytes, with no network access.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync } from "node:fs";
import { closeSync, fstatSync, openSync, readSync } from "node:fs";
import { join } from "node:path";

const source = new URL("./entry.png", import.meta.url);
const dest = join(process.env.MAKEFUN_OUTPUT_DIR ?? "/output", "entry.png");
copyFileSync(source, dest);

// Warn on stderr if the picture is past the gate's limits (bytes, pixel
// size, or not a PNG/JPEG at all). The gate itself decides; this is only
// a local early warning, in the same shape the kit's starter uses.
for (const line of pictureProblems(source)) console.error(line);

function pictureProblems(file: URL): string[] {
  const fd = openSync(file, "r");
  let bytes = 0;
  let head = Buffer.alloc(0);
  try {
    bytes = fstatSync(fd).size;
    const buf = Buffer.alloc(Math.min(bytes, 4 * 1024 * 1024));
    head = buf.subarray(0, readSync(fd, buf, 0, buf.length, 0));
  } finally {
    closeSync(fd);
  }
  const size = pictureSize(head);
  const found: string[] = [];
  if (bytes > 1048576) found.push(`picture cap: entry.png is ${bytes} bytes (max 1048576)`);
  if (size === null) {
    found.push("picture: entry.png is neither a PNG nor a JPEG whose size can be read");
  } else if (size.width > 1024 || size.height > 1024) {
    found.push(`picture cap: entry.png is ${size.width}x${size.height} pixels (max 1024x1024)`);
  }
  if (found.length === 0) return [];
  const facts = size === null ? `${bytes} bytes` : `${bytes} bytes, ${size.width}x${size.height} pixels`;
  return [`main.ts: copied entry.png (${facts}), but the gate refuses it:`, ...found.map((l) => `  ${l}`)];
}

function pictureSize(b: Uint8Array): { width: number; height: number } | null {
  const u16 = (at: number): number => (b[at]! << 8) | b[at + 1]!;
  const u32 = (at: number): number => ((b[at]! << 24) | (b[at + 1]! << 16) | (b[at + 2]! << 8) | b[at + 3]!) >>> 0;
  const png = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (b.length >= 24 && png.every((v, i) => b[i] === v) && String.fromCharCode(...b.subarray(12, 16)) === "IHDR") {
    return { width: u32(16), height: u32(20) };
  }
  if (b.length < 3 || b[0] !== 0xff || b[1] !== 0xd8 || b[2] !== 0xff) return null;
  let at = 2;
  while (at + 9 <= b.length && b[at] === 0xff) {
    const m = b[at + 1]!;
    if (m === 0xff) at += 1;
    else if (m === 0x01 || (m >= 0xd0 && m <= 0xd8)) at += 2;
    else if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) return { width: u16(at + 7), height: u16(at + 5) };
    else if (m === 0xd9 || m === 0xda) return null;
    else at += 2 + u16(at + 2);
  }
  return null;
}
