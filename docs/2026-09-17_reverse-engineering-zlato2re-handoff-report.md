# zlato2re: handoff-отчёт по текущему reverse engineering

Дата: 2026-09-17  
Проект: `G:\\ws\\zlato2re`  
Статус: дальнейший reverse engineering остановлен по запросу; ниже зафиксировано только фактически выполненное.

## Краткий вывод

Работа продвинулась по двум разным слоям:

1. В `Server.dll` восстановлена значимая часть private arena allocator mode 2: создание 4 MiB reservation, initial commit, lazy recommit, address-to-descriptor mapping, existing-page allocation и page trim.
2. В `Client.dll` статически восстановлена большая часть общего drawable/render dispatch пути и подготовлена инфраструктура для native trace, но target-scene runtime trace для двери и полноценный trace whole-game пока не получены.

Главное ограничение: это ещё не восстановление всей игры. Имеется набор доказанных локальных контрактов, но нет end-to-end доказательства цепочки `launch → load → menu → scene → gameplay → save → replay` и нет независимого измеримого критерия, который позволил бы честно назвать весь проект завершённым.

Оценка покрытия конечной цели «воспроизвести всю игру в zlato2re с native parity»: ориентировочно 20–25%. Это экспертная оценка по покрытым подсистемам, не измерение строк кода или функций.

---

## 1. Цель reverse engineering

### 1.1 Исходная цель

Проект — лаборатория полного reverse engineering GoldenLand 2, а не только renderer. Нужно восстановить native behavior настолько, чтобы:

- понять форматы и overlay ресурсов;
- восстановить ABI и ключевые native contracts `GoldenLand.exe`, `Client.dll`, `Server.dll`;
- получить воспроизводимые native traces;
- построить portable replay/model без зависимости от x86 ABI;
- затем реализовать подтверждённое поведение в `zlato2`/`zlato2re`.

Формальный scope зафиксирован в `FULL_GAME_SCOPE.md` и `START_FULL_GAME.md`.

### 1.2 Что считается успехом

Текущий проектный критерий успеха должен быть end-to-end:

```text
clean runtime/resource inventory
→ reproducible native fixture
→ stable trace with provenance
→ PROVEN native contract
→ portable replay/model
→ behaviorally equivalent implementation in zlato2
→ verification across whole-game fixtures
```

Для отдельной подсистемы успех — это evidence chain:

```text
claim → address/function range → trace or disassembly → replay/check → status
```

Это закреплено в `EVIDENCE_CONTRACT.md`.

### 1.3 Возникшие промежуточные задачи

В процессе появились следующие отдельные задачи:

- разделить whole-game scope и optional door/render workstream;
- восстановить runtime launch constraints через DXWnd;
- каталогизировать native modules, imports/exports, strings и адресные диапазоны;
- получить native callback/dispatch ABI;
- разобраться с `Client.dll` drawable sorting и phase dispatch;
- восстановить `Server.dll` startup contracts и allocator mode 2;
- создать evidence JSON + validator scripts, чтобы claims не оставались prose-only;
- отделить `PROVEN`, `INFERRED`, `OPEN`, `CONTRADICTED`;
- не использовать текущий TypeScript renderer как источник native semantics.

### 1.4 Изменение первоначального фокуса

Первоначальный исследовательский brief был ориентирован на native drawable registration, sorting, phase dispatch и закрытую дверь в сцене `(254,110)`. Затем scope был расширен до полного game inventory и ABI tracing. Это правильное расширение: проектные документы прямо запрещают делать door renderer единственным startup gate.

Однако фактически большая часть последних срезов ушла в низкоуровневые `Server.dll` startup/allocator contracts. Это дало хорошие локальные доказательства, но не приблизило напрямую к playable whole-game parity так быстро, как scene/save/dialogue/combat fixtures.

Критерий успеха всего проекта всё ещё не превращён в численную acceptance matrix по всем подсистемам. Это открытый организационный риск.

---

## 2. Исследуемая система

### 2.1 Программа и компоненты

Исследуется GoldenLand 2 — Win32/x86 game. Основные native components:

- `GoldenLand.exe` — основной процесс игры;
- `Client.dll` — client/render/UI-side logic;
- `Server.dll` — server/game-logic/support logic, включая allocator и callbacks;
- оригинальные `Data/` PAK archives;
- оригинальные saves в `Saves/`;
- DXWnd runtime copy для воспроизводимого запуска на текущей системе.

Project lab:

```text
G:\ws\zlato2re
├── runtime/original-game/   -> E:\Games\zlato2
├── runtime/dxwnd-game/      -> E:\Games\zlato22
├── resources/               -> manifests, PAK tooling, legacy extracted tree
├── probe/                   -> Win32/x86 ABI-sensitive instrumentation
├── replay/                  -> portable JSONL trace validation/model
├── tools/                   -> Python/Node extraction and validation tools
└── evidence/                -> immutable-ish raw/derived evidence and validators
```

### 2.2 ОС и архитектура

- Host: Windows 11 Pro, `10.0.26200`, x64.
- Target native code: Win32/x86 PE.
- Probe ABI: x86; возможны `__thiscall`, vtables, packed layouts и in-process hooks.
- Runtime launch: через DXWnd, а не прямой запуск `GoldenLand.exe`.
- DXWnd copy требует 100% system scale и дополнительный `version.dll`.

### 2.3 Runtime launch chain

Из `runtime/manifest.json`:

```text
runtime/launcher/dxwnd_zlato2.lnk
  → E:\Games\dxwnd\dxwnd.exe /R:1
  → working directory E:\Games\dxwnd
  → target runtime copy E:\Games\zlato22
  → dxwnd.ini + version.dll
```

Прямой запуск `GoldenLand.exe` не считается эквивалентным: в текущем окружении native rendering без DXWnd не работает корректно.

### 2.4 Ресурсы и упаковка

- `runtime/original-game/Data` — original archives.
- `runtime/dxwnd-game/Data` — DXWnd-copy archives.
- `resources/pak-manifest.json` — archive entry inventory/hashes.
- `resources/pak-base-manifest.json` — base variant.
- `resources/pak-patch-manifest.json` — patch variants.
- `resources/unpacked/` — junction на `G:\ws\zlato2\public\assets`, но это legacy mixed tree и не authoritative evidence.
- `*.update.3.pak` — отдельные revision variants; их нельзя склеивать в один authoritative overlay.
- `tools/pak/` — JS и copied C# Burut PAK decoder sources plus `BurutPak.exe`.

### 2.5 Архитектурная схема текущего понимания

```mermaid
flowchart LR
    L[DXWnd launcher] --> G[GoldenLand.exe]
    G --> C[Client.dll]
    G --> S[Server.dll]
    C --> R[drawable registration]
    R --> Q[qsort/comparator]
    Q --> P[phase dispatch]
    P --> K[kind-specific render handlers]
    S --> A[mode-2 arena allocator]
    A --> D[page descriptors]
    A --> M[lazy commit / trim]
    G --> F[Data PAK + saves]
    C --> T[probe / native trace]
    T --> J[JSONL trace]
    J --> V[portable replay validators]
    V --> Z[future zlato2 implementation]
```

Эта схема отражает установленную структуру, но не означает, что вся стрелка до `zlato2` уже реализована или доказана runtime trace.

### 2.6 Сетевые сервисы, IPC и внешние компоненты

Доказательств network service, remote endpoint или отдельного IPC protocol в текущем worklog нет. Исследование в основном static native analysis, local runtime launch и process instrumentation. Не следует предполагать отсутствие сети как факт системы: только то, что она пока не была доказательно исследована.

Файлы состояния — прежде всего saves и runtime configuration. Рабочие правила запрещают изменять external game projects и требуют сохранять outputs только в `zlato2re`.

### 2.7 Версии и hashes

`runtime/inventory.json` contains the known snapshot for both `E:\Games\zlato2` and `E:\Games\zlato22`. The recorded original and DXWnd hashes/sizes match for the main native modules: `GoldenLand.exe` 372736 bytes, SHA-256 `7854019e6c0a6c2bfde6425c5799afca654d174a31cdaa7a624c3e17842109ff`; `Client.dll` 1331200 bytes, SHA-256 `fbf213b4b820e767a529556d0f7e4d29ee2202e7e39c3e49043f49d55dab5c16`; `Server.dll` 589824 bytes, SHA-256 `418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837`. The DXWnd copy also records `version.dll` 783360 bytes, SHA-256 `81a67d01f7ba6c4739f399d5ffe59dfd76244ec3cd33c3e0233ebb9376eb3a2a`, and `dxwnd.ini` 23 bytes, SHA-256 `396777a16d0084015d6bbad7b4e1041c8a0416a270a1c150ccb895276c7b9a12`. These are snapshot facts, not a guarantee that external files remain unchanged; run `python tools/snapshot_runtime.py` and compare hashes immediately before any new native trace. Address evidence must be interpreted against these exact module identities.

---

## 3. Что установлено достоверно

Ниже только claims, имеющие прямую disassembly/runtime evidence. Гипотезы вынесены в раздел 4.

### 3.1 Evidence contract и воспроизводимость

**Вывод.** Проект различает `PROVEN`, `SUPPORTED`, `INFERRED`, `OPEN`, `REJECTED`; raw pointers не должны быть stable object identity.

**Как получено.** Прочитан и принят проектный `EVIDENCE_CONTRACT.md`; для новых allocator findings написаны JSON contracts и Python validators.

**Артефакты.**

- `EVIDENCE_CONTRACT.md`
- `evidence/native-server-14070e6d-mode2-contract-20260916.json`
- `evidence/native-server-14070e6d-mode2-contract-20260916-validator.py`
- `evidence/native-server-14071007-mode2-consumer-contract-20260916.json`
- `evidence/native-server-1407136d-existing-range-contract-20260916.json`

**Воспроизводимость.** Высокая для JSON/hash/assertion checks; это не заменяет независимое повторное дизассемблирование на другом build.

### 3.2 Client drawable dispatch

**Вывод.** `Client.dll` имеет queue/sort/phase pipeline; dispatch основан на masked kind field.

**Доказанные адреса.**

- `0x1202effc` — queue setup, qsort comparator `0x1202bbdc`, phase driver.
- `0x1202bbdc` — comparator dispatch по `(object+0x14) & 0x3e`.
- `0x1202bb88` — kind-4 comparator helper, читает `[object+0x6cc]`.
- `0x1202e148` — phase-7 dispatch over sorted drawable array.
- `0x1202e410` — kind-4 renderer entrypoint.
- `0x1202e1fc` — masked kind `0x20` / `EF_DOOR` renderer path.
- `0x1202c6f0` — low-level renderer called by type-4 path with mode `4`.
- `0x1202f17c`, `0x1202f774`, `0x1202f317` — mask-piece selection/parity paths.
- `0x1202b4b0` — door state bit toggle path.

**Как получено.** Static disassembly, xrefs, string/label correlation and address-window extraction.

**Артефакты.**

- `RESEARCH_BRIEF.md`
- многочисленные `evidence/native-server-*` не относятся к Client render; исходный Client material находится в исходном project scope и `G:\\ws\\zlato2\\.tmp\\Client.full.dis`, который не копировался в prompt/repository целиком.

**Воспроизводимость.** Хорошая для static address claims при совпадении binary build; runtime linkage к concrete scene object пока не доказан.

### 3.3 Client kind identity facts

**Вывод.** Raw kind 4 и kind 8 различны. Static identity data maps raw kind 4 to `EF_MAGIC`; `EF_DOOR` identity is selected by kind `0x20`, not kind 4.

