<!-- re-reports {"cycle_id":"RE-C036","revision":1,"review_baseline":1064,"N":4} -->

# Active autonomous RE iteration reports

RE-C036 selected r1/G2,baseline/review1064,N4 NEW starts,0/4,cycle0/10,
firstunused1065. No substantive C036 start recorded. Begin/finish append here
only after default verifies/applies the transition and verifies/acknowledges
the ONE required closed-C035 Russian result.

RE-C035 CLOSED COMPLETED finalr1,acceptance_met:true for its original bounded
calculated900 outcome,1062–1064=3/4 interval,3/10 unique cycle starts,three
completed canonical reports,no unfinished IDs. Final plan/reports preserved
VERBATIM under reviews/archive/RE-C035/ before this reset. Native selected-reply/
party movement/formation/follow parity is NOT claimed. C034 remains partial;
C033/C032 and all earlier cycle histories remain unchanged.

900 removes admitted companion,writes4.0,closes; session-consuming15090 re-entry
adds her back and writes HeroHasParty2.0. Actual Tk scales1/2, effect-only
ablation/restoration, actual retained-old/repeated-after-success controls,
subsequent movement and observed callback-clean Quit accepted within review
limits.4443 remains unsupported; argument-count error retains4394/no NEW page.
Wrong-page/retained/repeated controls silent, not generic same-key-session guards.
Retained JSON headers1060/C034 are stale; paths/hashes/canonical starts delimit
C035.1063 scale2 predates helper extraction; four1064 arms match current recorded
six modules,not every transitive input. No exhaustive historical-write audit.
Review: reviews/review-RE-C035-r1.md.

Successor: native-backed %%HeroName formatting and actual admitted session-name
producer through real dialogue text and900/session/re-entry/movement at both
scales. No copied Вертас,guessed default,fixture-only completion,renamed native892
campaign or ally AI expansion. PORT_ONLY/admitted labels remain.
Ready receipt: reviews/transitions/RE-C035-to-RE-C036.json.

Append canonical start/report markers below through tools/re_workflow.py.

<!-- re-start {"iteration": 1065, "iteration_id": "Iteration1065", "cycle_id": "RE-C036", "started_utc": "2026-10-21T09:13:06.804296+00:00"} -->

<!-- re-report {"iteration": 1065, "iteration_id": "Iteration1065", "cycle_id": "RE-C036", "outcome": "completed", "body_sha256": "2726a81f205576609e2ee30d2d9cf4b0488adb339d88486283f99f4143af087e"} -->
# Iteration1065 — RE-C036 r1 (G2, 1/4) — the %%HeroName token contract recovered

**Outcome: completed.** The first RE-C036 work item is partially done: the exact packaged token contract is recovered, and the hero-name bytes producer is recorded as a missing dependency rather than guessed. The port is unchanged in this milestone.

**The packaged token contract is exact (proven packaged).** The SDB member `sdb\dialogs\dialogsphrases.sdb` (854634 bytes) holds the literal token `%%HeroName` 98 times, and the whole token set is {HeroName: 98, money: 2, race_race: 3, price: 1}. The token boundary is `%%` plus the name with the surrounding spaces and punctuation outside it — the RL_5 page text is `Как скажешь, %%HeroName . Только возвращайся, ладно?` — so the substitution replaces the token in place and leaves the surrounding spacing.

**'HeroName' is a name of the Server's dialogue server, not a wording guess (proven static, Server.dll).** The CBDialogServer string block holds `LastPhrase`, `HeroName` and `LastAnswer` immediately before the dialogue member templates `scripts\dialogs\%s.cs` and `%s.scr`, in the same block as the `RS_AllyCmd` command names and the `CMD_ALLY_*` argument names. The script VM looks a name up through `FUN_14074260` (the 'HeroName' lookup site is `0x14043960`) and, when the name is absent, copies the default bytes from the table at `0x1407fcc8` into the slot.

