// News-image entry program (Node 22, standard library only).
// The repository holds the finished front page as entry.png; this program
// copies it to the hand-in directory so the judge sees exactly those bytes.
// It also sanity-checks the picture before copying: it must be a PNG of
// at most 1 MiB and at most 1024 by 1024 pixels, and the copy is verified
// afterwards by comparing its size with the source.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

function fail(message: string): never {
  console.error(`main.ts: ${message}`);
  process.exit(1);
}

if (!existsSync(source)) fail("entry.png is missing from the repository");

const bytes = readFileSync(source);
const size = pngSize(bytes);
if (size === null) fail("entry.png is not a PNG file");
if (bytes.length > MAX_BYTES) {
  fail(`entry.png is ${bytes.length} bytes (max ${MAX_BYTES})`);
}
if (size.width > MAX_SIDE || size.height > MAX_SIDE) {
  fail(`entry.png is ${size.width}x${size.height} (max ${MAX_SIDE}x${MAX_SIDE})`);
}

mkdirSync(outDir, { recursive: true });
writeFileSync(target, bytes);

const copied = readFileSync(target);
if (copied.length !== bytes.length) {
  fail(`copied entry.png came out ${copied.length} bytes, expected ${bytes.length}`);
}
console.log(`copied entry.png (${bytes.length} bytes, ${size.width}x${size.height}) to ${target}`);

/** Width and height from a PNG's IHDR chunk, or null when not a PNG. */
function pngSize(data: Buffer): { width: number; height: number } | null {
  const magic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (data.length < 24 || !magic.every((v, i) => data[i] === v)) return null;
  if (data.toString("ascii", 12, 16) !== "IHDR") return null;
  return {
    width: data.readUInt32BE(16),
    height: data.readUInt32BE(20),
  };
}