**Доказательства.**

- `0x120c2484` — raw kind → static identity-label data.
- `0x120c1ef8` — type-4 factory allocates `0x6e4` bytes and calls constructor `0x12038470`.
- `0x12038470` — installs vtable `0x12125bc0`.
- `0x12037f8c` — decoded direct writer of object `+0x6cc` at `0x120380d8`.

**Артефакты.** `RESEARCH_BRIEF.md`, related `evidence/` Client findings listed by address in that brief.

**Ограничение.** `object+0x6cc` is proven to be a comparator sort field, but its authored/runtime semantic unit is not proven.

### 3.4 Server mode selector

**Вывод.** `0x140700D9` selects environment/version-related mode using global state and is covered by a validator contract.

**Артефакты.**

- `evidence/native-server-140700d9-selector-20260916.json`
- `evidence/native-server-140700d9-selector-20260916-validator.py`
- `evidence/native-server-140700d9-selector-20260916.txt`
- selector tail artifacts.

**Воспроизводимость.** Validator passes against hashed evidence; exact broader product semantics remain limited to the recorded control flow.

### 3.5 Server mode-2 constructor

**Вывод.** `0x14070E6D` constructs a private 4 MiB arena:

- root allocation size `0x2020` when global `0x1407D128 != -1`;
- static root `0x1407D118` on sentinel path;
- `VirtualAlloc(NULL, 0x400000, MEM_RESERVE=0x2000, PAGE_READWRITE=4)`;
- initial `VirtualAlloc(base, 0x10000, MEM_COMMIT=0x1000, PAGE_READWRITE=4)`;
- one call to `0x14072610` zero-fills 64 KiB;
- descriptor array at root `+0x18`, 1024 records × 8 bytes;
- initial descriptor words: indices `0..15 = 0xFFFFFFF0`, indices `16..0x3ff = 0xFFFFFFFF`; second word `0xF1`;
- metadata loop initializes 16 committed pages, including page metadata at `+0xF8`, next pointer fields and `+0xF4`-related state;
- failure paths release committed/reserved memory and heap root as appropriate.

**Артефакты.**

- `evidence/native-server-14070e6d-mode2-20260916.txt`
- `evidence/native-server-14070e6d-mode2-tail-20260916.txt`
- `evidence/native-server-14072610-mode2-init-helper-20260916.txt`
- `evidence/native-server-14070e6d-mode2-contract-20260916.json`
- `evidence/native-server-14070e6d-mode2-contract-20260916-validator.py`

**Воспроизводимость.** Высокая для direct disassembly and validator. Это static proof, не live allocation trace.

### 3.6 Server mode-2 page trim

**Вывод.** `0x14071007` decommits free pages, не освобождая сразу всю 4 MiB reservation:

- walks descriptor entries backwards from root `+0x2010`;
- selects first-word exactly `0xF0`;
- `VirtualFree(arena_base + page_offset, 0x1000, 0x4000)`;
- on success sets descriptor first word to `0xFFFFFFFF`;
- updates page/root bookkeeping and may move `root+0x0C`;
- only after all 0x400 records become `-1` proceeds toward full root cleanup via `0x14070FB1`.

**Артефакты.**

- `evidence/native-server-14071007-mode2-consumers-20260916.txt`
- `evidence/native-server-14071007-mode2-consumer-contract-20260916.json`
- `evidence/native-server-14071007-mode2-consumer-contract-20260916-validator.py`

### 3.7 Address-to-descriptor mapping

**Вывод.** `0x140710C9` validates pointer range/alignment and maps a valid page address to arena descriptor at root `+0x18` using page index; returns page base through output storage.

**Evidence.** Same consumer disassembly and contract as 3.6.

**Ограничение.** Exact source-level type of output owner/root fields is not reconstructed.

### 3.8 Page-state update and trim threshold

**Вывод.** `0x14071120`:

- maps address to descriptor;
- adds caller byte to descriptor word 0;
- clears caller byte;
- writes descriptor word 1 = `0xF1`;
- when word 0 becomes `0xF0`, increments global `0x14088F34`;
- when counter reaches `0x20`, calls trim `0x14071007` with `0x10` pages.

**Evidence.**

- `evidence/native-server-14071007-mode2-consumers-20260916.txt`
- consumer contract and validator.

**Что не доказано.** Exact semantic unit of byte input and exact allocator meaning of all word-0 values.

### 3.9 Lazy growth

**Вывод.** `0x14071240`/caller region scans at most 16 consecutive `0xFFFFFFFF` descriptors from root `+0x0C`, commits exactly `run * 0x1000`, zero-fills that run, converts records to `0xF0/0xF1`, advances root `+0x0C`, and uses a new root only when current chain cannot satisfy the allocation.

Это не commit remaining 0x400 pages wholesale.

**Evidence.** Consumer disassembly, metadata census, mode-2 contract corrections.

**Артефакты.**

- `evidence/native-server-14071007-mode2-consumers-20260916.txt`
- `evidence/native-server-mode2-metadata-census-20260916.txt`
- `evidence/native-server-14071007-mode2-consumer-contract-20260916.json`
- `evidence/native-server-14070e6d-mode2-contract-20260916.json`

### 3.10 Existing-page block allocator

**Вывод.** `0x1407136D` allocates within already committed page-local range:

- input includes current page base, descriptor-range boundary and requested size byte;
- free-list head is read at page base `+0xF8`;
- current block is used when sufficient;
- otherwise subsequent block markers are scanned, zero-marked ranges are merged, and boundary/size failure returns zero;
- allocation writes a size byte and updates remaining/link fields;
- successful return adjusts by `+8` before final page-relative address arithmetic;
- this helper is separate from lazy recommit path.

**Артефакты.**

- `evidence/native-server-1407136d-existing-range-20260916.txt`
- `evidence/native-server-1407136d-existing-range-contract-20260916.json`
- `evidence/native-server-1407136d-existing-range-contract-20260916-validator.py`

**Воспроизводимость.** Static, hash-checked and validator-backed. Source-level block-unit semantics remain open.

### 3.11 Runtime launch result

**Вывод.** A fresh approved DXWnd launch reached the main menu with visible foreground window. Automated Load activation did not advance to a save or gameplay scene. Therefore no target-scene native trace is claimed.

**Артефакты.**

- `evidence/native-14089048-runtime-process-check-20260916.txt`
- `evidence/native-14089048-runtime-process-check-20260916-repeat.txt`
- `evidence/native-14089048-runtime-watch-blocker-20260916.json`
- project runtime launcher and manifests.

**Воспроизводимость.** Launch itself was observed; target-scene failure is reproducible only as a recorded limitation, not as a complete automation regression test.

---

## 4. Текущие гипотезы

### 4.1 Descriptor word 0 — state/occupancy accumulator

**Гипотеза.**

```text
0xFFFFFFFF = uncommitted descriptor
0xF0       = committed/free page state
other      = residual occupancy or allocation state
```

**Почему появилась.** Constructor initializes these values; growth converts `FFFFFFFF → F0`; trim converts `F0 → FFFFFFFF`; page-state update adds a byte to word 0 and detects `F0`.

**За.** Direct transition evidence is strong.

**Против.** Exact units and intermediate values not traced from a complete allocation/free runtime sequence.

**Проверка.** Capture caller input byte and descriptor word before/after one known allocation and release. Then compare word arithmetic against requested size and block accounting.

**Статус.** Working hypothesis; only endpoint states are proven.

### 4.2 `+0xF8` is page-local free-list head

**Гипотеза.** `page_base+0xF8` stores page-local allocator head/offset.

**За.** `0x1407136D` directly forms `lea 0xf8(page_base)` and treats the pointed state as current free block anchor.

**Против.** No source-level layout or runtime snapshot with symbolic object labels.

**Проверка.** Record page memory around `+0xF0..+0x100` before allocation, after split, after full consumption, and after release.

**Статус.** Strongly supported, not type-proven.

### 4.3 `+8` return adjustment skips allocator metadata

**Гипотеза.** The `+8` adjustment separates block header from consumer payload.

**За.** Every success path advances block pointer by eight before final address transformation.

**Против.** Caller consumer and exact returned address unit are not yet decoded.

**Проверка.** Trace the returned pointer into first consumer write/read; compare it with block header byte and page-local metadata.

**Статус.** INFERRED.

### 4.4 Mode-2 allocator is private engine heap rather than environment vector allocator

**Гипотеза.** The mode-2 arena is an internal private allocator with page descriptors, not the previously suspected environment-pointer vector.

**За.** Reserve/commit lifecycle, descriptor array, trim/recommit, page-local free-list and linked arena roots all form an allocator contract.

**Против.** Exact callers and object types are incomplete.

**Проверка.** Resolve all direct callers of `0x14071165`, trace one allocation request to a known subsystem object.

**Статус.** Strong working model.

### 4.5 Client `kind 0x20` is the concrete door renderer path

**Гипотеза.** `(object+0x14)&0x3e == 0x20` is the runtime door path, while type 4 is `EF_MAGIC`.

**За.** Static label data and dispatch path identify `EF_DOOR` at kind `0x20`.

**Против.** No target-scene runtime descriptor/resource linkage; type-4 path also reaches low-level renderer mode 4 and can be confused with door-related effects.

**Проверка.** Obtain a native scene trace with a known closed door and correlate stable resource id, kind, phase, entrypoint and object memory window.

**Статус.** Static identity PROVEN; concrete runtime linkage OPEN.

### 4.6 Door depth/mask semantics

**Гипотезы.** `object+0x6cc`, mask parity and phase ordering encode door depth/occlusion.

**За.** Comparator reads `+0x6cc`; mask loops and door state bit paths exist.

**Против.** No native target frame and no controlled A/B door-open/closed trace.

**Проверка.** Two native captures with identical scene/camera/actor state and only door state changed; compare registration order, sort key, phase, mask writes and output frame hash.

**Статус.** Not safe to implement from current evidence.

---

## 5. Что именно делалось

### 5.1 Static binary analysis

Основной объём последних срезов — targeted x86 disassembly rather than whole-file prompt loading.

Делалось:

- address-window extraction from native disassembly;
- reading direct control flow and call arguments;
- identifying `VirtualAlloc`, `VirtualFree`, `HeapAlloc`, `HeapFree` argument constants;
- following descriptor roots, page offsets and linked arena roots;
- identifying direct field offsets such as `+0x0C`, `+0x10`, `+0x14`, `+0x18`, `+0xF8`;
- constructing callsite/census artifacts;
- writing JSON contracts with hashes and validators.

Дало: strong local contracts for Server mode 2 and static Client render pipeline.

### 5.2 Strings, imports, exports, section/layout inventory

Использовались PE/readobj/strings/import/exports-style artifacts and address manifests. Это позволило отделить module boundaries, exports and known callback/table regions from guesses.

Дало: address map and candidate dispatch points. Не дало: whole-game semantic inventory by itself.

### 5.3 Runtime launch and UI automation

Использовался authoritative DXWnd launcher. Observed result: visible foreground main menu. Automated Load activation did not reach gameplay/save scene.

Дало: confirmation that a constrained runtime launch works at least to menu; did not produce the target native scene trace.

### 5.4 Native debugger/probes

В предыдущих workstreams использовались Windows x64-hosted probes for 32-bit target process, including:

- process attach and module/address validation;
- EIP sampling;
- software/hardware breakpoint/watchpoint attempts;
- callback and input observation;
- foreground/native capture helpers;
- ctypes-based debugger logic for WOW64 context handling.