**The save does not supply the name (proven packaged).** The configured RL_5 save (495544 bytes) was scanned for CP1251 Cyrillic strings and holds only mojibake inside the compressed chunks, so the hero-name bytes are not in the save and cannot be read from it.

**The substitution site is not yet located (honest limit).** The Server holds no `%%HeroName` literal and no `%%` token literal in a data string, and the Client holds no 'HeroName' string, so the routine that rewrites the token in the phrase text is still unidentified. The VM's numeric `%u` substitution through `FUN_1406ad5a` is proven; the name substitution site is not.

**The port keeps the raw token, as the plan requires.** No unsupported token is guessed away, silently deleted or replaced by a retained player's name, and the port's behaviour is unchanged in this milestone.

**Next.** Iteration1066 recovers the substitution site and the hero-name bytes producer: locate the Server routine that expands the `%%` token in the phrase text, and take a bounded read-only native capture of the configured RL_5 session's hero name from the native hero actor's name field (the `+0x220` name field of the Iteration921 finding), so an admitted producer exists for the port's expansion. Evidence: `evidence/product-iteration-1065.json`; runs: `runs/iteration1065-zemfira-heroname-token/`.
<!-- /re-report -->

<!-- re-start {"iteration": 1066, "iteration_id": "Iteration1066", "cycle_id": "RE-C036", "started_utc": "2026-10-21T09:22:00.000000+00:00"} -->

<!-- re-report {"iteration": 1066, "iteration_id": "Iteration1066", "cycle_id": "RE-C036", "outcome": "completed", "body_sha256": "253f53e599c13c431dbf2d43244027f61f7664aff14a0799c39e8250327fa654"} -->
# Iteration1066 — RE-C036 r1 (G2, 2/4) — the session's native hero name is admitted

**Outcome: completed.** The producer's VALUE is now admitted by a read-only native session: the configured RL_5 session's own hero actor name record reads `Hero`. The substitution chain is still unproven, so the port is unchanged in this milestone.

**The configured RL_5 session's native hero name is admitted (proven runtime, read-only native).** The client entity with id 1 (the controlled hero, the entity the Iteration909 chain joined to the server actor key 1) points at the server actor `0x104571c0`, whose bounded name record at `actor+0x48` holds the length dword 4 and the text `Hero` at `actor+0x4c`. The read is the native's own value in the configured slot1 RL_5 session, without a click and without a write.

**The 'Вертас' fixture is excluded by evidence, not by assumption.** The configured game's own `GoldenLand.ini` holds `cl_username Вертас` (the native binaries read the same key with the default literal `Noname`), but the session's own hero actor name record reads `Hero` — so the username is NOT this session's hero name, and the plan's warning against a copied Вертас fixture is answered by a measurement rather than by a guess.

**The client's entity field is a different field (recorded, not used).** The client entity id 1's `+0x44` region decodes as `Cergx`, which is neither the server's name record nor a name; it is recorded and not used as an identity source.

**Two links remain unproven (honest limits).** The routine that rewrites the `%%` token in the phrase text is still not located (the Server's covered disassembly has no byte comparison against `%`, and the Server and the Client hold no `%%HeroName` literal), and the engine's setter of the `HeroName` script variable — the link from the hero actor's name record to that variable — is not located either. The name VALUE is admitted, the substitution chain is not.

**Nothing was fabricated.** No name was invented, no token was guessed away, the raw SDB text is unchanged, and the port still shows the raw `%%HeroName` token.

**Next.** Iteration1067 closes the substitution chain: locate the routine that expands the `%%` token in the phrase text and the engine's setter of the `HeroName` script variable, so the admitted session value can be joined to the token with a proven contract. Only then does the expansion get integrated into the Земфира page presentation, with the raw SDB text kept separately attributable. Evidence: `evidence/product-iteration-1066.json`; runs: `runs/iteration1066-zemfira-heroname-native/`.
<!-- /re-report -->
