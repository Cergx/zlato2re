## Loop control

Mode: `USER_ACTIVE_BACKGROUND_ONLY` — the user has returned and is using the computer. No GoldenLand/DXWnd launch, no foreground acquisition, no input, no cursor or window changes. See AUTONOMOUS_RE_LOOP.md §3.

Iteration: 26
Last completed: **the settings registry is proven shared, not just conventionally named.** Of 76 `cl_`/`gv_` key literals in Server.dll, **74 are byte-identical in Client.dll** (all 11 `cl_` plus 63 `gv_`), each module keeping its own copy in its own `.data1`. Server.dll alone adds `gv_pause_between_turn` and `gv_pause_start_round`. Evidence: `evidence/shared-settings-registry-20261003.json`.
Current NEXT: recover the **default value and type** of each registry key from the init routine at `0x14003884`-`0x14003980` — the neighbouring globals (`0x1407FC64`, `0x1407FC60`, `0x1407FCD4`, `0x1407FCD0`, `0x1407FCCC`, `0x1407FCC4`, `0x1407FCC0`, `0x1407FCBC`) each pair a `cl_`/`gv_` key with its default, turning the key list into a usable config schema.
Why this is highest-value: the key *names* are now known but not their defaults or types, so a reimplementation cannot construct a valid config table from them. One pass over the init routine should yield name → default → type for the whole registry. Tag xrefs, module survey, `GetServerAPI`, write-path anchor, the bitmap contract, `BT_INFO`'s username field and the key inventory are done and must not be repeated.

Decided-so-far save grammar (do not re-derive): 104-byte header + `BT_SCRN` world record + a stream of per-level `[u32 namelen][name][u32 A][u32 declen][u32 clen][zlib]` records, all `BT_PNAME`. slot1 holds 114. Evidence: `evidence/save-record-stream-20261003.json`.

# Autonomous RE state

Mutable working state. Rewritten freely as research advances. Companion to `AUTONOMOUS_RE_LOOP.md` (stable charter — do not put plan detail there).

Last updated: 2026-10-03, on the user's return.

## Current objective

Recover the gameplay input contract statically while the mode is `USER_ACTIVE_BACKGROUND_ONLY`: establish what Client.dll's input surfaces actually are, and identify candidate breakpoints for a later runtime pass. Runtime confirmation (held keys, movement driving) is deferred and mode-gated.

Secondary objective once capture works: recover contracts that unblock multiple subsystems at once (input/event dispatch, scene/world structure, save format), rather than deepening one isolated corner.

## Current best understanding

- Project root `G:\ws\zlato2re` is a git repo; branch `master`. Uncommitted work is substantial and predates this window (see Blockers).
- Authoritative installs `E:\Games\zlato2`, `E:\Games\zlato22`, `E:\Games\dxwnd` are read-only inputs. `runtime/dxwnd-game` and `runtime/original-game` are Windows junctions to them; never write through them.
- A project-local disposable runtime exists and works: `python -m automation.disposable prepare|reset`, hash-verified against `runtime/disposable/baseline.json` (69 game files, 2612 DXWnd files).
- `BLOCKED: needs USER_AWAY_RUNTIME_ALLOWED` — the bounded unmonitored capture path (`python -m automation.render_capture --allow-unmonitored-capture`) launches DXWnd, steals foreground, and captures. It works and is described here for reference only; do not run it in `USER_ACTIVE_BACKGROUND_ONLY`.
- `BLOCKED: needs USER_AWAY_RUNTIME_ALLOWED` — the Procmon-backed path (`python -m automation.goldenctl monitored-run prepare` then `... continue <run-id>`) likewise launches the game and the monitor. Reference only.
- `BLOCKED: needs USER_AWAY_RUNTIME_ALLOWED` — `tools/_native_menu_input.py` sends input to a foregrounded game window. Never invoke it in `USER_ACTIVE_BACKGROUND_ONLY`.
- `PROVEN_RUNTIME`: the pipeline captured a validated frame on 2026-10-03 — `runs/20261003T154454.455033Z-render-ca6e5017`, status PARTIAL, backend `desktop`, 1024x768, sha256 `74af2891...`, `hkcu_restored`, `disposable_reset_after`, `external_source_unchanged`, no cleanup errors. Content is the RussoBit-M splash.
- `PROVEN_RUNTIME`: the foreground gate passes when the user is not using the desktop. All five earlier foreground failures were that condition alone; no code defect was involved.
- `PROVEN_RUNTIME`: the window is foreground but blank for roughly 12 seconds. Sampling before that produced a 99.95% black "frame" — the earlier PARTIAL result was a blank window, not a rendering failure. `_await_renderable()` now gates capture.
- `PROVEN_RUNTIME`: from `runs/20261003T152725.679940Z-readiness-821f9127`, blank until ~12.6s, splash logo ~15.7s, main menu ~34.3s, stable afterwards. The game reaches its main menu unattended with no input.
- `OPEN`: DxWnd received `keymapping GOT=0x7B idx=10(printscreen)` yet wrote no image to any monitored directory, so the native backend still yields nothing; the client-rect fallback supplies frames.
- `PROVEN_RUNTIME` (cleanup methods): the DxWnd log is ~122 MB, accumulates across sessions, and is truncated per session. Evidence must be read from the pre-launch file offset, after the launcher exits.
- Evidence base is large (1457 files in `evidence/`), dominated by parser, server, client, runtime, door, and UI artifacts. Broad inventory is not the gap.