These are present in `tools/` and evidence artifacts, but the current handoff does not claim a successful complete door scene trace from them.

### 5.5 Trace/replay infrastructure

`CMakeLists.txt` currently builds only `trace_validate`, `trace_recorder`, and `recorder_smoke`; the in-process Win32/x86 probe is intentionally a separate target. `replay/trace_validate.cpp` checks only that each line contains the schema marker `zlato2re.trace.v1` and explicitly prints that full JSON field validation is delegated to the next recorder milestone. `probe/README.md` explicitly says `TraceRecorder` is not attached to `Client.dll` hooks and no native registration trace is claimed until those callbacks are supplied.

Дало: correct architecture and guardrails; not yet a completed replay model, full JSON validator, attached native probe, or whole-game trace.

### 5.6 Evidence/provenance work

Для каждого meaningful allocator slice создавались:

- targeted disassembly text;
- JSON contract with `PROVEN/INFERRED/OPEN/CONTRADICTED`;
- SHA-256 references to source artifacts;
- assert-based validator script.

Последний verified command:

```text
python evidence/native-server-1407136d-existing-range-contract-20260916-validator.py
python evidence/native-server-14071007-mode2-consumer-contract-20260916-validator.py
python evidence/native-server-14070e6d-mode2-contract-20260916-validator.py
```

All three passed in the last completed allocator slice.

### 5.7 Не выполнялось или не дало доказательного результата

- Не получен полный native target-scene trace for door `(254,110)`.
- Не доказан whole-game state machine.
- Не проведён полноценный network/IPC capture.
- Не проведён differential analysis across multiple official binary builds.
- Не проведён fuzzing.
- Не проведено систематическое восстановление всех PAK variants into clean verified stages.
- Не выполнен полный portable replay renderer based on stable native trace.

---

## 6. Используемые инструменты

| Инструмент | Версия | Назначение | Что получено | Ограничения/проблемы |
|---|---|---|---|---|
| `llvm-objdump` / аналогичный objdump toolchain | версия не зафиксирована в report | targeted x86 disassembly | Server/Client address windows, calls, branches, constants | raw disassembly; function names часто неверны/дефолтны; нужен осторожный boundary analysis |
| Python 3.x | exact version не зафиксирована здесь | validators, address extraction, runtime/probe helpers | reproducible JSON assertions, process/probe automation | scripts часто ABI/Windows-specific; не заменяют trace |
| ctypes/Win32 debugging helpers | Python-based | attach, WOW64 context, breakpoints/watchpoints, EIP sampling | локальные runtime hits in earlier workstreams | x64 host vs x86 target pitfalls; breakpoint no-hit/early-event issues |
| DXWnd | installed external runtime | correct GoldenLand launch and scaling | main menu reached | target Load automation did not reach gameplay; external launcher has file/config constraints |
| `tools/snapshot_runtime.py` | project script | runtime inventory/hash snapshot | inventory workflow | must be run immediately before future native trace |
| `tools/validate_trace.py` | project script | JSONL trace schema validation | structural trace gate | current replay executable is only compile-time smoke marker |
| `tools/pak/extract-pak-tree.mjs` | project script | clean PAK staging | available extraction workflow | legacy mixed extracted tree is not authoritative; variants must stay separate |
| `tools/pak/verify-pak-tree.mjs` | project script | archive/tree verification | clean base integrity is already proven by dedicated evidence; selected-patch verification remains open | must verify one selected patch/overlay separately |
| `probe/trace_recorder.cpp/.hpp` | project source | portable JSONL serialization from x86 probe | real serializer/compile target | not attached to Client.dll hooks yet |
| IDA/Ghidra/Frida | not used as source of claims in this work | — | no evidence credited to them | do not assume tool-generated results exist |
| Network analyzers/fuzzers | not used | — | no network result | network/IPC remains unassessed |
| Full-game automated Load flow | attempted | reach target scene | negative result: main menu only | this is a blocker/limitation, not proof that game state is absent |

Отдельно: не следует передавать следующему специалисту утверждение, что IDA, Ghidra или Frida уже дали результаты. Они не являются источником приведённых доказательств.

---

## 7. Карта важных артефактов

### Проектные правила и scope

`FULL_GAME_SCOPE.md`  
Что это: full-game scope, runtime copies, launcher/resource rules.  
Важность: критическая.  
Искать: запрет изменения external projects, PAK variant policy, whole-game workstreams.

`START_FULL_GAME.md`  
Что это: startup order and native/resource verification procedure.  
Важность: критическая.  
Искать: runtime inventory, DXWnd launch, clean PAK staging, evidence-first order.

`RESEARCH_BRIEF.md`  
Что это: original Client drawable/door research brief and claim matrix.  
Важность: высокая.  
Искать: Client addresses, proven/open door claims.

`EVIDENCE_CONTRACT.md`  
Что это: status vocabulary, stable identity, required frame variables and evidence layout.  
Важность: критическая.  
Искать: `PROVEN` is direct disassembly or reproducible trace; never upgrade by plausible screenshot.

`runtime/manifest.json`  
Что это: authoritative paths and launcher policy.  
Искать: `E:\\Games\\zlato2`, `E:\\Games\\zlato22`, DXWnd shortcut, `GoldenLand.exe`, `Client.dll`, `Server.dll`.

`resources/manifest.json`  
Что это: archive/resource provenance rules.  
Искать: legacy mixed tree warning and separate patch variants.

### Server mode-2 evidence

`evidence/native-server-14070e6d-mode2-20260916.txt`  
Что это: constructor disassembly window.  
Важность: critical.  
Искать: reserve/commit constants, root and descriptor initialization.

`evidence/native-server-14070e6d-mode2-tail-20260916.txt`  
Что это: constructor tail/failure paths.  
Искать: cleanup and linked/root initialization continuation.

`evidence/native-server-14072610-mode2-init-helper-20260916.txt`  
Что это: zero-fill helper evidence.  
Искать: destination, byte value, length.

`evidence/native-server-14070e6d-mode2-contract-20260916.json`  
Что это: corrected constructor contract with statuses.  
Искать: 4 MiB reservation, 64 KiB initial commit, 1024 descriptors, 16 initial pages.

`evidence/native-server-14070e6d-mode2-contract-20260916-validator.py`  
Что это: assert-based provenance/contract validator.  
Запуск: `python evidence/native-server-14070e6d-mode2-contract-20260916-validator.py`.

`evidence/native-server-14071007-mode2-consumers-20260916.txt`  
Что это: consumer cluster around trim, mapping, update and allocator/growth.  
Важность: critical.  
Искать: `0x14071007`, `0x140710C9`, `0x14071120`, `0x14071165`, `0x14071240`, `0x1407136D`.

`evidence/native-server-mode2-metadata-census-20260916.txt`  
Что это: full-disassembly census of relevant metadata/root offsets.  
Искать: cross-function occurrences and distinction from unrelated `+0xF8` hits.

`evidence/native-server-14071007-mode2-consumer-contract-20260916.json`  
Что это: trim/mapping/growth contract.  
Искать: decommit `F0 → FFFFFFFF`, growth `FFFFFFFF → F0/F1`, 16-page batches.

`evidence/native-server-14071007-mode2-consumer-contract-20260916-validator.py`  
Что это: validator for the consumer contract.

`evidence/native-server-1407136d-existing-range-20260916.txt`  
Что это: targeted disassembly for existing-page block allocator.

`evidence/native-server-1407136d-existing-range-contract-20260916.json`  
Что это: current `0x1407136D` contract and source hashes.  
Искать: page `+0xF8`, zero marker scan, split/tail paths, zero failure.

`evidence/native-server-1407136d-existing-range-contract-20260916-validator.py`  
Что это: provenance validator for the latest completed slice.

### Native callback/Client artifacts

`evidence/native-server-1406c0d0-contract-20260916.json` and corresponding validator/callsite files  
Что это: Server helper contract/callsite census from earlier static slice.

`evidence/native-server-1408a244-writer-20260916.json` and validator/reference census  
Что это: writer/reference contract from earlier Server analysis.

`evidence/native-46d8-*`, `native-454a*`, `native-4813c8-*`  
Что это: callback/vtable/timer/context contracts from earlier native ABI workstreams.  
Осторожно: эти artifacts need independent review before treating them as full runtime behavior; validators prove artifact consistency, not whole-game semantics.

`tools/_native_*.py`  
Что это: process probes, EIP sampling, DXWnd attach/click/frame helpers and native observation scripts.  
Искать: command-line assumptions, target process selection, output paths and cleanup behavior.

`probe/trace_recorder.cpp`, `probe/trace_recorder.hpp`  
Что это: portable JSONL recorder target.  
Искать: stable ordinals/ids rather than raw pointer identity.

---

## 8. Самые важные технические находки

### 8.1 Mode-2 arena is a real lazy page allocator

Это важнее всего из последних срезов. Было исправлено первоначальное слишком узкое чтение initial 16 pages: arena reserves 4 MiB, commits only needed pages, later recommits runs of at most 16 pages, and trims pages back to reservation. Это даёт реальный lifecycle, а не просто constructor snapshot.

Уверенность: высокая для transitions, средняя для source-level semantics.

Evidence: constructor, consumer cluster, metadata census and validators.

### 8.2 `F0` and `FFFFFFFF` are active transition states

Values are not merely static bootstrap labels. Proven transitions:

```text
FFFFFFFF --growth/commit--> F0 (with word1 F1)
F0       --trim/decommit--> FFFFFFFF
```

Это устранило важное противоречие в предыдущем contract.

### 8.3 Trim preserves reservation

`VirtualFree(..., 0x1000, 0x4000)` decommits page only. Full root release is a separate path (`0x14070FB1`) after all records are free. Это важно для faithful port: нельзя моделировать trim как уничтожение allocator root.

### 8.4 Existing-page allocation and growth are separate paths

`0x1407136D` works inside committed pages; `0x14071240` recommits free descriptors; `0x14070E6D` constructs a new arena root only when needed. This is a useful decomposition for later emulator/model.

### 8.5 Descriptor mapping has explicit range/alignment checks

`0x140710C9` rejects out-of-range/non-page-aligned/too-early addresses. Future port must not use unchecked pointer arithmetic as a substitute.

### 8.6 Client render dispatch is kind/phase driven

Sorting and phase dispatch are real native infrastructure, not an incidental TypeScript ordering. Door behavior must be reconstructed through kind/phase/resource evidence, not from current port layer order.

### 8.7 Kind 4 is not the door identity

Static label evidence maps kind 4 to `EF_MAGIC`; `EF_DOOR` is selected by masked kind `0x20`. This prevents a major category error in future scene trace analysis.

### 8.8 Runtime reaches menu but not target scene

This is a meaningful negative result. It blocks claims about target scene runtime linkage and means static Client findings cannot yet be upgraded with live object/resource correlation.

### 8.9 Evidence validators catch stale interpretations

The JSON+hash+assertion pattern already caught/forced correction of claims around initial descriptors and later growth. Keep this pattern; it is more reliable than prose notes alone.

### 8.10 Scope risk: local low-level progress is ahead of whole-game coverage

Allocator and callback contracts are technically detailed, but dialogue/combat/travel/audio/UI/resource/save coverage remains uneven. A specialist should not interpret artifact count as subsystem coverage.

---

## 9. Тупики и неудачные направления

### 9.1 Automated Load activation did not reach gameplay

**Что делалось.** DXWnd launch followed project policy; UI automation attempted Load/save progression.

