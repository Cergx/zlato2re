import { existsSync, mkdirSync, readFileSync, unlinkSync, writeFileSync } from "node:fs";
import { join } from "node:path";

// OMP supplies the body of the native /loop prompt. Keep ordinary sessions,
// specialist assignments and unrelated loops out of the RE ownership protocol.
const rePrompt = /^(?:\/loop\s+)?(?:\[RE\](?:\s|$)|Автономно развивай проект по AGENTS\.md|По AGENTS\.md и docs\/OMP_AUTONOMOUS\.md выполни один этап)/i;
const instructions = [
    "Follow AGENTS.md and docs/OMP_AUTONOMOUS.md. Verify the previous owner and",
    "claim owner.json with the PID and session_id in primary.json before work.",
    "One RE iteration or one pending handoff per response. Finish accounting,",
    "return a compact result and NEXT, then let native /loop supply the next prompt.",
    "Use the live STATE for runtime access. Keep web research relevant to this task.",
].join(" ");

function read(path) {
    return JSON.parse(readFileSync(path, "utf8").replace(/^\uFEFF/, ""));
}

export default function reLoop(pi) {
    let held;
    let blocked;
    function release() {
        blocked = undefined;
        if (!held) return;
        const { path, id } = held;
        held = undefined;
        if (!existsSync(path)) return;
        const binding = read(path);
        if (binding.pid === process.pid && binding.session_id === id) unlinkSync(path);
    }

    pi.on("before_agent_start", (event, ctx) => {
        blocked = undefined;
        if (!rePrompt.test(event.prompt?.trim() ?? "")) return;
        try {
            const control = join(ctx.cwd, "runs", "opencode-control");
            const path = join(control, "primary.json");
            const ownerPath = join(control, "owner.json");
            const id = ctx.sessionManager.getSessionId();
            const file = ctx.sessionManager.getSessionFile();
            if (!id || !file) throw Error("A persistent OMP session is required");
            if (existsSync(join(control, "STOP"))) throw Error("STOP present");
            const owner = existsSync(ownerPath) ? read(ownerPath) : null;
            if (owner && owner.status !== "released" &&
                !(owner.status === "active" && owner.environment === "OMP" &&
                  owner.pid === process.pid && owner.session_id === id))
                throw Error("Unreleased owner in another session");
            if (held) {
                const current = read(path);
                if (held.id !== id || held.path !== path || current.pid !== process.pid ||
                    current.session_id !== id || current.session_file !== file)
                    throw Error("Primary identity changed");
            } else {
                mkdirSync(control, { recursive: true });
                writeFileSync(path, JSON.stringify({
                    pid: process.pid, session_id: id, session_file: file,
                }), { flag: "wx" });
                held = { path, id };
            }
            return { systemPrompt: event.systemPrompt + "\n\n" + instructions };
        } catch (error) {
            blocked = "RE blocked: " + error.message;
            return { systemPrompt: event.systemPrompt + "\n\n" + blocked +
                ". Report the blocker and stop. Do not run tools or start work." };
        }
    });
    pi.on("tool_call", (event, ctx) => {
        if (blocked) return { block: true, reason: blocked };
        if (event.toolName === "bash" && /re_workflow\.py\s+begin\b/.test(event.input.command)
            && (!held || held.id !== ctx.sessionManager.getSessionId()))
            return { block: true, reason: "Start the project RE loop in its owning session." };
    });
    for (const name of ["session_shutdown", "session_switch", "session_branch"])
        pi.on(name, release);
}