## Completed this autonomous run

- Created the operating charter `AUTONOMOUS_RE_LOOP.md` and this state file.
- Verified git state, project docs, run inventory, evidence inventory, and tooling inventory before writing them.
- Confirmed against the live filesystem: six `20260928T*Z-render-*` runs, all FAILED with `capture_backend: null`; five show empty `cleanup_errors`, `20260928T200026` required manual orphan recovery. Three older runs carry PNGs but are labelled `completed_focus_unconfirmed` / `partial_render_unverified`. Prior native runtime frames exist separately (`runtime/current-goldenland-34464.png` and other PNGs in `evidence/`) — those are not the output of this pipeline.

## Active hypotheses

- `REJECTED`: "the game renders immediately after window discovery". Measured readiness is ~12s; the first non-blank sample only then exceeds 2 distinct colors.
- `PROVEN_RUNTIME`: `Вертас` is a PRE-EXISTING baseline character, not created by these runs. `runtime/disposable/base/game/Saves/Вертас.hero` (284 B, sha256 `6dfdfa82…`) ships in the disposable baseline alongside `slot0.sav`..`slot9.sav`. The creation screen is pre-filled, so the tutorial scene is a restored state.
- `CORRELATION`: `game/Screenshots/Shot0000.bmp`..`Shot0005.bmp` are 1024x768 24-bit BMPs sitting in the baseline game tree — exactly the size and naming convention of a native DxWnd screenshot, and DxWnd did receive Alt-F12 (`keymapping GOT=0x7B idx=10(printscreen)`). This is the strongest lead yet for the open native-screenshot question, but the files predate these runs and their mtimes fall outside every run window, so nothing was written by us. Still open.
- `PROVEN_RUNTIME`: keyboard input acts on the game. `SCAN:UP` (scancode 0x48, `KEYEVENTF_SCANCODE`, no EXTENDEDKEY) panned the camera one step north and the second press clamped at the map edge. **This overturns the iteration-4 reading that the game "ignores" keyboard: ENTER was simply unhandled at the main menu.**
- `PROVEN_RUNTIME`: no save is written during menu -> character creation -> tutorial. The exact work-tree diff shows only `dxwnd.log` changing. `Saves/slot0-9.sav` and `Saves/Вертас.hero` already exist in the source install.
- `PROVEN_RUNTIME`: mouse input works as move-then-hold — walk the cursor in relative steps, `SetCursorPos` to the target, press and hold ~0.35s. This reaches character creation and then gameplay. A bare click at the same coordinate does nothing. The two arms differ in more than one variable, so the precise cause is still `HYPOTHESIS`.
- `REJECTED`: "clicking the floor walks the character". Clicking the floor at client (376, 266) panned the camera — every scene element translated while the player stayed anchored.
- `PROVEN_RUNTIME`: camera control has two proven inputs — a mouse floor click, and VK_UP specifically. No other key is proven. Character movement has no proven input.
- `PROVEN_STATIC` (scoped): **W/A/S/D route to the shared no-op in the Win32 WM_KEYDOWN / VK dispatch table** rooted at `0x120C99D8` with table `0x1212555C`. This says nothing about any path outside that table.
- `PROVEN_STATIC` (scoped to the image): the validated Client.dll has **no normal PE import** from DirectInput (180 imports checked), and no `dinput` / `DirectInput8Create` / `GetDeviceState` / `DIK_` name anywhere in its bytes (ASCII and UTF-16LE).
- `UNKNOWN` and explicitly not excluded: indirect or dynamically delivered interface use; input owned by `GoldenLand.exe`, `dare.dll` or another loaded module (not examined); events or state pushed into Client.dll from another subsystem. The four-way split is recorded in `evidence/client-input-architecture-20261003.json` under `scope_four_way`.
- `PROVEN_STATIC`: `GetKeyState` has 6 sites, all event/modifier predicates — no per-frame poll inside this module. Three are Ctrl shortcuts: VK_X→`0x12035B96`, VK_V→`0x12035BB0`, VK_C→`0x12035C94`. The Ctrl+V target calls `OpenClipboard`/`GetClipboardData(CF_TEXT)`/`CloseClipboard`; X and C call `0x12035310` on the string at `this+0x52178`, with X additionally clearing it. These are **clipboard bindings, not movement candidates**.
- `PROVEN_STATIC`: the low-level hook at `0x120C22D8` is registered as `SetWindowsHookExA(0x0D = WH_KEYBOARD_LL, 0x120C22D8, ...)`. Its suppression set is **VK_TAB 0x09, VK_ESC 0x1B, VK_LWIN 0x5B, VK_RWIN 0x5C**, plus `GetKeyState(0x2E = VK_INSERT)`. An earlier draft wrongly called 0x5B/0x5C VK_LEFT/VK_RIGHT; corrected. No arrow-key immediate appears in that function.
- `PROVEN_STATIC` (access pattern) / `UNKNOWN` (role): the arrow fields are recorded neutrally in `evidence/client-arrow-field-semantics-20261003.json`. VK_UP/VK_DOWN move `field_420E8` (bounded by `field_210D8 - field_210D4`); VK_LEFT/VK_RIGHT edit the byte buffer at `this+0x520F8` with `this+0x5220C` as its count. **That buffer is NOT the one the clipboard bindings touch** — Ctrl+X/V/C operate on a different region, `this+0x52178`. The only proven link between them is a *length* flow: `0x120352D0` stores `strlen(this+0x52178)` into `this+0x5220C` at `0x120352F9`, and LEFT/RIGHT then use that count on `0x520F8`. No content copy between the two was found, and their semantics are not merged.
- `INFERENCE` (labelled): VK_UP's observed camera pan makes `field_420E8` *likely* a view cursor, but no renderer reads it and its 5 accessors sit in this key cluster. The clipboard bindings belong to `+0x52178`, not to the `+0x520F8` buffer LEFT/RIGHT edit, so no evidence links LEFT/RIGHT to text entry either — that earlier reading is withdrawn.
- `UNKNOWN`: movement ownership. The cursor/click path is the top Client.dll candidate — click sink `0x120C9A62`, `LoadCursorFromFileA` `0x12029382`, `GetCursor` cluster `0x12029609`. Movement by another module or an unreached engine update is not excluded.
- `PROVEN_STATIC`: **the interaction vocabulary is embedded as a cursor table.** `0x121245C0`, stride 3 dwords, 30 entries, IDs 0–29 → `data\Cursors\*.ani`, copied by the constructor at `0x1202935F` and loaded via `LoadCursorFromFileA` at `0x12029382`. The states are: free movement, melee attack, ranged/distance attack, cast, take, open, talk, NPC turn, travel to another location, save, and a blocked state (`noway`), plus all eight compass directions. 19 distinct assets are referenced.
- `PROVEN_STATIC` (layout): the cursor object keeps an HCURSOR table at `this+0x04+index*4`, the current index at `this+0x108`, and the last-applied cursor at `this+0x10C`; `0x12029609` reconciles via `GetCursor`/`SetCursor` and only calls `SetCursor` on a mismatch.
- `LIMITATION`: offset `0x108` is **not unique** to the cursor object — a sweep returns 257 `0x108(%reg)` references across unrelated code. The cursor-ID selector was therefore not isolated. Note: the raw `0x108(%reg)` grep also matches stack slots and unrelated bases, so 257 is an upper bound, not a signal.
- `PROVEN_STATIC`: **Client.dll is a library, not the host.** Its export table contains exactly one name, `GetClientAPI` (`0x120CA88C`), which stores its first argument in the global `0x121112F0` and fills a caller-provided 0x58-byte struct with ~17 Client.dll callbacks. The mouse-click sink `0x120C9A62` forwards `(msg, wParam, lParam)` to vtable slot `+0x08` on `[host+0x90]`. So Client.dll does **not** convert a click into a world coordinate.
- `PROVEN_STATIC`: **142 command registrations (141 named)** via `pushl $string ; pushl $callback ; calll *0x4(%eax)` on `0x12110F44`, reached from the host-invoked client entry callback `0x120C9CC0` → `0x120365E8` (**cadence UNKNOWN**; it reads a scaled host time field, consistent with a frame tick but not established). Namespaces: `gv_`×48, `vk_`×48, `sv_`×8, `cc_`×10, `ch_`×6, `cl_`×4, `d_`×7, `ai_`×2, `r_`×2, `net_`×2, 4 unprefixed. One registration has an empty name.
- `PROVEN_STATIC`: **save formats decoded.** `.sav` begins with ASCII magic `Goldenland II save `, then u32=17, a run of u16s `[2026, 9, 3, 9, 14, 23, 37, 211]`, then an NUL-padded label `Quick save` at offset 40. The `.hero` record is little-endian dwords: dwords 0–6 = 5, dword 9 = 10, dword 10 = 300, dword 43 = 77, and dwords 47–59 are a run of `0xFFFFFFFF` sentinels.
- `PROVEN_RUNTIME`-corroborated: those `.hero` values **independently reproduce the runtime character-creation screen** — seven attributes at 5, `Очки распределения` = 10, `Очки опыта` = 300. Two independent sources agree.
- `PROVEN_STATIC`: **the `.sav` header is a 19-byte magic `Goldenland II save `, a u32 (17 in slot0, meaning UNKNOWN), then a 16-byte Win32 `SYSTEMTIME` at offset 0x18**, then a NUL-padded slot label at 0x28. Verified on all ten slots: header timestamp within 2s of each file's mtime, and the embedded day-of-week correct in 10/10 cases. Two independent checks agreeing across files spanning 2025 and 2026.
- `PROVEN_STATIC`: **the `.sav` payload is zlib-compressed and fully decodable.** Layout: 104-byte header, then `[u32 uncompressed_len][u32 compressed_len][zlib stream]` at 0x68. All ten slots decompress; the u32 always equals the true decompressed length. Entropy drops 7.911 → 3.142 bits/byte, confirming structured plaintext rather than encryption. The 104-byte header boundary is the same 0x68 the client pushes — the client's record size IS the header.
- `PROVEN_STATIC`: **decompressed payload is a chunked named format** — root magic `BT_SCRN`, seven sections (`BT_SCRN`, `BT_INFO`, `BT_VARS`, `BT_TRIBE`, `BT_DIARY`, `BT_HSTRY`, `BT_HERO`), 1057 readable strings, **572 level identifiers** and **393 `*_povtor` NPC spawn names**. Current level is `L1_3`, matching fixtures and the observed runtime session; `ShurbaHal_guardian_povtor` matches the tutorial NPC Чурба-Хала. Section glosses are interpretation; the tags themselves are read from the file.
- `PROVEN_STATIC`: **the save file is a record stream.** After the header and the `BT_SCRN` world blob comes `[u32 count]` and that many per-level records, each `[u32 namelen][name][u32 A][u32 declen][u32 clen][zlib]`, every payload starting `BT_PNAME`. slot0's arithmetic closes exactly (8 + 4 + 12 + 4430 = 4454 = the full trailer, no slack) and slot1's count field of 114 yields exactly 114 records with no residue. Records hold per-area name rosters (`L1_2.P382_Weaponary_Leader`). Record count tracks travel: slot0/slot7 hold 1, slot8 holds 2, slot1 holds 114.
- `PROVEN_STATIC`: **the save serializer lives in Client.dll.** `BT_SCRN` (0x1212C9AC), `BT_INFO` (0x1212C9B8), `game_save (%s), %d` (0x1212C9EC), `game_load %d` (0x1212C9DC) and `Saves\slot%d.sav` (0x1212C980) all cluster in one `.rdata` region. The five other tags (`BT_VARS`, `BT_TRIBE`, `BT_DIARY`, `BT_HSTRY`, `BT_HERO`) and `BT_PNAME` are **absent** from this module's strings — so those sections are produced elsewhere. Scoped to this image only.
- `PROVEN_STATIC`: **the header decode is independently confirmed by a format string.** `%02d:%02d %02d.%02d.%d` is exactly the SYSTEMTIME order recovered from the file (hour:min, year.month.day), which also explains the 64-byte label field at 0x28 as a formatted timestamp rather than a save name.
- `PROVEN_STATIC`: **the save serializer is located in Client.dll** as a contiguous group at `0x12088300–0x12088E00`. Every string in the cluster resolves to a real `push imm32` site: `Saves\slot%d.sav` at `0x1208830A`/`0x120884B4`, `BT_SCRN` at `0x12088532`, `BT_INFO` at `0x12088576`, `game_save (%s), %d` at `0x12088D3E`, `game_load %d` at `0x12088CC9`, and `scripts\ui\save_load_menu.scr` at `0x1208941C`. This **independently confirms** the earlier `0x1208830A`/`0x120884B4` consumers.
- `PROVEN_STATIC`: **the 104-byte header convergence is re-confirmed in code.** `0x12088331` is the byte pair `6a 68` = `push $0x68`, inside the same function that pushes the slot path 0x27 bytes earlier; `0x1208851F` is a second `push $0x68` in the BT_SCRN/BT_INFO function. The on-disk 104-byte boundary, verified in all ten files, matches a 104 constant pushed by the code that builds the path.
- **The mapping defect suspected in iteration 15 is RETRACTED.** It was not a PE mapping error at all — the section table was correct and the earlier xref report was right; the zero-result came from an **off-by-one slice** in my reference scanner (`w[1:] == pat` compared 3 bytes against a 4-byte pattern). The strings live in `.data1`, not `.rdata`.
- `PROVEN_STATIC`: **instruction-aligned decode at the 104-sites.** `0x1208832E`: `push ebx / push $1 / push $104 / push edx / call 0x120E6F84` — cdecl gives `(edx, 104, 1)`, a memset-shaped 104-byte fill. `0x1208851F`: `push $104 / call 0x120012A4` then `lea ecx,[ebp-0x24]`, consistent with a 104 allocation in the BT_SCRN/BT_INFO writer. `push $104` occurs at **exactly** those two sites in the save module.
- `PROVEN_STATIC`: **the resource tree is packed** — neither `engineres\` nor `scripts\ui\` exists on disk in the disposable base or in `E:/Games/zlato2`, so `scripts\ui\save_load_menu.scr` must come from the archive. This independently corroborates the non-multiplayer reading of `BT_PNAME`, whose `.scr`/`age`/`pos` tokens are script binding names matching the `scripts\ui\*.scr` convention.
- `PROVEN_STATIC`: **Server.dll writes six of the eight save chunks.** Scanning every file in the game directory: Client.dll has `BT_SCRN`/`BT_INFO`; **Server.dll has all eight** (`BT_SCRN`, `BT_INFO`, `BT_VARS`, `BT_TRIBE`, `BT_DIARY`, `BT_HSTRY`, `BT_HERO`, `BT_PNAME`); GoldenLand.exe, dare.dll and version.dll have **none**. The eight tags form a **12-byte-stride table** at `0x1408FF64` in `.data1` — a tag→handler table, not eight literals.
- `PROVEN_STATIC`: **Server.dll exports exactly one symbol, `GetServerAPI`** (ordinal 1), structurally mirroring Client.dll's `GetClientAPI`. Both are peer plug-ins receiving a host object — consistent with a host/engine layer above both, though which is loaded first is unproven.
- `PROVEN_STATIC`: **Server.dll is the simulation/world module, NOT a network peer.** Its entire import table is 4 DLLs / 84 functions — KERNEL32 (81), USER32 (`MessageBoxA`), ADVAPI32 (`GetUserNameA`), WINMM (`timeGetTime`). **No** ws2_32/wsock32/wininet/winhttp/urlmon, **no** socket/connect/send/recv/bind/listen/accept, **no** HTTP, **no** DNS resolution. `GetServerAPI` names an internal world half, not multiplayer. (`WINMM` only matched a naive `win*.dll` filter and contributes a timer.)
- `UNKNOWN`, deliberately not closed: **header offset 0x14**. What is proven is narrower — `[ebp-0x290] == 0x11` selects a branch rendering a timestamp into an **object** field at `[ebp-0x18]+0x118`. That is not the on-disk label at 0x28. slot0 renders `14:23 2026.09.9`; its 0x28 label is `Quick save`. **Two distinct fields**, and the 64-byte on-disk label remains unidentified.
- `PROVEN_STATIC`: **save and load are separate functions sharing one tag table.** The world-record writer (~`0x14031C40`) emits `BT_SCRN`, `BT_INFO`, `BT_VARS`, `BT_TRIBE`, `BT_DIARY`, `BT_HSTRY`, `BT_HERO` in order; a reader (~`0x14032300`) dispatches the same tags with a different helper (`0x14001084` vs `0x14001000`). `BT_PNAME` is separate at `0x14032C7E`/`0x14036CB6`, consistent with it being a per-level record. World data is reached through vtables (`[edx+0x50]`, `[eax+0x28]`, object at `0x14088E30`), so owner classes are still unnamed.
- `CORRELATION`: the first chunk is written with constants `0x177` = 375 and `0x1F4` = 500 — the same values seen right after the `BT_SCRN` magic in the decompressed payload. Strong, not proven.
- `PROVEN_STATIC`: **`GetServerAPI` is at `0x1405CBF0`** (RVA `0x5CBF0`), pairing with Client.dll's `GetClientAPI` at `0x120CA88C`. Two single-export peer modules.
- `PROVEN_STATIC`: **the write path is anchored to the save directory.** The function at `0x14031B64` (SEH frame via `fs:[0]`, `0x30C` = 780 bytes of locals, builder at `[ebp-0x2FC]`) begins by calling **`CreateDirectoryA("Saves", 0)`** — IAT slot `0x1407705C` resolves through the import directory to `KERNEL32!CreateDirectoryA`, and the operand string `Saves` sits at `0x1408FF5C`, just before the tag array. Any suggestion that this is a file-open is wrong: it creates the directory before any chunk is written.
- `PROVEN_STATIC`: **`call 0x14001000` is a string assign/append on the builder** (thiscall, `ecx` = `[ebp-0x2FC]`), which is what makes `push tag; lea ecx,[ebp-0x2FC]; call 0x14001000` a tag write. The read path uses `0x14001084` in the same slot.
- **The 12-byte-stride region is a tag STRING array, not a tag→handler table.** Eight 12-byte entries = 96 contiguous bytes, and 12 bytes is exactly `BT_XXXX ` + 4 NULs — no room for an interleaved pointer. The earlier "handler table" framing is withdrawn; the tag→function mapping comes from code xrefs, not the array shape.
- **Provenance correction**: the constants `0x177` (375) and `0x1F4` (500) are pushed to the `[edx+0x50]` call in the `BT_SCRN` branch, meaning **UNKNOWN**. No review proposed them as "candidate counts"; that framing was unsourced and is withdrawn. They only coincide numerically with values after the `BT_SCRN` magic.
- `PROVEN_STATIC`: **per-character flags are a bitmap, not individual fields.** `0x14027F7C`, called from both the early writer path and the `BT_HERO` branch, reads a bit count at `this+0x1CFC` and walks bytes at `this+0x1CF8`, forming mask `1 << (index & 7)` and ANDing against the byte — a bitfield iterator. The `BT_HERO` chunk therefore serialises the character's boolean state as bits. Bit assignments unknown.
- `PROVEN_STATIC`: **the `BT_SCRN` payload comes from a world interface fetched through a factory.** `0x14031C37` loads a global singleton at `0x140891BC`, calls vtable `+0xCC`, and stores the returned object at `[ebp-0x18]`; that object is what `[edx+0x50]` serialises. So the world data is not owned by the save function's own `this`.
- `PROVEN_STATIC`: **`0x14027F7C` is `find_first_set_bit(this)`** — it returns the index of the first set bit, or `-1` if none, by scanning forward (`shr ebx,3` byte index, `and ecx,7` bit, `shl al,cl` mask, `and al,dl` test, `jne` on a set bit to `0x1402811A`, which returns that index). This is stronger than "an iterator": a caller can enumerate the character's whole flag set by looping.
- `PROVEN_STATIC`: **two reusable struct offsets** — byte array at `[this+0x1CF8]`, bound at `[this+0x1CFC]`, plus a limit field `[this+0x256C]` compared against the bit index in the `BT_HERO` branch (loop continues at `0x14031E3C`). `this` is the writer's `[ebp-0x14]`, confirmed by `mov ecx,[ebp-0x14]` immediately before both call sites. Class name still UNKNOWN; the offsets are the reusable part.
- `PROVEN_STATIC`: **`BT_SCRN` preamble mapped** — 8-byte tag `BT_SCRN ` (7 chars + trailing space, as the code literal reads), then u32 **+8 = 750008**, u32 **+12 = 500**, u32 **+16 = 375**, all byte-identical across all ten slots. The last two are exactly the constants pushed to the `[edx+0x50]` call, so the earlier "correlation" is now a **verified field mapping**. Per-save state starts at offset 20 (zero in slots 0/4/7/9, non-zero elsewhere). A parser can skip a fixed 20-byte preamble.
- `PROVEN_STATIC`: **`BT_INFO`'s string field is the username.** `0x1407FCC8` is a settings entry fetched via vtable `+0x14` with key `cl_username` and default `Noname`; the save appends the resulting string at `entry+4`. Ten keys decoded: `gv_addon`, `gv_debug_dialog`, `cl_GXFps`, `cl_console_time`, `cl_mini_console_lines`, `cl_username`, `Noname`, `cl_traffic`, `cl_bpf`, `cl_bpd` — the `gv_`/`cl_` prefixes match two namespaces from Client.dll's 142-command registry, so the settings and command namespaces are shared. Corroborated by Server.dll importing exactly one ADVAPI32 call, `GetUserNameA`.
- `PROVEN_STATIC`: **one shared settings registry across both modules.** Server.dll holds 76 `cl_`/`gv_` key literals, Client.dll 74, and **74 are byte-identical** — all 11 `cl_` and 63 `gv_`, each module keeping its own copy in its own `.data1`. Server.dll alone adds `gv_pause_between_turn` and `gv_pause_start_round`. This **upgrades** the previous "shared namespace" inference, which rested on prefix matching alone.
- `PROVEN_STATIC` (names corroborate earlier inference): the recovered variable names independently confirm the subsystem glosses recorded in the command-registry evidence — `gv_map_walker`, `gv_change_location`, `gv_monster_{min,max}_dist`, seven `gv_minimap_*`, five `gv_sound_*`, `gv_item_transaction_timeout`, `gv_Weather_{min,max}_delay`. Those descriptions were inferred from names; they are now backed by the actual variables.
- `PROVEN_STATIC`, carefully bounded: the game has **`gv_is_multiplayer` and `gv_tcpip_ok`** variables. This does **not** contradict "Server.dll imports no networking" — a mode flag can exist for a path the shipped build never exercises. Whether multiplayer is reachable at all remains UNKNOWN.
- **Method lesson 13**: I asserted `cl_hero_name` existed in Server.dll without checking. A recount showed the server-only keys are `gv_pause_between_turn` / `gv_pause_start_round`, and there is no `cl_hero_name` anywhere. Corrected in place. Sums that do not add up are a bug report against your own work — 64+11=75 did not match the stated 74, and that mismatch was the only evidence the claim was wrong.
- **Method lesson 12**: the identity-mapping bug recurred a **third** time (iterations 20, 24, 25) and this time it hid the actual finding — the bytes I dismissed as "float tables, not strings" were the settings keys, and decoding them with the section map produced the whole registry. A wrong read does not merely fail to confirm a hypothesis; it manufactures a false one. Make the section-mapped accessor the only way data is read, rather than a fallback.
- **Method lesson 11**: check arithmetic before recording it — from *both* directions. I read u32s one byte early and wrote 192002080/128000/96000 into evidence, which are all 256× too large; a review's index offsets were also off by one, and its replacement value 750392 was simply wrong arithmetic (`b8 71 0b 00` is 750008). The byte-level cross-check caught both, but only because the value was recomputed from the raw bytes rather than trusted. For a fixed-width field, always index bytes explicitly.
- **Method lesson 10**: concrete offsets beat names. A vtable owner class is only as useful as the fields behind it — pinning `[this+0x1CF8]`/`[this+0x1CFC]`/`[this+0x256C]` is directly usable by a reimplementation, whereas naming the class would have been another label with nothing behind it.
- **Method lesson 9**: structure a reverse-engineering target around the *access patterns*, not just the functions. Three patterns here — a factory-sourced world interface, a flag bitmap, and an info singleton — are more useful to a reimplementation than any single chunk body, because each chunk's content is owned by one of them.
- **Method lesson 8**: an inconclusive control is worse than none. `GetServerAPI`'s export address was used to validate the xref scan, but a DLL does not normally reference its own export — zero results proved nothing. The control is now a known-used internal string (`Saves`, one reference).
- **Method lesson 7 (a mapping regression, caught by control)**: the first xref scan computed tag VAs as `ImageBase + file_offset`. Server.dll `.data1` has VA `0x8C000` but raw `0x80000`, so every tag VA was off by `0xC000` and **all eight tags scanned zero** — which would have read as "these tags are unreferenced". The control was `GetServerAPI`, a known-used symbol that also scanned zero and landed in `.rdata` instead of `.text`. Same lesson as iteration 16: a known-used symbol returning zero means the scan is broken, never that the reference is absent.
- **Method lesson 6**: a module's *name* is the weakest evidence about its role. `GetServerAPI` invites a multiplayer conclusion that the import table refutes outright — settled in one cheap check instead of being asserted and later retracted. Check imports before naming a role.
- **Method lesson 5**: two equal constants — a `cmp eax, 0x11` and the u32 at header offset `0x14` — are not a link. The branch body had to be decoded to test it, and only then did the correlation fail: the branch renders the timestamp, but slot0's actual label field holds `Quick save`. **0x14 remains UNKNOWN.** Reading the branch was what caught this; the coincidence alone would have shipped a false claim.
- **Method lesson 4**: a linear byte sweep is not a disassembler. Unaligned bytes decode as plausible-looking garbage; an external review caught one (`0xec4be852`) and was itself off by one on the call site, so raw bytes settled it — `0x12088333` is `0x52`, the `e8` is at `0x12088334`, and the target is `0x120E6F84`, not `0x12136F83`.
- **Method lesson 3 (two defects in sequence)**: when a reference scan returns zero for a string that is demonstrably used, suspect the scan before the mapping. A control on a known-used string is mandatory before declaring an address wrong. Diagnosing from the failure mode rather than the first plausible cause would have saved an iteration.
- **Method lesson 2**: an unexplained remainder in a structured format is a structure question, not a footnote. The "trailing bytes" I logged as unexplained were the largest single region in half the files.
- **Method lesson (recorded)**: a `78 DA` zlib magic WAS detected at offset 112 in slot0 and dismissed without decompressing there; the follow-up probe then used offsets 40–1024 and skipped 112, producing a false negative. Last iteration's retraction of 'compressed' was therefore also wrong, and has been re-superseded — the original instinct was closer to the truth. A magic that is found must be tested where it was found before being ruled out.
- `PROVEN_STATIC`: the `.sav` body is **not** a fixed 104-byte repeating record. None of the ten slot sizes divides by 104, and they span 52,716–510,851 bytes (10x). The 104 bytes from the client is an in-memory structure size, not an on-disk element.
- `UNKNOWN` and explicitly not claimed: that the `vk_*` actions bind to specific key codes (the code→action table is not recovered here), that all commands are reachable in gameplay, and **anything about how the avatar moves** — `vk_up_arrow` is an action name, not proof that arrows drive movement.
- `HYPOTHESIS`: DxWnd's screenshot output, if any, is configured by a profile key rather than a fixed directory. Unverified — no bundled DxWnd documentation exists in the repo or the runtime copy.

## Open questions

- Which key advances GoldenLand from the main menu, and what does each menu item require?
- What does the save/load flow need to reach a specific scene deterministically?
- Where does DxWnd put its screenshot, if it produces one at all for this profile?
- What is the save format, and can a copied save be loaded deterministically?
- Where does the port target live, and what is its current state relative to recovered contracts?

## Candidate next tasks

Ranked by expected information gain for the whole-game reimplementation:

1. Decode the per-chunk body layout — start with `BT_INFO` (smallest, yields the level ID directly), then `BT_HERO`. This is the game-state schema itself.
2. Identify which module supplies the object passed to `GetClientAPI` — the click→world mapping lives there, not in Client.dll.
3. Identify the cursor object's type via its constructor `0x1202935F`, then take typed references to find the cursor-ID selector.
4. Recover the VK-code→action binding table for the `vk_*` namespace, so the 48 action names gain concrete keys.
5. `BLOCKED: needs USER_AWAY_RUNTIME_ALLOWED` — held-key sweep, idle-control calibration, Alt-F12 `Shot*.bmp` test, explicit-save trigger.

## Current NEXT

Background-safe: parse `Saves/slot0.sav` and `Saves/Вертас.hero` looking for a 104-byte repeating record, a header, and any magic/version field. The client writes these exact paths.

## Failed approaches / do not repeat

- Five of the six `20260928T*Z-render-*` runs failed at the foreground gate; the sixth (`20260928T200026`) failed at WinError 299 during discovery and needed manual orphan recovery. All are superseded by the 2026-10-03 successes; do not re-derive them.
- `20260928T200026`'s WinError 299 came from eager `_modules()` inside the discovery poll. Discovery uses `process_rows()`; module validation runs after stabilization. Do not reintroduce the eager pattern.
- Keyboard-only input against the menu: four ENTER presses and one DOWN produced no state change. Do not spend more runs on keyboard-only menu navigation.
- A bare `SetCursorPos` + click at the correct client coordinate does nothing. The working pattern is move-in-steps then press-and-hold; always use `_move_and_click`.
- `path.save(image)` / `image.save(path)` mistakes raise `AttributeError` and burn runs; the image object owns `save`.
- Reading the DxWnd log by a fixed tail window or by mtime fails: the log is ~122 MB, accumulates, and is truncated per session. Read from the pre-launch offset after the launcher exits.
- Background-window capture remains refused by policy: a desktop crop while another app is foreground captures that app.
- PowerShell `Get-Process` with `$_.Name` interpolation floods output. Use the repo's Toolhelp helpers.
- Killing processes by remembered PID without an ownership check. Always verify the image path first.

## Runtime fixtures available

- Disposable tree: `runtime/disposable/{base,work}` with `baseline.json`; `reset` restores and re-verifies hashes.
- Private DXWnd profile: `runtime/disposable/work/dxwnd/dxwnd.ini`, retargeted to the work game tree, with `printscreen=0x7B` under `[keymapping]` and `ENABLEHOTKEYS` in the target flags. `_profile_mapping()` rewrites this after every reset.
- Original save fixtures: `E:\Games\zlato2\Saves` and `E:\Games\zlato22\Saves` — read-only; copy before use.
- Optional scene fixture: `fixtures/l1_3-door-254-110.md` (door/render workstream only, not a gate).
- Procmon: `.vendor/sysinternals-procmon/Procmon64.exe`.
- Ghidra headless: `C:\Users\serfe\AppData\Local\ghidra_12.1.2_PUBLIC\support\analyzeHeadless.bat`; Java 21 in PATH.
- Address manifests: `tools/address-manifest.json` (use for targeted disassembly reads only).

## Evidence created

This window:

- `AUTONOMOUS_RE_LOOP.md` — created.
- `AUTONOMOUS_RE_STATE.md` — created.
- `evidence/native-render-capture-pipeline-20261003.json` — capture pipeline proven, readiness timing, DxWnd hotkey provenance, native-screenshot gap.
- `evidence/native-character-creation-20261003.json` — input contract (mouse-driven UI), character creation screen contents. Its "DirectInput stack" wording was later CORRECTED: the client imports no DirectInput.
- `evidence/native-gameplay-reached-20261003.json` — full path to playable gameplay, reproduction command, scene and HUD inventory, keyboard-delivery trace.
- `evidence/native-tutorial-dialogue-20261003.json` — tutorial branch progression, option coordinates, and the negative result that no save is written.
- `tools/_native_render_readiness.py` — render timeline probe that produced the readiness timings.
- `tools/_native_menu_input.py` — `BLOCKED: needs USER_AWAY_RUNTIME_ALLOWED`. Input-sequence runner that produced the character-creation, gameplay and tutorial evidence files.
- `evidence/client-vk-dispatch-table-20261003.json` — VK jump table at `0x1212555C`, WndProc dispatcher, per-key handler map, breakpoint candidates.
- `evidence/client-input-architecture-20261003.json` — scoped absence of DirectInput in the validated image; `GetKeyState`/hook/Ctrl-shortcut mapping with exact addresses.
- `evidence/client-arrow-field-semantics-20261003.json` — neutral xref record for the five arrow-handler fields, replacing inferred "camera index" / "text buffer" labels.
- `evidence/client-cursor-table-20261003.json` — the 30-entry cursor ID→asset table, cursor object layout, and the offset-collision limitation.
- `evidence/client-command-registry-20261003.json` — 142 command registrations (141 named) across 11 namespaces, plus the `GetClientAPI` host/client boundary finding.
- `evidence/client-save-subsystem-20261003.json` — save path templates, the 104-byte slot record, and the `build_save_list` / `show_quick_save` dispatchers.
- `evidence/save-format-baseline-20261003.json` — `.hero` dword layout, runtime cross-validation of the attribute values, and slot sizes. Its compression claim is WITHDRAWN.
- `evidence/save-header-timestamp-20261003.json` — `.sav` header including the `SYSTEMTIME` timestamp. Its encoding hypothesis is SUPERSEDED.
- `evidence/save-container-format-20261003.json` — save container and chunk vocabulary.
- `evidence/save-record-stream-20261003.json` — **file-level grammar**: header + BT_SCRN + per-level BT_PNAME record stream. Authoritative for save format.

Already existing and authoritative for the render question (do not regenerate):

- `runs/20260928T201203.211439Z-render-4e540386/manifest.json` — last clean render attempt; foreground gate failure; HKCU restored, disposable reset verified, external source unchanged.
- `runs/20260928T201203.211439Z-render-4e540386/diagnostics/game-dxwnd.log.tail.txt` — proves `ENABLEHOTKEYS` and `keymapping[10](printscreen)=0x7b` for the launched copy.
- `runs/20260928T201203.211439Z-render-4e540386/foreground-owner.json` — the competing foreground process identity.
- `runs/20260928T200026.747696Z-render-a8aa1632/recovery.json` — orphan termination and post-recovery reset.
- `evidence/native-client-2e1fc-validated-20260923.json` and sibling 20260923 door artifacts — validated Client.dll runtime hit; correlation only, no door polarity.

## Commits made

- `cf2f09e` docs: add autonomous RE loop charter and mutable state — the charter and this file only.
- Harness work this iteration (`automation/render_capture.py` readiness gate, log-offset evidence, post-cleanup check; new `tools/_native_render_readiness.py`) is still uncommitted pending the ownership question below.

Pre-existing uncommitted working tree (not mine, not committed — preserve and stage deliberately, never blanket-commit):

- modified: `automation/lifecycle.py`, `automation/monitored_run.py`, `automation/test_monitored_run.py`, `docs/RUNTIME_HARNESS_GAP.md`
- untracked: `automation/disposable.py` (126 lines), `automation/render_capture.py` (568 lines)

## Blockers

- **Runtime experiments are MODE-BLOCKED, not globally unblocked.** The user is present and active, so mode is `USER_ACTIVE_BACKGROUND_ONLY`: no GoldenLand/DXWnd launch, no foreground acquisition, no input. Runtime work resumes only when the mode flips back to `USER_AWAY_RUNTIME_ALLOWED`.
- **Unresolved ownership question:** the four modified files and two untracked files predate this window. Inspect diffs before reshaping them; if they are the project's in-progress harness, they may be committed as one coherent milestone after the capture path proves out. If any were user edits, leave them unstaged.
- `docs/AUTONOMOUS_RE_HANDOFF.md` is historical, not current authority. It states there is no git repository at the project root (git works here), that no disposable runtime exists (`automation/disposable.py` implements one), and that game launch and scene loading require the user (`automation/render_capture.py` and `automation/monitored_run.py` launch autonomously). Its §2 runtime-provenance results and §11 do-not-redo list remain useful. Prefer live `git` output and the harness code over its environment claims.

## Last iteration

Iteration 14 established the file-level grammar. Method: last iteration logged unexplained 'trailing bytes' ranging 4 KB-289 KB; instead of leaving them as a footnote I scanned the trailer, which contains the level name 'L1_3' and a second 78 DA stream. Walking it revealed a record stream - a leading u32 count, then that many records of [u32 namelen][name][u32][u32 declen][u32 clen][zlib], each payload tagged BT_PNAME. Two independent confirmations: slot0's byte arithmetic closes exactly with zero slack, and slot1's count field of 114 parses into exactly 114 records with no residue. The record count scales with travel (slot0/slot7 hold 1, slot8 holds 2, slot1 holds 114), so a level record is appended per level entered. Next iteration starts at **Current NEXT**: grep Client.dll for the BT_ tags.