**Зачем.** Needed target scene for native door and whole-game runtime traces.

**Результат.** Main menu visible, Load did not advance to save/gameplay. No scene trace was claimed.

**Потрачено.** Several runtime/probe attempts across the recent workstream; exact wall-clock hours not recorded.

**Почему тупик.** Without a confirmed save/scene transition, breakpoint hits cannot be confidently attributed to target gameplay objects.

**Возвращаться?** Да, but only with a bounded fixture and verified save-copy/hash. Do not repeatedly click Load with the same unverified state; first determine whether automation focus, save path, DXWnd copy, or fixture selection is wrong.

### 9.2 Repeated breakpoint/watchpoint no-hit risks

**Что делалось.** x64 Python attached to 32-bit process; tested hardware/software breakpoint and WOW64 context handling.

**Зачем.** Catch runtime callbacks and rendering field accesses.

**Результат.** Some native hits were obtained in earlier workstreams (input poller, callbacks, render-related functions), but not a complete target-scene door contract.

**Почему рискованно.** WOW64 exception address decoding, early debug events, thread selection and wrapper DLLs can cause silent no-hit or misinterpreted hit.

**Возвращаться?** Only with validated absolute addresses, one-shot probes, early-event handling and explicit cleanup. Do not infer “not executed” from a no-hit alone.

### 9.3 Treating legacy unpacked resources as authoritative

**Что делалось.** Existing `resources/unpacked/` tree was available for asset exploration.

**Результат.** Project docs explicitly mark it as legacy mixed tree; base verification fails because it contains generated/revision-specific files and mismatches.

**Почему тупик.** Any parser/render conclusion from that tree can mix base and patch revisions.

**Возвращаться?** Only after clean staging with base or exactly one selected patch using `tools/pak/`. Do not repair the mixed tree in place.

### 9.4 Over-reading allocator constants as semantic labels

**Что делалось.** Initial constructor values `0xFFFFFFF0`, `0xFFFFFFFF`, `0xF0`, `0xF1` were first interpreted too narrowly as bootstrap/ordinary descriptors.

**Результат.** Consumer analysis contradicted that model and showed live transitions.

**Почему тупик.** Constructor-only analysis cannot assign runtime semantics to state words.

**Возвращаться?** Only through transition evidence. The corrected model is now recorded; do not reopen the discarded bootstrap-only explanation without new data.

### 9.5 Confusing unrelated `+0xF8` occurrences

**Что делалось.** Broad searches for `+0xF8` found many vtable/object hits.

**Результат.** Only the contiguous `0x14071007`–`0x1407136D` cluster belongs to mode-2 allocator metadata.

**Почему тупик.** Offset reuse across unrelated structures creates false joins.

**Возвращаться?** No, unless a direct caller/target connects the occurrence to arena root. Use metadata census and function-cluster evidence instead of raw offset search.

### 9.6 Spending too much effort on low-level Server allocator before game fixtures

**Что делалось.** Multiple bounded slices reconstructed allocator constructors, selectors, consumers and block allocation.

**Результат.** Good local contracts, but little direct progress toward playable scene parity.

**Почему это problematic.** The allocator may be infrastructure rather than the next bottleneck for dialogue/combat/render implementation.

**Возвращаться?** Finish only if a concrete caller needs it. Otherwise freeze the current contract and prioritize scene/save/dialogue/combat fixtures.

### 9.7 Assuming tools imply evidence

**Что делалось.** Project contains probe, replay and many helper scripts.

**Результат.** Recorder is real but not attached to Client hooks; replay executable is only a compile-time smoke marker; not every script has yielded a native contract.

**Почему тупик.** Artifact presence can be mistaken for validated behavior.

**Возвращаться?** Review each script through its output artifact and validator. Never claim an attached hook or native trace unless a trace file exists and has provenance.

### 9.8 Unused approaches

Не было доказательного применения:

- Frida instrumentation;
- Ghidra/IDA-generated semantic decompilation claims;
- network traffic capture;
- fuzzing;
- cross-version binary diff;
- full game replay renderer;
- automated whole-game regression suite.

Эти направления не следует описывать как partially completed findings.

---

## 10. Что остаётся неизвестным

1. **Мы не знаем точную block-unit модель `0x1407136D`.** Это мешает реализовать allocator-compatible page model. Узнать: trace requested size, block byte, returned address и first consumer read/write для одной allocation.

2. **Мы не знаем точное значение fields `page+0xF8` и `page+0xFC`.** Это мешает назвать структуру page metadata. Узнать: before/after memory snapshots на current page при allocation, split, full consume, release.

3. **Мы не знаем caller-side size normalization в `0x14071165`.** Это мешает связать user/object request с allocator byte. Узнать: разобрать all callsites of `0x14071165` и trace one known object allocation.

4. **Мы не знаем exact descriptor word values during ordinary allocation/free.** Это мешает завершить state machine. Узнать: instrument descriptor page and correlate transitions with `0x14071120` input byte.

5. **Мы не знаем concrete runtime resource linkage for `EF_DOOR`.** Это мешает доказать, что static kind `0x20` path is the target scene door instance. Узнать: reach controlled scene/save and capture stable resource id + object snapshot.

6. **Мы не знаем native ordering between door leaf, persons, masks and scenery.** Это мешает faithful closed-door occlusion. Узнать: two controlled native frames with same camera/actors and only door state changed.

7. **Мы не знаем, где exactly door dithering occurs.** Это мешает выбрать correct port layer. Узнать: trace phase-7 calls and mask writes; compare output with instrumentation around `0x1202e1fc`, `0x1202c6f0`, `0x1202f17c`, `0x1202f774`.

8. **Мы не знаем why Load automation stops at menu.** Это мешает all target-scene runtime work. Узнать: refresh runtime inventory, copy/hash a known save, launch through exact DXWnd copy, record UI focus/window/process paths, and inspect save selection path without altering external files.

9. **Мы не знаем complete resource overlay for the selected game revision.** Это мешает asset-level claims. Узнать: clean-stage base and one selected patch, verify against manifests, record source hashes.

10. **Мы не знаем full native module/build identity.** Это мешает external reproducibility of addresses. Узнать: run `tools/snapshot_runtime.py`, record PE hashes, section map and module versions immediately before any new trace.

11. **Мы не знаем whole-game state machine.** Это мешает claiming game completion. Узнать: create fixture matrix for menu, save/load, dialogue, combat, trade, travel, audio, UI and rendering; for each fixture require input/output trace and status.

12. **Мы не знаем whether networking/IPC participates in any relevant flow.** Это мешает completeness of system architecture. Узнать: inventory imports/process handles/configuration and perform passive local observation before assuming pure local behavior.

13. **Мы не знаем which existing callback/vtable contracts are runtime-confirmed versus static-only.** Это мешает assigning confidence globally. Узнать: audit each `evidence/*.json` status and require a corresponding raw trace for any claim labeled runtime.

14. **Мы не знаем current zlato2 implementation parity for all native findings.** Это мешает mapping reverse-engineering to development progress. Узнать: produce a contract-to-code matrix: native claim, port symbol, fixture, status, mismatch.

---

## Recommended handoff sequence

Не начинать с нового широкого reverse pass. Следующему специалисту лучше:

1. Freeze current Server allocator evidence; do not reopen closed constructor/growth/trim claims without new transition data.
2. Refresh runtime inventory and verify binary hashes.
3. Fix one reproducible save/scene fixture through DXWnd, or record a concrete blocker.
4. Capture one native registration → sort → phase-7 trace for a known scene, preferably not necessarily the door first.
5. Attach stable IDs and object snapshots; keep raw pointers diagnostic only.
6. Build the first portable replay report from that trace.
7. Only then return to door depth/mask semantics or implement the corresponding zlato2 behavior.
8. Maintain the `PROVEN/INFERRED/OPEN/CONTRADICTED` contract and validator pattern.

No user action is required to understand this report. If runtime tracing is resumed, the exact prerequisite is: provide or identify a copied, hash-recorded save that the DXWnd runtime can load to a known scene; otherwise the next specialist should treat target-scene runtime as blocked and work on static/resource inventory instead.

---

## 11. Текущий blocker

**Основной blocker:** нет воспроизводимого target-scene runtime fixture — запущенного через контролируемый DXWnd-профиль `GoldenLand.exe` с подтверждённым PID, известным save/scene и всеми autosave/config/log/trace outputs внутри `G:\ws\zlato2re`. Поэтому native target-scene trace и end-to-end проверку `Client.dll`/gameplay сейчас заявлять нельзя.

### Почему это блокирует дальнейшую работу

Без известной сцены и стабильного состояния нельзя надёжно:

- сопоставить static `Client.dll` entrypoint с конкретным door/person/resource object;
- записать stable registration ordinal, resource id, kind, comparator key и phase-7 entrypoint;
- отличить реальный gameplay callback от startup/menu/background activity;
- сравнить open/closed door при одинаковых camera, actor, animation и frame условиях;
- проверить, что найденные `Server.dll` allocator transitions обслуживают нужную игровую подсистему;
- валидировать native-to-`zlato2` parity на реальном пользовательском flow.

Есть дополнительное ограничение безопасности/provenance: текущий launcher указывает на внешние пути `E:\Games\dxwnd\...` и `E:\Games\zlato22`. По правилам `zlato2re` внешний runtime read-only, а его autosaves, configs, caches и logs нельзя разрешать без контроля. Поэтому сам факт наличия launcher не означает, что его можно безопасно запустить для нового evidence capture.

### Какие попытки предпринимались

1. Выполнен запуск через предусмотренный DXWnd path. Окно игры достигло main menu.
2. Выполнялась автоматизация Load/save progression для перехода в gameplay.
3. Использовались runtime/process-check artifacts и повторная проверка процесса.
4. В отдельных native workstreams применялись x64-hosted probes для 32-bit процесса: attach, EIP sampling, breakpoint/watchpoint и callback observation.
5. Параллельно выполнен static analysis `Client.dll` dispatch и `Server.dll` allocator, чтобы не приписывать runtime semantics неподтверждённым наблюдениям.

### Почему попытки не решили blocker

- Load activation не перевёл процесс из main menu в подтверждённую save/gameplay scene.
- Текущие process/probe результаты не содержат полного stable target-scene trace; они не доказывают, что нужный door path реально исполнялся.
- WOW64/x86 probes чувствительны к PID/module validation, early debug events, exception-address decoding, thread selection и wrapper DLL; no-hit нельзя трактовать как доказанное отсутствие вызова.
- Launcher и runtime copy находятся вне writable boundary проекта; без перенаправления/изоляции внешних writes новый запуск может нарушить provenance и правила проекта.
- `probe/README.md` прямо фиксирует, что `TraceRecorder` пока не подключён к `Client.dll` hooks; наличие recorder source не является native trace.

### Точное условие разблокировки

Нужно получить один из вариантов:

1. контролируемый DXWnd launch, у которого подтверждены PID, module hashes и runtime copy, а autosave/config/log/trace outputs направлены в `G:\ws\zlato2re`; или
2. уже запущенный пользователем `GoldenLand.exe` с подтверждённым PID и разрешением на read-only attach, при этом все создаваемые probe outputs сохраняются только в `G:\ws\zlato2re`.

После этого нужен конкретный copied и hash-recorded save, который открывается в известной scene. Если такой save/runtime control недоступен, следующий специалист должен зафиксировать runtime как блокированный и продолжить только static/resource inventory, не выдавая inferred Client contracts за runtime evidence.

---

