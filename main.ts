// news-image-20261204 — "The World in One Day"
// Deterministic entry program: copies the pre-rendered entry.png
// (produced by tools/make_image.py, a Python + Pillow generator whose
// source is included in this repo) into $MAKEFUN_OUTPUT_DIR.
// Byte-identical on every run: no network, no randomness, no time.
import { copyFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";

const outDir = process.env.MAKEFUN_OUTPUT_DIR;
if (!outDir) {
  throw new Error("MAKEFUN_OUTPUT_DIR is not set");
}
mkdirSync(outDir, { recursive: true });
copyFileSync(new URL("./entry.png", import.meta.url), join(outDir, "entry.png"));
