// The World in One Day — Golden Monday Edition (23 November 2026).
// The poster is pre-rendered as entry.png (see render.py); this program
// only copies it into the output directory, byte for byte.
// No rendering happens at grade time: the grader image has no Pillow,
// so the PNG is committed with the repository and copied here.
import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";

mkdirSync(outDir, { recursive: true });
copyFileSync(join(here, "entry.png"), join(outDir, "entry.png"));