## 12. Что планировалось делать дальше

Этот раздел фиксирует план, существовавший **до** запроса на handoff-отчёт. Он не переписан задним числом под структуру отчёта.

### 12.1 Разобрать caller-side size normalization в `0x14071165`

**Цель:** установить, как входной размер запроса преобразуется перед передачей в `0x1407136D`, и определить, является ли size byte уже нормализованной allocator unit или результатом округления.

Планировалось:

- разобрать полный control flow `0x14071165`;
- найти все direct callsites allocator dispatcher;
- сопоставить его аргументы с `0x1407136D`;
- проверить branches existing-page allocation против fallback `0x14071240`;
- не менять реализацию игры до получения этого контракта.

### 12.2 Связать requested size с page-local block layout

**Цель:** разрешить оставшееся противоречие между byte-sized block markers, `page+0xF8`, смещением `+8` и финальной `16x` address arithmetic.

Планировалось:

- восстановить значения `page+0xF8`/соседних полей до и после allocation;
- отдельно разобрать current-block, split-block и tail-consume paths;
- определить, какие bytes являются header, link или остатком free range;
- найти первый consumer возвращённого pointer;
- оставить unit semantics `OPEN`, если static evidence не даст однозначного ответа.

### 12.3 Условный последующий эксперимент: один полный allocation/free transition

Это не был ближайший объявленный slice; это следующий условный шаг после caller-side анализа и только если static evidence оставит state semantics неразрешённой.

**Цель:** проверить static allocator model на реальном переходе descriptor/page state и не повышать `INFERRED` claims до `PROVEN` только по дизассемблированию.

Планировалось бы:

- выбрать один уже committed page range;
- записать descriptor word, page metadata и block state до операции;
- зафиксировать allocation;
- зафиксировать release/free path через `0x14071120`;
- сравнить state transitions с `F0`, `F1`, `FFFFFFFF` и threshold trim logic;
- обновить JSON contract только при наличии reproducible evidence.

### 12.4 Условный более общий roadmap: вернуться к runtime fixture blocker

Это не непосредственный план до handoff, а следующий приоритет после завершения доступного allocator slice и только при разблокированном runtime.

**Цель:** получить native registration → sort → phase-7 trace для известной сцены, а не продолжать бесконечно углублять allocator без связи с gameplay.

Планировалось бы только после выполнения условий безопасности и provenance:

- refresh `runtime/inventory.json`;
- подтвердить module hashes и PID;
- использовать copied/hash-recorded save;
- направить autosave/config/log/trace outputs в `G:\ws\zlato2re`;
- получить stable scene/resource/object identifiers;
- отдельно проверить door path и open/closed comparison.

Если runtime fixture снова не открывается, планом было бы зафиксировать отрицательный результат и переключиться на static/resource inventory, а не повторять одинаковые Load automation attempts.

### 12.5 Условный последующий этап: портирование в `zlato2`/`zlato2re`

Это общий roadmap, а не ближайший заявленный эксперимент до handoff.

**Цель:** не начинать port implementation до завершения native contract и replay evidence.

Планировалось бы:

- сначала записать portable trace/model;
- затем сопоставить native contract с существующим кодом `zlato2`;
- реализовывать только подтверждённые transitions;
- проверять implementation на том же fixture;
- не выдавать allocator reverse engineering за готовую игровую механику.

---

## 13. Какие следующие эксперименты были бы наиболее информативными

Ниже не результаты выполненных экспериментов, а приоритизированные предложения для следующего специалиста. Приоритет отдан проверкам, которые могут быстро опровергнуть текущую модель.

### 13.1 Caller-side size normalization

**Вопрос:** передаёт ли `0x14071165` в `0x1407136D` уже нормализованный size byte, и как он связан с исходным размером allocation request?

**Эксперимент:** статически разобрать все callsites `0x14071165`; для каждого восстановить argument order, arithmetic/rounding перед dispatcher call и branch между existing-page allocation и `0x14071240`. Сопоставить полученные значения с входом `[EBP+0x10]` в `0x1407136D`.

**Если результат A:** size предварительно округляется/масштабируется в caller. Тогда финальная `16x` arithmetic и block-unit semantics нельзя интерпретировать как прямой byte count; гипотеза о raw requested bytes отвергается.

**Если результат B:** size передаётся без изменения. Тогда size byte в `0x1407136D` — сильный кандидат на прямую allocator unit, и следующий анализ нужно сосредоточить на block headers/link fields.

**Стоимость:** низкая–средняя.

**Ожидаемая ценность:** максимальная для ближайшего открытого вопроса; закрывает границу между dispatcher и page-local allocator без runtime launch.

### 13.2 Static block-layout differential analysis

**Вопрос:** какие именно поля изменяются в current-block, split-block и tail-consume paths `0x1407136D`?

**Эксперимент:** построить таблицу register/memory effects по трём success branches и failure branch; отдельно выписать записи в `(%ecx)`, `4(%ecx)`, byte at block start, page `+0xF8` и соседние offsets. Не назначать полям имена до согласования всех branches.

**Если результат A:** все success paths сохраняют один и тот же invariant для head/remainder/link. Тогда можно формализовать page-local allocator state machine статически.

**Если результат B:** branches используют несовместимые layouts. Тогда `+0xF8` нельзя считать единым free-list head без дополнительного discriminator; текущая гипотеза должна быть понижена до `OPEN`.

**Стоимость:** низкая.

**Ожидаемая ценность:** быстро проверяет, не смешаны ли в одном helper несколько block formats.

### 13.3 One controlled allocation transition

**Вопрос:** совпадает ли реальный descriptor/page transition с моделью `FFFFFFFF → F0/F1` и release path через `0x14071120`?

**Эксперимент:** только после безопасного runtime setup: запустить контролируемый DXWnd runtime либо attach к уже запущенному процессу, подтвердить PID/module hashes, направить outputs в `G:\\ws\\zlato2re`, выбрать copied/hash-recorded save, снять page/descriptor snapshot до allocation, после allocation и после release.

**Если результат A:** observed fields и transitions совпадают со static model. Тогда endpoint states можно повысить до runtime-supported, но exact block semantics всё ещё проверять отдельно.

**Если результат B:** эксперимент невалиден, если нет подтверждённого PID, target scene или контролируемого runtime output. В таком случае он говорит только `fixture blocked` и ничего не доказывает о вызове allocator, границах функции или корректности static interpretation. Только при валидном fixture и несовпадении descriptor/page transitions можно подозревать неверного caller или static contract.

**Стоимость:** высокая и сейчас заблокирована отсутствием controlled target-scene/runtime fixture.

**Ожидаемая ценность:** максимальная для проверки реальности allocator model; одновременно может быстро опровергнуть неправильную привязку `0x1407136D` к нужной подсистеме.

### 13.4 Native scene reachability smoke experiment

**Вопрос:** можно ли воспроизводимо пройти из main menu в известную save/gameplay scene без uncontrolled external writes?

**Эксперимент:** refresh `runtime/inventory.json`; проверить save hashes; использовать только copied save; проверить window/PID/module paths; запускать через DXWnd только если autosave/config/log/trace outputs контролируемы и находятся в `G:\\ws\\zlato2re`; записать результат как success или blocker, не интерпретируя menu-only запуск как gameplay.

**Если результат A:** scene reached with known state. Следующий native experiment — registration/sort/phase-7 trace.

**Если результат B:** menu-only, отсутствие PID/scene или неизолируемые external writes означают только `fixture blocked`/недоступность эксперимента. Это не доказывает, что native scene path или door/allocator функция не исполняется. Переключение на static/resource inventory информативнее повторных UI clicks.

**Стоимость:** средняя–высокая.

**Ожидаемая ценность:** разблокирует или окончательно отсекает весь класс runtime scene hypotheses.

### 13.5 Client door-path falsification

**Вопрос:** исполняется ли static `kind 0x20 → 0x1202E1FC` для конкретной двери, а не только существует как общий handler?

**Эксперимент:** на известной сцене получить два trace/frame capture при одинаковых camera, actors, animation и frame conditions, изменяя только door state. Записать stable resource id, registration ordinal, `(object+0x14)&0x3e`, comparator key, phase and entrypoint.

**Если результат A1:** target object стабильно входит в `0x1202E1FC`, а stable resource id, kind и entrypoint совпадают с door fixture. Это подтверждает runtime linkage handler-а с конкретной дверью, даже если door-state change не меняет sort/order/mask/output в данном trace.
**Если результат A2:** дополнительно меняются door-relevant fields, order, mask writes или output frame при контролируемом изменении state. Это подтверждает не только linkage, но и конкретную state/render semantics.
**Если результат B:** при валидной scene/PID trace target object стабильно не входит в `0x1202E1FC`, либо kind/entrypoint differ. Тогда static `EF_DOOR` interpretation не является runtime path для этого fixture. Если scene/PID/trace невалидны, результат классифицируется только как `fixture blocked`, без вывода об отсутствии вызова.

**Стоимость:** высокая; зависит от 13.4.

**Ожидаемая ценность:** быстро опровергает главный риск renderer workstream — подмену concrete door behavior общим static label/handler.

### 13.6 Clean PAK variant falsification

**Вопрос:** можно ли подтвердить provenance selected patch/overlay и объяснить 16 manifest-only entries, не смешивая его с legacy mixed tree?

**Эксперимент:** не создавать base stage заново: clean base extraction уже зафиксирована `evidence/native-asset-family-inventory.json` и `evidence/native-full-pak-integrity.json` (`33646` workspace files, `0` SHA-256 mismatches, `16` manifest-only entries). Вместо этого stage-ить ровно один selected patch через `tools/pak/extract-pak-tree.mjs`, проверить его через `tools/pak/verify-pak-tree.mjs`, сравнить overlay entry hashes и отдельно классифицировать все 16 manifest-only paths.

**Если результат A:** selected overlay verifies and the 16 manifest-only entries have an explicit classification. Resource IDs/records from that exact base+patch variant can enter provenance chain.

**Если результат B:** selected patch verification fails, overlay differs unexpectedly, or manifest-only paths remain unexplained. Patch-dependent resource claims remain non-authoritative; base provenance stays valid but patch claims must be discarded or re-staged.

**Стоимость:** средняя.

**Ожидаемая ценность:** быстро removes a major source of false renderer/resource conclusions without requiring live native execution.

### 13.7 Returned-pointer consumer check

**Вопрос:** действительно ли `+8` пропускает block header, а финальная `16x` arithmetic переводит внутренний block pointer в payload address?

**Эксперимент:** статически проследить все callers `0x1407136D` и первый dereference/write/read каждого успешного returned pointer. Сопоставить address с block-start byte, page base, `page+0xF8` и соседними metadata fields.

**Если результат A:** первый consumer использует returned address как payload после header, а block-start byte остаётся metadata. Гипотеза `+8 = header skip` получает сильную поддержку; unit arithmetic всё ещё нужно подтвердить.

**Если результат B:** returned address читается как metadata, link, другой unit representation или consumer не находится. Гипотеза о header skip понижается; внешнее представление address остаётся `OPEN`.

**Стоимость:** низкая.

**Ожидаемая ценность:** быстро проверяет отдельный открытый вопрос без runtime fixture и без новых внешних writes.

---

## 14. Самокритика текущего подхода

### Анализ слишком низкого уровня начат слишком рано

Да. В текущем темпе allocator analysis опередил whole-game inventory и runtime fixture setup. `Server.dll` mode-2 constructor/trim/growth analysis дал реальные контракты, но сам по себе не приближает к полному игровому flow, пока не доказано, какой gameplay subsystem его вызывает.

