import assert from "node:assert/strict";
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import extension from "../.omp/extensions/re-loop.ts";

function session(cwd, id) {
    const handlers = {};
    extension({ on: (name, handler) => { handlers[name] = handler; } });
    const ctx = { cwd, sessionManager: {
        getSessionId: () => id,
        getSessionFile: () => join(cwd, id + ".jsonl"),
    }};
    return {
        prompt: (prompt = "[RE] Continue") =>
            handlers.before_agent_start({ prompt, systemPrompt: "base" }, ctx)?.systemPrompt,
        tool: command => handlers.tool_call({ toolName: "bash", input: { command } }, ctx),
        close: () => handlers.session_shutdown(),
        change: () => handlers.session_switch(),
    };
}

function fixture(t) {
    const root = mkdtempSync(join(tmpdir(), "omp-re-"));
    t.after(() => rmSync(root, { recursive: true, force: true }));
    const control = join(root, "runs", "opencode-control");
    return { root, path: join(control, "primary.json"), owner: join(control, "owner.json"),
             stop: join(control, "STOP") };
}

test("native prompt, ordinary chat, repeat, concurrent session and clean exit", t => {
    const { root, path } = fixture(t);
    const a = session(root, "first"), b = session(root, "second");
    assert.equal(a.prompt("ordinary message"), undefined);
    assert.equal(a.tool("git status"), undefined);
    assert.equal(existsSync(path), false);
    assert.match(a.prompt(), /^base.*One RE iteration/s);
    assert.match(a.prompt("/loop [RE] Continue"), /One RE iteration/);
    assert.deepEqual(JSON.parse(readFileSync(path)), {
        pid: process.pid, session_id: "first", session_file: join(root, "first.jsonl"),
    });
    assert.match(b.prompt(), /RE blocked/);
    assert.equal(b.tool("git status").block, true);
    b.close();
    assert.ok(existsSync(path));
    assert.equal(a.tool("python tools/re_workflow.py begin --iteration 3"), undefined);
    a.close();
    assert.equal(existsSync(path), false);
});

test("STOP, owner and session changes leave foreign records intact", t => {
    const { root, path, owner, stop } = fixture(t);
    const a = session(root, "current");
    assert.match(a.prompt("Автономно развивай проект по AGENTS.md"), /One RE iteration/);
    writeFileSync(stop, "");
    assert.match(a.prompt(), /STOP present/);
    rmSync(stop);
    const foreign = JSON.stringify({ pid: process.pid, session_id: "other",
                                     environment: "OMP", status: "active" });
    writeFileSync(owner, foreign);
    assert.match(a.prompt(), /Unreleased owner/);
    writeFileSync(path, foreign);
    a.change();
    for (const file of [path, owner]) assert.equal(readFileSync(file, "utf8"), foreign);
});
