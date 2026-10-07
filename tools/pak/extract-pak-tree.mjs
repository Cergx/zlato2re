#!/usr/bin/env node
// Extract every Burut PAK from a selected game Data directory.
// Base archives are always extracted. At most one explicitly selected
// *.update.3.pak revision is overlaid with --patch=<filename>.
//
// Usage: node tools/pak/extract-pak-tree.mjs [dataDir] [outputRoot] [--keep] [--patch=name]
//
// By default the output root is wiped first (clean staging). Pass --keep to
// overlay into an existing tree (e.g. public/assets) without deleting files
// that are not produced by the archives (cursors, generated PNGs).
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { mkdirSync, readdirSync, rmSync } from "node:fs";
import { dirname, extname, join, resolve } from "node:path";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "../..");
const hostPath = (key) => execFileSync(process.env.PYTHON ?? "python", [
    "-m", "automation.host_paths", "--get", key,
], { cwd: root, encoding: "utf8" }).trim();
const checkWritable = (path) => execFileSync(process.env.PYTHON ?? "python", [
    "-m", "automation.host_paths", "--check-writable", path,
], { cwd: root, stdio: ["ignore", "ignore", "inherit"] });
const args = process.argv.slice(2);
const keep = args.includes("--keep");
const patchArg = args.find((arg) => arg.startsWith("--patch="))?.slice("--patch=".length);
const positional = args.filter((arg) => !arg.startsWith("--"));
const dataDir = resolve(root, positional[0] ?? hostPath("pak_data_dir"));
const outputRoot = resolve(root, positional[1] ?? "dist/stage");
checkWritable(outputRoot);
const burutPak = resolve(root, "tools/pak/csharp/BurutPak.exe");

const files = readdirSync(dataDir).filter((name) => extname(name).toLowerCase() === ".pak").sort();
const bases = files.filter((name) => !name.includes(".update."));
const updates = patchArg ? files.filter((name) => name === patchArg) : [];
if (patchArg && !/\.update\.\d+\.pak$/.test(patchArg)) {
    throw new Error(`patch must be a *.update.N.pak archive: ${patchArg}`);
}
if (patchArg && updates.length !== 1) {
    throw new Error(`selected patch not found: ${patchArg}`);
}

// Updates overlay the base with the same stem (items.update.3.pak -> items.pak).
const baseFor = (updateName) => updateName.replace(/\.update\.\d+\.pak$/, ".pak");

if (!keep) rmSync(outputRoot, { recursive: true, force: true });
mkdirSync(outputRoot, { recursive: true });

const extract = (archive) => {
    execFileSync(burutPak, ["x", "-o", "-y", join(dataDir, archive), resolve(outputRoot) + "\\"], { stdio: "inherit" });
};

for (const base of bases) {
    console.log(`Extract base ${base}`);
    extract(base);
}
for (const update of updates) {
    console.log(`Overlay selected patch ${update} -> ${baseFor(update)}`);
    extract(update);
}

const count = (dir) => readdirSync(dir, { recursive: true }).filter((name) => name !== "pak-manifest.json").length;
console.log(`Wrote ${count(outputRoot)} entries into ${outputRoot}`);