Правильный вывод не «allocator был бесполезен», а «его marginal value сейчас снизилась». Под freeze следует понимать запрет на расширение общего allocator/callback census. Разрешены ровно два дешёвых static checks: (1) один объединённый pass по caller-side normalization `0x14071165` + block-layout branches `0x1407136D`; (2) один pass по first consumer returned pointer и `+8`/`16x` arithmetic. После этих двух pass allocator workstream нужно остановить до появления caller/runtime evidence.

### Был ли более простой способ

Да. Для главного практического вопроса — как игра регистрирует и рисует конкретную дверь — быстрее было бы:

1. сначала получить hash-recorded save в известной сцене;
2. стабильно пройти menu → scene;
3. подключить узкий callback/registration trace;
4. только затем углубляться в вызываемые allocator helpers.

Для allocator block-unit вопроса текущий targeted static slice остаётся самым дешёвым способом; запуск игры для него пока не нужен.

### Повторялись ли исследования

Частично да:

- повторялись menu/Load automation attempts без устранения fixture/save-path причины;
- широкие searches по offsets вроде `+0xF8` давали unrelated hits и некоторое время создавали шум;
- несколько native probe approaches проверяли no-hit-sensitive paths, хотя отсутствие validated target scene ограничивало их ценность.

После появления metadata census и contiguous consumer cluster повторять raw `+0xF8` searches не следует.

### Собираются ли данные, которые почти не используются

Да:

- многочисленные static callback/vtable/guard/census artifacts пока не связаны с concrete scene fixture;
- allocator contracts подробно описывают fields, но не привязаны к known gameplay object;
- process-check/runtime artifacts подтверждают launch/menu, но не дают target-scene behavior;
- legacy unpacked resource tree может быть полезен для навигации, но не для authoritative resource claims.

Эти данные не нужно удалять: они сохраняют provenance и могут стать полезными после появления caller/fixture. Но их нельзя считать progress toward full-game implementation.

### Какую автоматизацию стоило сделать раньше

Раньше стоило сделать единую fixture-gate automation:

```text
refresh inventory
→ verify module hashes
→ copy/hash save
→ launch/check PID and module paths
→ assert controlled output directories
→ report menu/scene reachability
→ only then arm native probe
```

Также раньше нужен был contract-to-code/inventory matrix с колонками:

```text
subsystem → evidence → runtime fixture → replay support → zlato2 implementation → status
```

Это сразу показало бы, что количество evidence JSON не равно покрытию игры.

### Можно ли было заменить static analysis dynamic analysis или наоборот

- `Server.dll` allocator branches лучше разбирать static: constants, branch boundaries и `VirtualAlloc/VirtualFree` arguments видны напрямую, а runtime setup дорог и сейчас заблокирован.
- Concrete Client door linkage, object identity, phase order и resource association лучше проверять dynamic: static labels не доказывают, что нужный scene object входит в handler.
- Runtime no-hit нельзя использовать вместо static proof: без validated PID/scene это только invalid experiment.
- Static analysis не может заменить controlled open/closed scene A/B capture для dither/occlusion semantics.

Смешение этих ролей было одной из причин, почему низкоуровневые Server contracts стали детальнее, чем scene-level evidence.

### Достаточно ли воспроизводимы эксперименты

Неравномерно:

- static disassembly contracts — относительно воспроизводимы: source hashes, targeted ranges и Python validators;
- PAK base provenance — уже воспроизводимо закрыта: clean extraction содержит 33646 файлов, все 33646 manifest-counterpart paths совпали, SHA-256 mismatches = 0;
- PAK selected-patch/overlay provenance — пока недостаточно воспроизводима: остаются отдельная patch verification и классификация 16 manifest-only entries;
- runtime launch — частично воспроизводим: menu reached, но scene transition не зафиксирован;
- native Client trace — недостаточно воспроизводим: `TraceRecorder` не подключён к Client.dll hooks;
- replay — недостаточно завершён: `trace_validate` проверяет schema marker, а full JSON field validation делегирована следующему milestone.

### Отделены ли наблюдения от интерпретаций

В последних allocator contracts — наблюдения и интерпретации в основном разделены по смыслу, но терминология не полностью соответствует каноническому `EVIDENCE_CONTRACT.md`: там используется статус `REJECTED`, а в новых allocator JSON используется `CONTRADICTED`. Это contract drift и дефект воспроизводимости, который нужно устранить единым словарём, не скрывая его фразой «JSON разделяет статусы». Ранее некоторые constructor-only interpretations были слишком уверенными; consumer analysis их исправил, в частности модель «только initial 16 pages» была опровергнута.

Однако разделение не полностью систематизировано для всех старых Client/callback artifacts. Следующему специалисту нужно провести status audit всех `evidence/*.json`.

### Ключевая гипотеза, которая не была нормально проверена

Главная не проверенная гипотеза — что static `kind 0x20 → 0x1202E1FC` действительно является concrete runtime path для нужной закрытой двери в сцене `(254,110)`, и что door-state change реализуется в ожидаемом renderer/mask path.

Вторая — что `0x1407136D` block byte и `+8` return adjustment соответствуют предполагаемому payload/header model. Обе требуют caller/consumer или runtime evidence, а не дополнительных общих offset searches.

### Наименее полезная часть уже сделанной работы

Наименее полезной относительно конечной цели была продолжительная детализация низкоуровневых `Server.dll` allocator/callback census paths до установления их gameplay caller. Она дала качественную статическую документацию, но не обеспечила:

- target-scene reachability;
- native Client registration trace;
- portable replay;
- доказанную `zlato2` implementation parity.

Второе по полезности направление — повторные UI/Load attempts без controlled save/output fixture. Их отрицательный результат важен как blocker, но повторять тот же эксперимент без изменения условий не имеет ценности.

---

## 15. Что стоит проверить независимому специалисту

Второе мнение особенно полезно в следующих местах. Это не список утверждений, а список точек, где независимая проверка может изменить направление работы.

### 15.1 Границы и роль mode-2 allocator

Проверить, действительно ли функции `0x14070E6D`, `0x14071007`, `0x140710C9`, `0x14071120`, `0x14071165` и `0x1407136D` образуют один allocator subsystem, а не несколько совпавших по offsets/metadata paths.

Особенно проверить:

- root chain и descriptor array layout;
- `root+0x0C`, `root+0x10`, `root+0x14`, `root+0x18`;
- distinction между page trim и full-node release;
- связь `0x14071120` с реальным free/release caller.

### 15.2 Интерпретация descriptor values

Нужно независимо подтвердить или опровергнуть рабочую модель:

```text
0xFFFFFFFF → uncommitted
0xF0       → committed/free
word1=0xF1 → active page metadata state
```

Static transitions доказаны, но source-level meaning intermediate word-0 values не доказан. Специалист должен проверить это по caller arithmetic, а не только по constructor constants.

### 15.3 Контракт `0x1407136D`

Проверить:

- порядок аргументов;
- действительно ли `[EBP+0x10]` — requested size;
- действительно ли `page+0xF8` — free-list head;
- назначение `page+0xFC` и соседних fields;
- смысл byte marker;
- корректность трактовки current/split/tail branches;
- означает ли `+8` header skip;
- что именно делает финальная `16x` arithmetic.

Это наиболее важная точка ближайшего static slice.

### 15.4 Корректность function boundaries

Некоторые native boundaries восстанавливались по control flow, а не по symbols. Независимо проверить:

- не начинается ли новый helper внутри ранее объединённого диапазона;
- не является ли `0x1407136D` частью другого wrapper;
- корректны ли `ret`/calling convention и количество аргументов;
- не перепутаны ли `__cdecl`, `__thiscall` и stack-local temporaries.

Ошибочная boundary interpretation может сделать весь allocator contract правдоподобным, но неверным.

### 15.5 Client drawable architecture

Проверить восстановленную модель:

```text
registration
→ qsort/comparator
→ sorted drawable array
→ phase-7 dispatch
→ kind-specific handler
```

Нужно отдельно подтвердить:

- что `0x1202EFFC` действительно является queue/phase driver;
- что `(object+0x14)&0x3e` — kind dispatch field во всех relevant paths;
- что comparator keys для kind 4/8/2 не перепутаны;
- что phase number не является локальным branch label;
- что `0x1202E1FC` реально связан с door object, а не только с static `EF_DOOR` label.

### 15.6 Door runtime linkage

Это главный Client-side пункт для второго мнения. Нужно проверить на реальной сцене:

- stable resource id;
- registration ordinal;
- masked kind;
- comparator key;
- phase;
- actual entrypoint;
- object memory window;
- связь door state с downstream renderer/mask writes.

Static identity `kind 0x20 = EF_DOOR` не заменяет этот runtime proof.

### 15.7 Door depth, sorting и occlusion model

Независимо проверить, не приписывается ли `object+0x6CC` ошибочно как door depth. Возможные альтернативы: authored anchor, barrier depth, comparator-only sort key или expanded geometry value.

Также проверить:

- порядок door leaf/person/scenery passes;
- где реально выполняется dither;
- использует ли mask pass тот же state, что door renderer;
- не является ли observed port behavior accidental visual match.

### 15.8 Strategy instrumentation

Оценить, не слишком ли рано использовать hardware/software breakpoints и broad process probes. Предпочтительный порядок должен быть:

1. validated binary/module/PID;
2. known save/scene;
3. one-shot narrow callback/registration hook;
4. stable trace fields;
5. only then field watchpoints and renderer internals.

Нужно проверить, что no-hit probes не трактовались как доказательство отсутствия вызова.

### 15.9 Runtime blocker

Независимо проверить сам blocker, а не только его описание:

- Load failure действительно связан с save selection, а не с неверным window focus;
- `E:\Games\zlato22` использует ожидаемый `version.dll`;
- runtime writes действительно нельзя безопасно перенаправить;
- можно ли подготовить isolated copied runtime inside the allowed project boundary;
- достаточно ли attach к уже запущенному пользователем процессу для следующего trace.

До этой проверки нельзя объявлять native scene path недоступным по сути; пока заблокирована именно воспроизводимая fixture.

### 15.10 PAK/resource provenance

Проверить:

- корректность base и patch manifests;
- не смешаны ли revision variants;
- действительно ли `resources/unpacked/` содержит generated files;
- воспроизводится ли clean extraction/verification;
- соответствует ли resource id из native trace конкретному entry hash.

Любая ошибка здесь может создать ложную связь между native object и неправильным asset.

### 15.11 Replay and probe readiness

Нужно независимо проверить заявленный статус инфраструктуры:

- `TraceRecorder` не подключён к `Client.dll` hooks;
- `trace_validate` пока проверяет schema marker, а не full JSON contract;
- `recorder_smoke` не является native runtime trace;
- CMake targets не означают готовый Win32/x86 in-process probe.

Это особенно важно, чтобы следующий специалист не начал реализацию replay на synthetic/structural smoke data.

### 15.12 Выбор следующей стратегии

Нужно решить, что имеет больший information gain:

- завершить один узкий static allocator contract;
- сначала разблокировать scene fixture;
- сначала закрыть clean PAK variant;
- или построить whole-game inventory matrix.

Моя текущая рекомендация для независимой оценки: не продолжать широкие allocator/callback census paths без доказанного caller. Сначала проверить `0x14071165`/`0x1407136D` низкозатратным static experiment, затем переключиться на fixture-gate и native scene trace.

### 15.13 Общий аудит confidence labels

