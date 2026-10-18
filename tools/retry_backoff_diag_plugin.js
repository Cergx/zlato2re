// Diagnostic-only OpenCode plugin used by tools/retry_backoff_diag.py.
//
// It redirects the primary model request to a local fake provider endpoint so the
// retry-delay policy of .opencode/plugins/retry-backoff.js can be exercised without
// sending anything to the real provider. It is inert unless the environment variable
// below is set, so a copy of it left in .opencode/plugins/ cannot change any normal
// run (the operator's running TUI/server does not have that variable).
//
// It registers exactly one hook (`model.request`), touches only `baseURL`/`headers`
// on the event, never decides anything about retries and never calls a session API.

export const ID = "zlato2re.retry-backoff-diag"
export const ENV_BASE_URL = "ZLATO2RE_RETRY_DIAG_BASE_URL"

export default {
  id: ID,
  async setup(ctx) {
    try {
      const base = process.env[ENV_BASE_URL]
      if (!base) return async () => {}
      if (typeof ctx?.session?.hook !== "function") return async () => {}
      const registration = await ctx.session.hook("model.request", (event) => {
        // Every kind is redirected so that no diagnostic run can reach the real
        // provider; the kind is tagged in the header so the request log can separate
        // the agent-loop attempt from an auxiliary flow (title/compaction/generate).
        event.baseURL = base
        event.headers = {
          ...(event.headers || {}),
          "x-retry-backoff-diag": String(event?.kind ?? "unknown"),
        }
      })
      return async () => {
        try {
          await registration?.dispose?.()
        } catch {}
      }
    } catch {
      return async () => {}
    }
  },
}
