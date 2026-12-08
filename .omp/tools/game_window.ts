import { randomUUID } from "node:crypto";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";
import type { CustomToolFactory } from "@oh-my-pi/pi-coding-agent";

const factory: CustomToolFactory = (pi) => {
	const z = pi.zod;
	const point = { x: z.number().int(), y: z.number().int() };
	const step = z.union([
		z.object({ action: z.literal("click"), ...point }),
		z.object({ action: z.literal("hover"), ...point, seconds: z.number().optional() }),
		z.object({ action: z.literal("key"), key: z.string() }),
		z.object({ action: z.literal("wait"), seconds: z.number() }),
		z.object({ action: z.literal("frame") }),
	]);
	let running = false;

	return {
		name: "game_window",
		label: "GoldenLand Window",
		description: "Read the open disposable GoldenLand window or native combat messages, or run up to five authorized client-space actions. Combat log needs no focus or input. Never starts or closes the game.",
		parameters: z.object({
			mode: z.enum(["status", "run", "combat_log"]),
			steps: z.array(step).optional(),
			pid: z.number().int().optional(),
			hwnd: z.number().int().optional(),
			limit: z.number().int().optional(),
			watch: z.number().optional(),
		}),
		async execute(_id, args, _update, ctx, signal) {
			if (args.mode === "combat_log") {
				const argv = ["-m", "automation.native_combat_log"];
				if (args.pid !== undefined) argv.push("--pid", String(args.pid));
				if (args.limit !== undefined) argv.push("--limit", String(args.limit));
				if (args.watch !== undefined) argv.push("--watch", String(args.watch));
				const output = await pi.exec("python", argv, { cwd: pi.cwd, timeout: 25_000, signal });
				if (!output.stdout.trim()) throw new Error(output.stderr || "Combat log reader returned no result");
				const result = JSON.parse(output.stdout);
				return { content: [{ type: "text", text: JSON.stringify(result) }], details: result };
			}
			if (running || signal?.aborted) throw new Error("Game command is busy or cancelled");
			const request = randomUUID();
			const session = ctx.sessionManager.getSessionId();
			const run = join(pi.cwd, "runs", "game-command", request);
			const argv = ["-m", "automation.game_command", args.mode, "--request-id", request];
			if (session) argv.push("--session", session);
			if (args.steps) argv.push("--steps", JSON.stringify(args.steps));
			if (args.pid !== undefined) argv.push("--pid", String(args.pid));
			if (args.hwnd !== undefined) argv.push("--hwnd", String(args.hwnd));
			const cancel = () => {
				void mkdir(run, { recursive: true }).then(() => writeFile(join(run, "cancel"), ""))
					.catch((error) => pi.logger.warn(String(error)));
			};
			running = true;
			signal?.addEventListener("abort", cancel, { once: true });
			try {
				// Python releases held input on cooperative cancellation before exiting.
				const output = await pi.exec("python", argv, { cwd: pi.cwd, timeout: 95_000 });
				if (!output.stdout.trim()) {
					throw new Error(`Game command ended without a result. Inspect runs/game-command/${request} before sending any further input. ${output.stderr}`);
				}
				const result = JSON.parse(output.stdout) as { steps?: Array<{ frame?: string }> };
				const frame = result.steps?.findLast((item) => item.frame)?.frame;
				const content: Array<{ type: "text"; text: string } | { type: "image"; data: string; mimeType: string }> =
					[{ type: "text", text: output.stdout.trim() }];
				if (frame?.startsWith(`runs/game-command/${request}/`)) {
					content.push({ type: "image", mimeType: "image/png", data: (await readFile(join(pi.cwd, frame))).toString("base64") });
				}
				return { content, details: result };
			} finally {
				signal?.removeEventListener("abort", cancel);
				running = false;
			}
		},
	};
};

export default factory;