Проверить каждый существенный `evidence/*.json` по цепочке:

```text
claim → address/range → raw source → validator/replay → status
```

Особенно искать случаи, где:

- `INFERRED` случайно описан как `PROVEN`;
- validator подтверждает только hash/schema, но не semantics;
- static evidence выдаётся за runtime observation;
- отсутствие trace ошибочно записано как отсутствие функции;
- количество созданных artifacts используется как proxy для progress.

### 15.14 Протоколы и IPC

Нужно отдельно проверить, действительно ли game flows полностью локальны или существуют network/IPC contracts, которые не были исследованы. Проверить imports, process handles, named pipes, sockets, shared memory, command-line/configuration endpoints и file-based message queues в `GoldenLand.exe`, `Client.dll`, `Server.dll`, `dare.dll` и `protect.dll`. Не объявлять отсутствие network/IPC по отсутствию текущих captures.

### 15.15 Форматы save и progression state

Нужно независимо восстановить структуру `Saves/*.sav`: version/header, checksum, scene/location, party/person state, inventory, quests, flags and serialization boundaries. Проверить несколько copied saves с controlled one-variable differences. Это важно, потому что текущий runtime blocker partly зависит от того, можно ли выбрать воспроизводимую известную сцену.

### 15.16 Форматы levels, persons и scripts

Нужно проверить contracts для level/resource/script families, включая `.scr`, `.age`, person/item records and referenced asset IDs. Сопоставить parser output с clean base manifest и отдельно с selected patch. Цель — отличить настоящий format field от имени/offset, случайно выведенного из mixed tree или одного файла.

---

## 16. Краткое объяснение для меня
### Мини-словарь

- **Allocator** — внутренний менеджер памяти: выдаёт программе небольшие участки памяти и возвращает неиспользуемые участки.
- **Renderer** — часть программы, которая решает, какие объекты и в каком порядке рисовать на экране.
- **Trace** — журнал событий программы: какой объект, функция или этап был вызван и с какими данными.
- **Fixture** — заранее подготовленное известное состояние для проверки; здесь это конкретный сохранённый файл и известная игровая сцена.
- **PID** — номер запущенного процесса игры.
- **Hash** — контрольный отпечаток файла; по нему проверяют, что исследуется именно тот же файл.
- **Manifest** — список ресурсов с путями, размерами и контрольными отпечатками.
- **Patch overlay** — набор изменений поверх базовых ресурсов игры.

Ниже отдельно отмечены факты, ограничения и отдельно помеченные планы; наличие плана не означает, что соответствующая проверка уже выполнена.

### Что исследуется


Мы пытаемся понять, как устроена GoldenLand 2 внутри, чтобы затем воспроизвести её поведение в `zlato2`. Это включает не только картинку на экране, но и загрузку ресурсов, меню, сохранения, диалоги, бой, путешествия, персонажей, скрипты, звук и игровой интерфейс.

### Что уже понятно

Доказано несколько отдельных частей:

- игра состоит из основного `.exe` и DLL, где `Client.dll` отвечает за значительную часть отображения и интерфейса, а `Server.dll` содержит, среди прочего, внутренний менеджер памяти;
- в `Client.dll` есть очередь объектов для отображения: объекты регистрируются, сортируются, а затем обрабатываются по этапам;
- найден путь, который статически помечен как обработчик двери;
- в `Server.dll` найден менеджер памяти, который резервирует большой участок памяти, выдаёт маленькие блоки, при необходимости подключает новые страницы и возвращает неиспользуемые страницы операционной системе;
- для этих выводов сохранены дизассемблированные фрагменты, hashes и маленькие проверяющие скрипты;
- clean base resource extraction уже проверена: 33 646 файлов совпадают по hash с manifest counterparts; отдельно остаются patch overlay и 16 manifest-only entries.

Это не означает, что игра уже восстановлена. Поняты отдельные механизмы, а не вся цепочка игры.

### Что пока непонятно

- Как именно сохранение приводит игру в конкретную известную сцену.
- Как конкретная дверь из сцены `(254,110)` связана с найденным обработчиком.
- Что именно означает каждое поле объекта отображения и значение sort key.
- Где именно выполняется закрывание двери, затемнение, маскирование и порядок объектов.
- Как устроены сохранения, уровни, персонажи и игровые скрипты.
- Как внутренний менеджер памяти связан с реальным игровым объектом.
- Что означает часть арифметики менеджера памяти с `+8` и множителем `16`.
- Подключены ли уже подготовленные средства записи trace к настоящим callbacks `Client.dll`. Сейчас нет.

### Зачем были нужны последние этапы

Последние этапы разбирали внутренний менеджер памяти `Server.dll`. Цель была не «сделать игру», а проверить, что найденные функции действительно образуют единый механизм:

```text
зарезервировать память
→ подключить страницы
→ выдать блок
→ освободить блок
→ отключить пустую страницу
```

Это помогло исправить неверное первоначальное объяснение некоторых значений и сохранить доказательства для будущего специалиста. Но прямой связи с полноценной игровой сценой пока нет, поэтому продолжать этот уровень детализации бесконечно не стоит.

### Что сейчас мешает продвинуться

Главная проблема — нет безопасной, воспроизводимой игровой сцены для эксперимента. Игра запускается через внешний DXWnd runtime и доходит до меню, но автоматизированный переход через Load не дал подтверждённой сцены. Кроме того, внешний runtime может писать autosave, configuration и logs за пределами `zlato2re`, что нельзя разрешать без контроля.

Пока нет одновременно:

```text
известный save
→ известная scene
→ подтверждённый PID
→ правильные module hashes
→ outputs только внутри zlato2re
→ trace конкретных игровых объектов
```

нельзя честно утверждать, что найденный static door path исполняется для нужной двери.

### Насколько исследование приблизилось к конечной цели

Не существует объективного процента завершения: для всей игры не задана полная измеримая acceptance matrix. Текущая оценка `20–25%` — субъективная оценка покрытия конечной цели, а не факт и не процент готового кода.

Точнее будет сказать так:

- отдельный mode-2 memory manager исследован довольно глубоко;
- часть static `Client.dll` display pipeline описана;
- clean base resources inventory частично закрыт;
- runtime scene trace, save/progression matrix, portable replay и whole-game parity ещё не закрыты.

Поэтому количество созданных evidence-файлов нельзя использовать как показатель готовности игры.
Ближайшая дешёвая проверка — посмотреть, как внутренний менеджер памяти получает размер запроса и как он размещает блоки. Затем отдельно проверить, куда программа обращается с выданным адресом. Это нужно, чтобы понять, действительно ли несколько байтов служат заголовком блока, а возвращаемый адрес указывает на данные.

После этих максимум двух статических проверок менеджер памяти следует временно заморозить. Дальше полезнее:

- решить проблему доступа к заранее известной сохранённой игре и сцене;
- восстановить форматы сохранений, уровней, персонажей и сценариев;
- отдельно проверить один вариант обновлённых ресурсов;
- получить первый настоящий журнал событий `Client.dll`, а не только описание функций по машинному коду;
- сравнить подтверждённое поведение с кодом `zlato2`.

Если контролируемый запуск подготовить не удастся, не нужно снова повторять те же клики в меню. Следует продолжить проверку файлов и ресурсов, прямо указывая, что живая игровая сцена пока недоступна.



---

## 17. Материалы для передачи

### Обязательно передать другому специалисту

```text
docs/2026-09-17_reverse-engineering-zlato2re-handoff-report.md
```
Что это: этот handoff целиком — scope, доказательства, гипотезы, blocker, самокритика и планы.

```text
README.md
FULL_GAME_SCOPE.md
START_FULL_GAME.md
START_HERE.md
RESEARCH_BRIEF.md
EVIDENCE_CONTRACT.md
TRACE_SCHEMA.md
```
Что это: binding scope, launch/resource rules, исходный renderer brief и правила статусов/evidence.

```text
runtime/manifest.json
runtime/inventory.json
resources/manifest.json
resources/pak-manifest.json
resources/pak-base-manifest.json
resources/pak-patch-manifest.json
```
Что это: runtime paths, известные module/save hashes и PAK provenance. `runtime/inventory.json` нужно refresh-ить перед новым tracing.

```text
evidence/native-server-14070e6d-mode2-20260916.txt
evidence/native-server-14070e6d-mode2-tail-20260916.txt
evidence/native-server-14072610-mode2-init-helper-20260916.txt
evidence/native-server-14070e6d-mode2-contract-20260916.json
evidence/native-server-14070e6d-mode2-contract-20260916-validator.py
```
Что это: constructor private arena contract и его проверка.

```text
evidence/native-server-14071007-mode2-consumers-20260916.txt
evidence/native-server-mode2-metadata-census-20260916.txt
evidence/native-server-14071007-mode2-consumer-contract-20260916.json
evidence/native-server-14071007-mode2-consumer-contract-20260916-validator.py
```
Что это: page trim, address mapping, state update и lazy growth contract.

```text
evidence/native-server-1407136d-existing-range-20260916.txt
evidence/native-server-1407136d-existing-range-contract-20260916.json
evidence/native-server-1407136d-existing-range-contract-20260916-validator.py
```
Что это: existing-page block allocator; главный материал для ближайшего дешёвого static audit.

```text
evidence/native-server-full-disassembly-20260916.txt
```
Что это: derived full Server disassembly input, на который ссылается metadata census. Использовать только с указанными SHA-256 provenance checks.

```text
evidence/native-asset-family-inventory.json
evidence/native-full-pak-integrity.json
```
Что это: clean base extraction already proven: 33646 workspace files, 0 SHA-256 mismatches, 16 manifest-only entries.

```text
probe/README.md
probe/trace_recorder.cpp
probe/trace_recorder.hpp
probe/recorder_smoke.cpp
replay/README.md
replay/trace_validate.cpp
replay/trace_model.hpp
CMakeLists.txt
tools/validate_trace.py
tools/snapshot_runtime.py
```
Что это: реальный статус probe/replay/build infrastructure. Важно: recorder не подключён к `Client.dll`; `trace_validate` проверяет schema marker, а не полноценные поля trace.

```text
runtime/launcher/dxwnd_zlato2.lnk
runtime/launcher/start-dxwnd.cmd
```
Что это: authoritative launch path; запускать только после контроля внешних writes.

Вне проекта, только read-only inputs и без копирования в writable project:

```text
E:\Games\zlato2\GoldenLand.exe
E:\Games\zlato2\Client.dll
E:\Games\zlato2\Server.dll
E:\Games\zlato22\GoldenLand.exe
E:\Games\zlato22\Client.dll
E:\Games\zlato22\Server.dll
```
Их hashes уже записаны в `runtime/inventory.json`; перед новым экспериментом требуется refresh.

### Полезно передать

```text
evidence/native-client-geometry-live-trace-20260916.json
evidence/native-client-door-runtime-status-20260915.json
evidence/native-client-runtime-callback-status-20260916.json
evidence/native-4813c8-runtime-marker-capture-blocker-20260916.json
evidence/native-4813c8-runtime-marker-capture-blocker-20260916-validator.py
```
Что это: исходные Client/runtime no-hit, menu-only и address-assumed материалы. Они обязательны для независимой проверки runtime blocker, хотя не доказывают door linkage.

```text
evidence/native-server-140700d9-selector-20260916.json
evidence/native-server-140700d9-selector-20260916-validator.py
evidence/native-server-1406c0d0-contract-20260916.json
evidence/native-server-1406c0d0-contract-20260916-validator.py
evidence/native-server-1408a244-writer-20260916.json
evidence/native-server-1408a244-writer-20260916-validator.py
```
Что это: дополнительные Server contracts, полезные для проверки ABI и callsite context.

