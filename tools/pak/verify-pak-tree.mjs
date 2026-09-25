#!/usr/bin/env node
// Hash-compare a base staging tree, optionally with one selected revision patch.
// Never pass the all-archive manifest as the only authority: six updates are
// separate variants, not one uniform overlay.
//
// Usage: node tools/pak/verify-pak-tree.mjs [stageDir] [baseManifest] [patchManifest]
import { createHash } from "node:crypto";
import { readFileSync, readdirSync, statSync } from "node:fs";
import { join, relative, resolve } from "node:path";

const args = process.argv.slice(2);
const positional = args.filter((arg) => !arg.startsWith("--"));
const patchName = args.find((arg) => arg.startsWith("--patch="))?.slice("--patch=".length);
const stageDir = positional[0] ?? "dist/stage";
const baseManifestPath = positional[1] ?? "resources/pak-base-manifest.json";
const patchManifestPath = positional[2];

const root = resolve(stageDir);
const baseManifest = JSON.parse(readFileSync(baseManifestPath, "utf8"));
const patchManifest = patchManifestPath ? JSON.parse(readFileSync(patchManifestPath, "utf8")) : null;
if (patchManifestPath && !patchName) {
    throw new Error("patch manifest requires --patch=<archive>");
}

const selectedPatch = patchManifest
  ? Object.fromEntries(Object.entries(patchManifest).filter(([archive]) => !patchName || archive === patchName))
  : null;
if (patchManifest && patchName && Object.keys(selectedPatch).length !== 1) {
    throw new Error(`selected patch not found or not unique: ${patchName}`);
}
if (patchManifest && !patchName && Object.keys(patchManifest).length !== 1) {
    throw new Error("patch manifest contains multiple revisions; pass --patch=<archive>");
}

const merged = new Map();
for (const manifest of [baseManifest, selectedPatch].filter(Boolean)) {
    for (const archive of Object.keys(manifest).sort()) {
        for (const [path, entry] of Object.entries(manifest[archive])) {
            merged.set(path, entry);
        }
    }
}

const sha256 = (filePath) => createHash("sha256").update(readFileSync(filePath)).digest("hex");

// relPath (forward slashes) -> absolute path.
const files = new Map();
const walk = (dir) => {
    for (const name of readdirSync(dir)) {
        const full = join(dir, name);
        if (statSync(full).isDirectory()) walk(full);
        else files.set(relative(root, full).replace(/\\/g, "/"), full);
    }
};
walk(root);

let mismatches = 0;
let checked = 0;
for (const [rel, abs] of files) {
    const expected = merged.get(rel);
    if (!expected) {
        console.log(`UNEXPECTED (not in any pak): ${rel}`);
        mismatches += 1;
        continue;
    }
    if (statSync(abs).size !== expected.size) {
        console.log(`SIZE MISMATCH ${rel}: staged ${statSync(abs).size}, expected ${expected.size}`);
        mismatches += 1;
        continue;
    }
    const actualHash = sha256(abs);
    checked += 1;
    if (actualHash !== expected.sha256) {
        console.log(`HASH MISMATCH ${rel}: staged ${actualHash}, expected ${expected.sha256}`);
        mismatches += 1;
    }
}

const missing = [...merged.keys()].filter((path) => !files.has(path));
for (const path of missing) {
    console.log(`MISSING from stage: ${path}`);
    mismatches += 1;
}

console.log(`Staged ${files.size} files, ${checked} hash-checked, ${missing.length} missing, ${mismatches} total mismatches.`);
process.exitCode = mismatches === 0 ? 0 : 1;