Следующие группы optional; они не входят в минимальный передаваемый набор и требуют выбора только тех файлов, на которые есть ссылка из конкретного claim:

```text
evidence/native-46d8-*.json
evidence/native-454a*.json
evidence/native-4813c8-*.json
evidence/native-411*.json
evidence/native-412*.json
evidence/native-goldenland-*.json
```
Что это: callback, vtable, timer, context и parser artifacts. Перед использованием проверить статус каждого файла: validator подтверждает consistency/evidence hash, но не обязательно runtime semantics.

```text
tools/_native_*.py
tools/address-manifest.json
tools/extract_address_ranges.py
tools/capture_pe_inventory.py
tools/pak/
```
Что это: probe helpers, address extraction, PE inventory и PAK tooling. Особенно полезны для независимого воспроизведения, но не считать каждый script успешным native experiment.

```text
evidence/native-14089048-runtime-process-check-20260916.txt
evidence/native-14089048-runtime-process-check-20260916-repeat.txt
evidence/native-14089048-runtime-watch-blocker-20260916.json
```
Что это: menu-only runtime result и ограничения process/probe workstream.

### Можно не передавать

- `resources/unpacked/` как authoritative resource source: это legacy mixed tree; его нельзя использовать для доказательств base/patch provenance.
- `replay/trace_validate` executable и `probe/recorder_smoke` как native behavior evidence: это structural/compile smoke, не настоящий game trace.
- `evidence/example.trace.jsonl`: synthetic schema smoke data, не native evidence.
- `tools/__pycache__/` и прочие generated bytecode caches.
- огромные необработанные логи и повторные дублирующие captures, если на них нет ссылки из JSON contract или blocker record.
- внешние `GoldenLand.exe`, DLL, saves и archives как копии: передавать нужно пути и hashes, а не модифицировать/дублировать external inputs.
- старые derived artifacts без `derived_from`, hash или понятной связи с claim; сначала проверить их provenance.

### Минимальный набор для независимой проверки

Если специалисту нужно начать быстро, достаточно передать:

```text
docs/2026-09-17_reverse-engineering-zlato2re-handoff-report.md
runtime/inventory.json
EVIDENCE_CONTRACT.md
RESEARCH_BRIEF.md
evidence/native-server-14070e6d-mode2-contract-20260916.json
evidence/native-server-14070e6d-mode2-contract-20260916-validator.py
evidence/native-server-14070e6d-mode2-20260916.txt
evidence/native-server-14071007-mode2-consumer-contract-20260916.json
evidence/native-server-14071007-mode2-consumer-contract-20260916-validator.py
evidence/native-server-14071007-mode2-consumers-20260916.txt
evidence/native-server-1407136d-existing-range-contract-20260916.json
evidence/native-server-1407136d-existing-range-contract-20260916-validator.py
evidence/native-server-1407136d-existing-range-20260916.txt
evidence/native-asset-family-inventory.json
evidence/native-full-pak-integrity.json
probe/README.md
replay/README.md
CMakeLists.txt
```

Первое действие специалиста: проверить hashes/provenance этих файлов, затем решить, доступен ли controlled save/scene. Не начинать с нового широкого disassembly census.

---

## 18. Client.dll audit и первый runtime hook: результат этапа

### A. Ghidra audit

Ghidra project уже существует вне writable boundary:

```text
G:\ws\zlato2\tmp-ghidra-client\client.gpr
G:\ws\zlato2\tmp-ghidra-client\client.rep\
```

Его metadata подтверждает импорт `Client.dll`, но project помечен `READ_ONLY=false`; открывать и менять его нельзя. `analyzeHeadless`/Ghidra launcher, Frida и x32dbg в текущем PATH не найдены. Поэтому новый Ghidra audit в этом срезе не заявляется. Ниже — повторная проверка существующих disassembly/evidence, а не новый Ghidra result.

| Function/RVA | Old interpretation | Result from existing evidence | Confidence | Important xrefs |
|---|---|---|---|---|
| `0x1202effc` | queue / phase setup | bounded entry; stores one stack argument at `this+0x95CC`, calls two setup helpers, installs comparator `0x1202BBDC`; `ECX=this` | PROVEN boundary; STRONGLY_INFERRED role | `0x1202f018` pushes comparator |
| `0x1202bbdc` | comparator | bounded comparator with two stack object arguments; dereferences both vptrs, uses `(+0x14)&0x3E`, dispatches kinds `2/4/8/0x20`, calls `0x1202bb10`, `0x1202bb88`, `0x1202bab0`, `0x1202ba40` | PROVEN control flow; UNKNOWN semantic field names | comparator installed by `0x1202effc` |
| `0x1202e148` | phase-7 dispatch | phase-7 body is the distinct `0x1202e148..0x1202e1FA` region; `0x1202e1FB` is a `nop`, `0x1202e1FC` starts the separate handler with `push edi`. The broader start `0x1202e0EC` still needs independent function-boundary classification. The body reads drawable list at `this+0x95D0` and dispatches by `([drawable+0x14]&0x3E)` | PROVEN dispatch/handler split; outer boundary UNKNOWN | kind `0x20` branch at `0x1202e1B4` |
| `0x1202e410` | raw kind-4 renderer | bounded `86`-instruction entry; large local frame; existing evidence identifies kind-4 renderer and low-level blitter use | PROVEN entry/role; fields incomplete | `0x1202c6f0` |
| `0x1202e1fc` | kind-`0x20` / `EF_DOOR` path | bounded handler; receives `drawable+0x3BC` address, rejects zero `[arg+0]`, calls service object `0x12110F3C` slot `+0x1C`, consumes result `+0x108/+0x10C/+0x110` | PROVEN generic kind-`0x20` handler; door linkage UNKNOWN | selected by `0x1202e148` |
| `0x1202c6f0` | low-level renderer | bounded blitter-like routine; `ECX` is render context, one stack object/record argument is read, destination derives from Client render offsets | PROVEN low-level role; exact object type UNKNOWN | called by renderer paths |
| `0x1202f17c` | mask scene loop | bounded mask scene loop; reads local coordinates/counters and compares scene/mask data | PROVEN bounded behavior | adjacent mask helpers |
| `0x1202f774` | mask parity | existing extracted range has boundary mismatch (`0x1202F6CE` actual extraction vs requested `0x1202F6D0`); local counter/parity behavior is supported, exact function start UNKNOWN | PROVEN local behavior; boundary UNKNOWN | mask parity range |
| `0x1202f317` | mask selection | existing extracted range starts `0x1202F2EC`, not requested `0x1202F2F0`; tests bit `0x40000000` in the selected record path | PROVEN test; exact boundary UNKNOWN | mask selection range |
| `0x1202b4b0` | door-state toggle | extracted range starts `0x1202B459`, not requested `0x1202B460`; copies a string/record and enters a state/update path; exact relation to a world door remains UNKNOWN | PROVEN bounded code; door semantics HYPOTHESIS | old label `door_toggle` is not proof |

No function above has a newly proven C++ type or stable semantic field names. `field_6CC`, `field_3BC`, `unknown_flags`-style names remain safer than names inferred from old notes.

### B. Runtime instrumentation point

Chosen point: `Client.dll + RVA 0x2E1FC` — loaded address `ClientBase + 0x2E1FC`.

Why:

- it is immediately after the masked-kind branch;
- only the `([drawable+0x14] & 0x3E) == 0x20` branch reaches it;
- entry `EBP` is the address of the embedded record at `drawable+0x3BC`;
- the hook can derive the candidate drawable, raw/masked kind, `+0x3BC` readiness value, `+0x3C8`, caller return address and stack words;
- it does not need to modify game state.

Prepared implementation:

```text
tools/_native_door_registration_probe.py
```

New mode:

```text
python tools/_native_door_registration_probe.py 45 <PID> --door-dispatch --no-drive
```

The existing Frida/x32dbg choices were unavailable. The fallback remains the existing ctypes/WOW64 debugger, but it now performs a required Toolhelp module check before arming:

- enumerates the target PID modules;
- finds `Client.dll`;
- records loaded path, base and image size;
- hashes the loaded file and requires the known `Client.dll` SHA-256;
- converts `0x1202E1FC` from preferred-image VA to `ClientBase + RVA`;
- restores every armed byte in `finally`.

Expected record shape:

```json
{
  "client_module": {"path": "...\\Client.dll", "base": "0x...", "sha256": "..."},
  "target": "0x...",
  "caller_return": "0x...",
  "embedded_record": "0x...",
  "derived_drawable": "0x...",
  "raw_kind": "0x...",
  "masked_kind": "0x20",
  "flags_3bc": "0x...",
  "field_3c8": "0x..."
}
```

The script passes `python -m py_compile`; no live attach was attempted because no validated PID/fixture was available and the approved external DXWnd launcher remains outside the writable-output boundary.

### C. Runtime result

No new `0x2E1FC` runtime trace was obtained in this stage.

Existing runtime evidence does show a real Client object crossing two indirect vtable methods:

```text
evidence/native-client-geometry-live-trace-20260916.json
```

It records `3171` geometry-entry hits and `3014` activation-entry hits, representative object pointers, vptr `0x12125D08`, and callers `0x120C91C5` / `0x1202E344`. However, that capture is explicitly `address-assumed`: it did not record loaded module base or image identity. It is useful evidence of a live object-like path, not a module-validated door trace.

The precise blocker is:

```text
no controlled known save/scene PID with validated Client.dll module identity
```

Already excluded:

- the static kind-`0x20` branch does exist;
- the old geometry probe can capture repeated object method entries;
- the existing door-registration run did not observe EF_DOOR in its particular scene;
- menu-only runs cannot disprove a gameplay handler.

### D. Door A/B readiness

| Question | Answer |
|---|---|
| Can we already distinguish a door object? | Static `([object+0x14]&0x3E)==0x20` is a candidate and the label `EF_DOOR` exists; concrete runtime door identity is not proven. |
| Can we reproducibly switch its state? | No. `0x1202B4B0` is only a static state/update candidate; no controlled door-state transition was captured. |
| Can we make a controlled A/B trace? | Not yet. The hook is prepared, but no validated same-scene Fixture A/B is available. |
| Exactly one blocker | No safe, known save/scene PID with validated loaded `Client.dll` base/path/hash. |

### E. Information gain

1. **Какое поведение стало понятнее?**  
   Статически подтверждено, где общий masked-kind `0x20` handler вызывается; runtime hook теперь сможет связать его с конкретным drawable без address-assumed attach.

2. **Какой новый `PROVEN` факт получен?**  
   Новый игровой runtime-факт не получен. Получен проверенный инструментальный факт: новый режим hook не вооружает hard-coded VA, пока не подтвердит PID, путь, hash и loaded base `Client.dll`; затем использует `base + RVA`.

3. **Что теперь можно проверить в `zlato2` позже?**  
   После появления Fixture A/B можно сравнить для одного кандидата raw/masked kind, `+0x3BC`, `+0x3C8`, caller, handler entry и минимальный набор полей — без гигабайтного object dump.

4. **Почему работа была необходима, если нового runtime-факта нет?**  
   Она закрыла риск повторить прежний address-assumed trace и превратить неверный адрес в ложное доказательство. Следующий запуск теперь либо даст module-validated door candidate, либо даст конкретную причину отказа до изменения процесса.
