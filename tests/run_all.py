"""Run the WHOLE test suite and print one total.

This exists because reporting "15 tests pass" from test_person_placement.py
alone was wrong: the session suite is 32 tests across four files, and two of
them cover surfaces the person/render changes touch. That mis-scope recurred
repeatedly before this runner existed.

Each file is run as its own process because they do not share a runner:
test_person_placement.py is a custom script with bare test_* functions and its
own demo(), while the other three are unittest modules. Discovery alone would
silently skip the former.

    python tests/run_all.py
"""
import glob
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
# Discovered, NOT hand-listed: an explicit list is exactly how a new test file
# gets written and silently left out of the suite.
FILES = sorted(os.path.basename(p) for p in
               glob.glob(os.path.join(HERE, 'test_*.py')))


def run(path):
    p = subprocess.run([sys.executable, os.path.join(HERE, path)],
                       capture_output=True, text=True)
    out = p.stdout + p.stderr
    # unittest prints "Ran N tests"; the custom runner prints "ALL PASS".
    m = re.search(r'Ran (\d+) tests?', out)
    n = int(m.group(1)) if m else (len(re.findall(r'^PASS ', out, re.M)))
    ok = p.returncode == 0 and (not out.strip() or 'FAILED' not in out)
    # A skip is NOT a pass: the ordinary run must show it, or a green total would
    # hide live-desktop cases that never executed.
    m = re.search(r'(?:\(skipped=(\d+)\)|skipped[= ](\d+))', out)
    skipped = int(m.group(1) or m.group(2)) if m else 0
    return n, ok, out, skipped


# Recorded test counts per file. String-anchored patching silently deleted a
# test twice this session - the file went 7 -> 6 with a green run and no error,
# because a lost test is not a failure. These floors turn that into a failure.
FLOORS = {
    'test_training_wear.py': 63,  # floor aligned 2026-12-21: actual 63
    'test_training_tryon.py': 11,  # floor aligned 2026-12-21: actual 11
    'test_training_walk.py': 52,  # floor aligned 2026-12-19: actual 52
    'test_wear_static.py': 22,  # floor aligned 2026-12-19: actual 22
    'test_compositor.py': 6, 'test_dialogue.py': 13, 'test_dialogue_corpus.py': 6,
    'test_alt_factor.py': 56,
    'test_calc_gate.py': 18,
    'test_effect_rows.py': 33,
    'test_modifier_eval.py': 8,
    'test_pathcost.py': 9,  # floor aligned 2026-12-15: actual 9  # FUN_140025ac/25cc/27c4/029dc/02ae0 leaves
    'test_pathfind.py': 15,  # FUN_1400ff28/ffd4 + FUN_14010d38 twin (floor aligned 2026-12-15: actual 15)
    'test_person_name_chain.py': 2,
    'test_route_equivalence.py': 4,  # +1 ff28 budget-mode semantics (2026-12-15)
    'test_slice_inputs.py': 6,
    'test_physical_damage.py': 5,
    'test_cscript_dialogue_subset.py': 83,
    # Bounded Gryn P388 purchase consumer; floor travels with its test file.
    'test_gryn_trade_exchange.py': 5,
    'test_kotar_gryn_route_purchase.py': 1,
    'test_kotar_gryn_trade_checkpoint.py': 1,
    'test_kotar_gryn_walk_purchase.py': 1,
    'test_kotar_gryn_walk_trade_checkpoint.py': 1,
    'test_gryn_two_instance_trade.py': 4,  # +1 terminal sell-back of 325
    'test_gryn_save_snapshot.py': 2,
    'test_container_diff.py': 10,
    'test_gryn_first_entry_generation.py': 202,  # +1 asset33 return walk pin (2993); +1 asset26 return walk pin (2992); +1 asset45 return walk pin (2991); +1 exit-go feet-goals pin (2990); +1 asset26 walk arrival pin (2988); +1 asset45 walk arrival pin (2987); +1 asset36 walk arrival pin (2986)  # +5 l1_2 generated walk pins (p662/p707/p655/p448/p711); l11_2 chained pins present once (duplicate defs removed 2026-12-15; floor was miscounted 162)  # +1 P448 loopback; +1 P655 l9 loopback; +1 P472 l10_2 direct-edge walk pin; +1 P167 l53 fresh-anchor walk pin; +1 P570 l1_2_2 anchor walk pin; +1 Gryn l1_1 fresh-anchor walk pin; +1 P114 l19_2 anchor walk pin; +1 P166 l19_4 anchor walk pin; +1 P324 l19 fresh-anchor walk pin; +1 P348 l42_1 anchor walk pin; +1 P570 l42 fresh-anchor walk pin; +1 P418 l12_2_2 anchor walk pin; +1 P174 l9_2_1 anchor walk pin; +1 P88 l3_1_2 anchor walk pin; +1 P300 l4_1 anchor walk pin; +1 generated sell-back; +1 P166 Varuh l10_2 generated-only; +1 P724 smith1 l11_1 generated-only; +1 P617 silk l11_2 generated-only; +1 P318 bugs l12_1 generated-only; +1 P166 Varuh l19_4 generated-only; +2 P876/P696 l2_1 generated+saved; +1 P777 sister1 l11_1 generated-only; +1 P584 caravaner l6_2 generated-only; +1 P543 agent l14_1 generated-only; +1 P787 lekar5 l3_3 generated+saved; +1 P231 oldman l42 generated-only; +1 P654 second l3_3 generated-only; +1 P787 lekar5 l7_2 generated+saved; +1 P729 smith2 l4_2_2 generated-only; +1 P570 marvia l42 generated-only; +1 P348 tipograf l42_1 generated-only; +1 P677 citizen3 l5_2 generated+saved; +1 P675 citizen1 l6_2 generated-only; +1 P648 monk l6_2 generated-only; +1 P708 richwoman l7_2 generated+saved; +1 P648 monk l9_1 generated-only; +1 P671 caravaner2 l9_2 generated-only; +1 P174 documents_maker l9_2_1 generated-only; +1 P589 aferist l2_1 generated-only; +1 P324 concurent l19 generated+saved; +1 P167 hermit l53 generated-only (buy-only, l53 save KeyError); +1 P418 prolem l12_2_2 generated-only; +1 P114 volkodlak l19_2 generated-only; +1 P570 marvia l1_2_2 generated-only; +1 P74 piven l2_2_1 generated+saved; +1 P88 jeveler l3_1_2 generated-only; +1 P231 oldman l42_1 generated-only; +1 P567 baloon l7_2_1 generated-only; +1 P567 baloon l9_2 generated-only; +1 Varuh l10_2 walk pin; +2 P876/P696 l2_1 walk pins; +2 P589/P74 walk pins; +2 smith1/sister1 l11_1 walk pins; +4 silk/bugs/richwoman/lekar5-l7_2 walk pins; +1 P448 l9_2 mid-dialogue trade pin
    # +1 p300l4 terminal generated+saved (custom d300.age script)
    # +1 p472l10 terminal generated-only (universal trader script)
    # +2 p517l13/p517l14 terminal generated-only (both P517 placements)
    # +1 p195l6 terminal generated-only (custom d195.age script)
    # +1 p447l9 terminal generated-only (universal trader script)
    # First-pass merchant generation port (explicit RNG state); floor travels with its test file.
    'test_merchant_generation.py': 21,
    'test_dialogue_presentation.py': 6,
    'test_dialogue_delivery.py': 9,
    'test_global_map.py': 2, 'test_interaction.py': 4, 'test_movement.py': 8,
    'test_person_placement.py': 33,
    'test_render_debug.py': 7,
    'test_person_script_corpus.py': 2, 'test_level_corpus.py': 1,
    # Saved-window AP episode analysis (gate off + refill at the second Space).
    'test_turn_ap_trace.py': 14,  # floor grew with run37 markers and run38 owner-base tests
    # Evidence search tool: matching rules, field paths, controls on the real corpus.
    'test_re_evidence_search.py': 12,
    'test_render_player.py': 4,
    'test_scene_geometry.py': 6, 'test_save_corpus.py': 25,
    'test_save_identity.py': 9, 'test_save_r2_legs.py': 3,
    'test_travel.py': 9, 'test_bt_hero_tail.py': 7,
    'test_progress.py': 6,
    'test_native_movement.py': 4, 'test_native_interaction.py': 3,
    'test_native_state_gates.py': 9,
    'test_native_kotar_acceptance.py': 11,
    'test_interactive_session.py': 7,
    'test_native_burst_input.py': 4,
    'test_ground_movement.py': 65,  # 65 after the participant occupancy sync tests
    'test_l13_movement.py': 12,
    'test_tdsc.py': 7,
    'test_sdsc.py': 3,
    'test_render_exits.py': 6,
    'test_dialogue_branch_identity.py': 2,
    'test_dialogue_farewell_branch.py': 1,
    'test_dialogue_presentation_sequence.py': 1,
    'test_dialogue_viewer_pages.py': 2,
    'test_quest_progress.py': 4,
    'test_quest_registration.py': 13,
    'test_tk_journey_panel.py': 64,
    'test_palace_walk.py': 19,
    'test_post_8390_checkpoint.py': 6,
    'test_post_audience_checkpoint.py': 3,
    'test_c475_worldmap.py': 1,
    'test_c421_selfverifying_acceptance.py': 1,
    'test_c431_joined_artifact.py': 1,
    'test_c388_p253_successor.py': 2,
    'test_c389_pass_producer.py': 1,
    'test_c391_p252_postclose.py': 1,
    'test_c457_reward_guard.py': 2,
    'test_c463_fresh_child.py': 1,
    'test_c467_departure.py': 1,
    'test_c469_resume.py': 2,
    'test_c470_resume.py': 3,
    'test_c471_terminal.py': 1,
    'test_c472_terminal.py': 1,
    'test_c474_terminal.py': 1,
    'test_walk_edge_l33_l32.py': 2,
    'test_walk_edge_l122_l123.py': 2,
    'test_walk_edge_l123_l122.py': 2,
    'test_walk_edge_l42_l41.py': 2,
    'test_walk_edge_l10_chain.py': 2,
    'test_walk_edge_l10_grand.py': 2,
    'test_walk_edge_l7_chain.py': 2,
    'test_walk_edge_l10_1_4.py': 2,
    'test_walk_edge_l33_sub.py': 2,
    'test_walk_edge_l4_l9_sub.py': 4,
    'test_walk_edge_batch_sub.py': 2,
    'test_walk_edge_batch2.py': 2,
    'test_walk_edge_l93_sub.py': 2,
    'test_walk_edge_town.py': 4,
    'test_commander_close_checkpoint.py': 10,
    'test_game_clock.py': 8,
    'test_save_vars.py': 5,
    'test_re_workflow.py': 19,
    # Iteration845 replaced obsolete assertions for the previously swapped
    # cell_groups/points_entrance layouts; the corrected contract set is 25.
    'test_script_parser_contract.py': 25,
    'test_self_check.py': 6, 'test_ui_panel.py': 25, 'test_spell_fx.py': 4,
    'test_journal_hud.py': 10,
    'test_transfers.py': 3, 'test_sound_map.py': 11, 'test_shader_script_corpus.py': 1,
    'test_inv_corpus.py': 4, 'test_viewport.py': 5,
    # Iteration1515/1516: the sdb content-layer corpus (4 checks: exact
    # closure over all 45 members, content-decided text key, item names,
    # dialogue plaintext, semantic UI-label join, fail-closed labels,
    # packaged item names and descriptions for any UID, and one named
    # dialogue phrase set with its member digest).
    'test_sdb_content_layer.py': 10,
    # Iteration1532: the placed-dialogue surface (control, measured counts,
    # bare-key split) over the packaged levels and scripts.
    'test_dialogue_placement.py': 30,
    # Iteration1539: the CScript command table read from Server.dll, and the
    # evaluator constants tied to it (65 entries; RS_StartDialog exists).
    'test_command_table.py': 3,
    # Iteration1554: a second NPC's dialogue through the viewer's own
    # DialogueDelivery/DialoguePresentation path (open, reply, re-entry, close).
    'test_placed_dialogue.py': 38,  # P526 flag must not seed a foreign graph
    # Iteration1662: the ordinary foreground-free placed terminal (authored
    # page, committed write, inspect join, refusals, publication-fault retry).
    # Iteration1727 adds the fallible-retirement transaction: a refused clear
    # must keep the exact transition retryable, plus the synthetic initial-end.
    # Iteration1728 adds the travel-source and reader-edge refusal pairs.
    # Iteration1729 adds the travel-aware journey profile and its route bind;
    # Iteration1731 pins the resumed-document default save path; Iteration1732
    # adds the journey source-refusal/retry pin; Iteration1736 adds the paired
    # script-owner move and its journey round trip (schema 5); Iteration1741 adds
    # the atomic restart pins (invocation identity, open-page refusal, resume
    # identity, publication-fault retention and same-child retry).
    'test_placed_terminal.py': 219,
    # Iteration1669: the bounded guardian progress checkpoint (explicit save at a
    # closed boundary, strict resource/session-bound resume, named refusals).
    'test_placed_checkpoint.py': 24,
    # Iteration1649: the single fail-closed input gate every real-input path
    # uses (refuse when not foreground, when the owner PID differs, or when the
    # owner cannot be read; admit only the expected window and owner).
    'test_input_gate.py': 11,
    # Iteration1650: the control-state boundary (STOP, missing/unreadable
    # owner, inactive owner) refuses; only a readable active owner admits.
    'test_control_state.py': 9,
    # Iteration1651: the RETAINED consumer refuses with zero keys delivered
    # (real subprocess, not a fixture), and admits only the foreground owner.
    'test_viewer_input_consumer.py': 15,
    'test_inventory.py': 12,
    'test_kotar_restart.py': 6,
    'test_kotar_session_checkpoint.py': 9,
    'test_kotar_terminal_checkpoint.py': 50,
    'test_kotar_reply_focus_preflight.py': 7,
    'test_scenario_oracle.py': 6, 'test_server_dialogue.py': 4,
    'test_entity_presentation.py': 21,  # +1 idle-cycle tb_fun transition test
    'test_zemfira_entry.py': 23,
    'test_rl5_checkpoint.py': 19,
    'test_rl5_checkpoint_boundary.py': 4,
    'test_disposable_resource_prune.py': 12,
    'test_zemfira_party.py': 10,
    'test_zemfira_terminal.py': 35,
    'test_dialogue_keyboard_choices.py': 5,
    'test_live_companion_order.py': 6,
    'test_dialogue_text.py': 14,
    'test_ally_policy.py': 14,
    'test_hero_record.py': 16,
    'test_hero_effective.py': 23,
    'test_omp_specialist_bridge.py': 14,
    'test_pe_map.py': 6,
    # The 0x14007fb0 modifier census + twin/id53/id30 shapes from Server.dll.
    'test_modifier_sites.py': 4,
    # P-equation port (7), quest-gated dialogue keys (1 test, 35 cases),
    # temple dialogue regressions + Tier-B decode.
    'test_prob_100.py': 7,
    'test_gated_dialogue_keys.py': 3,
    'test_weapon_chain_l13.py': 7,
    'test_generic_dialogues_l13.py': 5,
    'test_kotar_cycle_intro_gate.py': 5,
    'test_tier_b_decode.py': 4,
    'test_xp_level.py': 4,
    'test_save_info.py': 4,
    'test_save_editor.py': 24,
    'test_life_regen.py': 5,
    'test_stat_training.py': 21,  # +3 reputation getter/change tests
    'test_vk_keys.py': 6,
    'test_magic_cost.py': 49,  # +3 buff-arm tests; +7 pre-roll/getter/roll/side-row tests; +4 time-gate/completion tests; +2 amount-word tests
    'test_hero_core.py': 2,
    'test_c386_schema27_journey.py': 16,
    'test_c387_marker_retarget.py': 1,
    'test_c390_pass_admission.py': 1,
    'test_c392_t38_receiver.py': 1,
    'test_c393_exact_edge.py': 3,
    'test_c393_viewer_handoff.py': 1,
    'test_c394_native_preflight.py': 1,
    'test_c395_destination_context.py': 1,
    'test_c396_l3_2_producer.py': 1,
    'test_c397_native_admission.py': 1,
    'test_c398_fault_provenance.py': 1,
    'test_c398_target_path.py': 3,
    'test_c399_control_boundaries.py': 3,
    'test_c399_os_child_acceptance.py': 1,
    'test_c400_os_child_acceptance.py': 1,
    'test_c406_placed_session_snapshot.py': 1,
    'test_c406_terminal_snapshot.py': 2,
    'test_c407_default_snapshot.py': 1,
    'test_c408_terminal_source_fault.py': 1,
    'test_c409_terminal_acceptance.py': 1,
    'test_c413_ordinary_walk_p333.py': 1,
    'test_c414_l33_p333_checkpoint.py': 1,
    'test_c414_l33_p333_consumer.py': 1,
    'test_c415_tk_schema28_w.py': 1,
    'test_c418_dual_consumer.py': 1,
    'test_c419_joined_consumers.py': 1,
    'test_c420_joined_acceptance.py': 1,
    'test_c422_selfverifying_acceptance.py': 1,
    'test_c458_terminal_checkpoint.py': 1,
    'test_c459_real_input_gate.py': 2,
    'test_c473_prerequisite.py': 1,
    'test_exit_discovery.py': 3,
    'test_exit_goal.py': 4,  # +1 no-free-approach refusal coverage (2026-12-16)
    'test_exit_point.py': 3,
    'test_farewell_checkpoint.py': 7,
    'test_farewell_handoff.py': 2,
    'test_farewell_walk_checkpoint.py': 3,
    'test_game_command.py': 8,
    'test_journey_dialogue_layout.py': 1,
    'test_journey_walk.py': 2,
    'test_menu_layout.py': 6,
    'test_native_close_wallet_differential.py': 2,
    'test_native_combat_log.py': 5,
    'test_native_diary_root_group.py': 16,
    'test_native_diary_surface.py': 3,
    'test_native_l1_3_admission.py': 2,
    'test_native_pointer.py': 6,
    'test_onward_l1_1.py': 1,
    'test_operator_activity.py': 3,
    'test_picker_gate.py': 7,
    'test_placed_travel_script.py': 11,
    'test_save_capture_source.py': 6,
    'test_c460_effect_gate.py': 1,
    'test_c460_speaker_controls.py': 1,
    'test_c461_resize.py': 1,
    'test_c462_l31_route.py': 1,
    'test_c463_l33_persistence.py': 1,
    'test_c464_t38_roundtrip.py': 1,
    'test_c415_held_load_repair.py': 1,
    'test_hero_card.py': 15,
    'test_persons_template.py': 3,
    'test_skirmish_viewer_path.py': 54,  # viewer path + hidden Tk layout/clicks/body
    'test_participant_body.py': 6,  # static NPC body chain and composition join
    'test_skirmish_ui.py': 18,  # skirmish controller: AP agreement, isolated training
    'test_combat_sim.py': 136,  # +1 LOS gate (2026-12-15); TurnOrderTest: priority f32/modifier arithmetic, save blocks, ties, refusal, start, dead skip; TargetSelectionTurnTest
    'test_target_selection.py': 8,  # FUN_1401ab74 picker: filters, score, grid, ties, capacity
    'test_magic_entries.py': 26,  # +1 immunity getter-fed wire test; +1 gods_ice_blood buff row (brick_wall retargeted); +1 pre-roll resisted; +1 effect-records join; +1 cold float time_scale
    'test_ai_arm.py': 41,  # +1 matrix_gate FUN_140197c8 (2026-12-15); +1 acquire_blocker
    'test_terminal_legs_l13.py': 9,
    'test_spells.py': 4,
    'test_spellbook.py': 4,
    'test_item_labels.py': 3,
    'test_hero_items.py': 5,
    'test_merchant_stock.py': 5,
    'test_rest_advance.py': 5,
    'test_item_stats.py': 7,
    'test_item_generation_parse.py': 6,  # native .itm/sdb parse (Ilon axe idx1618)
    'test_native_rng.py': 5,  # MSVC rand/FUN_140061e4 truncation semantics
    'test_los.py': 16,  # +1 reach_clear FUN_1401245c fb1c semantics (2026-12-15)
    'test_weapon_code.py': 14,  # weapon code contained port; floor added 2026-12-15 (was missing)
    'test_tanner_trade_path.py': 3,
    'test_quest_tables.py': 8,
    'test_bt_vars.py': 7,  # +2 writer roundtrip/refusal tests
    'test_diary_graph.py': 9,
    'test_inter_trader_path.py': 3,
    'test_shop_oracle.py': 6,
    'test_trade_price.py': 5,
    'test_yan_p386_l12.py': 6,
    'test_gryn_trade_walk.py': 5,
    'test_zhrez_oracle.py': 1,
    'test_keeper_oracle.py': 1,
    'test_xp_awards.py': 4,
    'test_door_triggers.py': 5,
    'test_door_layer.py': 10,  # +SEF states, +native Player, +clone/scene-cache isolation (12-16)
    'test_door_scenario.py': 2,  # door_sklad trigger+route scenario + doors snapshot (2026-12-16)
    'test_door_persistence_e2e.py': 1,  # ordinary CLI save/resume door scenario across processes (2026-12-16)
    'test_l13_route_census.py': 5,  # L1_3 route differential census (2026-12-16)
    'test_native_l13_fixtures.py': 12,  # live L1_3 route/door/combat fixtures + current-planner recompute (2026-12-16)
    'test_route_execution_model.py': 2,  # centre-line unroll contract + native executor trace cross-check (2026-12-16)
    'test_viewer_ground_lattice.py': 1,  # native (12,9) ground-click regression via the real Tk handler (2026-12-16)
    'test_tile_grid.py': 7,  # +2 MHDR static-bit RL5 fixture + CGRP exact (2026-12-15)
    'test_weapon_ammo.py': 5,
    'test_recipes.py': 5,
    'test_scenario_demo.py': 9,
    'test_diary_blocks.py': 12,  # +2 native framing roundtrip/refusal tests
    'test_tribe_chunk.py': 4,
    'test_hstry_chunk.py': 3,
    'test_hero_chunk.py': 3,
    'test_world_chunks.py': 2,
    'test_save_file.py': 2,
    'test_diary_meta.py': 4,
    'test_diary_groups.py': 7,
    'test_hero_templates.py': 4,
    'test_wear_slots.py': 4,
    'test_date_epoch.py': 5,
}


if __name__ == '__main__':
    argv = []
    log_override = ''
    jobs = int(os.environ.get('ZLATO2RE_RUN_ALL_JOBS') or 1)
    i = 1
    while i < len(sys.argv):
        arg = sys.argv[i]
        if arg.startswith('--jobs='):
            jobs = int(arg.split('=', 1)[1])
        elif arg == '--jobs' and i + 1 < len(sys.argv):
            i += 1
            jobs = int(sys.argv[i])
        elif arg.startswith('--log='):
            log_override = arg.split('=', 1)[1]
        elif arg == '--log' and i + 1 < len(sys.argv):
            i += 1
            log_override = sys.argv[i]
        else:
            argv.append(arg)
        i += 1
    only = [arg for arg in argv if not arg.startswith('-')]
    after = ''
    rerun_failed = '--rerun-failed' in argv
    for arg in argv:
        if arg.startswith('--after='):
            after = arg.split('=', 1)[1]
    battery_dir = os.path.normpath(os.path.join(HERE, '..', 'runs',
                                                'test-battery'))
    failed_path = os.path.join(battery_dir, 'failed.json')
    previous_bad = set()
    if rerun_failed:
        if not os.path.exists(failed_path):
            print('NO FAILED RECORD at %s; run the full battery first'
                  % failed_path)
            sys.exit(2)
        import json as _json
        with open(failed_path, encoding='utf-8') as _stream:
            previous_bad = set(_json.load(_stream))
        picked = [f for f in FILES
                  if f in previous_bad
                  and (not only or any(part in f for part in only))
                  and f > after]
    else:
        picked = [f for f in FILES
                  if (not only or any(part in f for part in only))
                  and f > after]
    if jobs > 1 and len(picked) > 1:
        # Per-file subprocesses are independent; run them concurrently
        # but report in the original picked order. Default stays 1
        # (sequential) because some suites share fixed fixture paths
        # under runs/ and concurrent writers are not audited file by file.
        # The c47x terminal family is additionally load-sensitive: under
        # jobs=4 cluster load its subprocess walks time out (measured
        # 2026-12-14, evidence/runall-parallel-unsafe-20261214.json), so
        # those files always run serially first.
        # The c413-c463 chain shares retained artifacts under runs/
        # (c414 produces iteration2456-c414/closed.json consumed by
        # c415; c413/c420 append shared call logs; measured 2026-12-15
        # battery#4 jobs=4: doubled calls + missing closed.json, all
        # green serially), so they run serially first in FILES order.
        # c461 (real-Tk resize over retained iteration2561-c447,
        # 20 s view deadline) failed 4 consecutive jobs=4 batteries
        # while passing standalone/rerun (2026-12-15); same family,
        # serial here — no assertion weakened.
        serial = {'test_c471_terminal.py', 'test_c472_terminal.py',
                  'test_c474_terminal.py',
                  'test_c413_ordinary_walk_p333.py',
                  'test_c414_l33_p333_checkpoint.py',
                  'test_c414_l33_p333_consumer.py',
                  'test_c415_held_load_repair.py',
                  'test_c420_joined_acceptance.py',
                  'test_c461_resize.py',
                  'test_c463_fresh_child.py'}
        by_name = {}
        for f in picked:
            if f in serial:
                by_name[f] = run(f)
        rest = [f for f in picked if f not in by_name]
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=jobs) as pool:
            for f, result in zip(rest, pool.map(run, rest)):
                by_name[f] = result
        results = [by_name[f] for f in picked]
    else:
        results = [run(f) for f in picked]
    total = 0
    total_skipped = 0
    skipped_files = []
    bad = []
    log_parts = ['argv: %s\npicked: %d file(s)\n' % (' '.join(sys.argv),
                                                      len(picked))]
    for f, (n, ok, out, skipped) in zip(picked, results):
        log_parts.append('\n===== %s (%d tests, %s) =====\n%s\n'
                         % (f, n, 'OK' if ok else 'FAIL', out))
        total += n
        total_skipped += skipped
        if skipped:
            skipped_files.append('%s:%d' % (f, skipped))
        floor = FLOORS.get(f)
        short = (floor is not None and n < floor)
        # A new test file has no floor, so it would be unguarded in silence.
        # Say so, and warn when a floor is stale-low so the table cannot drift.
        if floor is None:
            note = '  NO FLOOR RECORDED'
        elif short:
            note = '  DROPPED BELOW FLOOR %d' % floor
        elif n > floor:
            note = '  RAISE THE FLOOR TO %d' % n
        else:
            note = ''
        skip_note = '  %d SKIPPED' % skipped if skipped else ''
        if note:
            print('%-28s %3d tests  %s%s%s' % (f, n, 'OK' if ok else 'FAIL', skip_note, note))
        else:
            print('%-28s %3d tests  %s%s' % (f, n, 'OK' if ok else 'FAIL', skip_note))
        if short or floor is None:
            bad.append(f)
        if not ok:
            bad.append(f)
            # Console shows a bounded diagnostic fragment; the full
            # per-file output is preserved in the battery log below.
            fragment = out
            for marker in ('\nFAIL:', '\nERROR:'):
                pos = out.find(marker)
                if pos >= 0:
                    fragment = out[pos + 1:]
                    break
            print(fragment[:1500])
    os.makedirs(battery_dir, exist_ok=True)
    # Log separation (2026-12-15, fixed same day): latest.log and
    # failed.json belong to FULL runs only. A targeted run (file
    # filters or --after slice) writes targeted.log (or --log) and
    # leaves failed.json untouched, so a green targeted probe can
    # never wipe the full-run failure record. --rerun-failed writes
    # rerun.log and rewrites failed.json as (previous failures not
    # rerun this time) | (still failing). Never redirect stdout
    # into the runner's own log file from the shell.
    full_run = not only and not after and not rerun_failed
    if log_override:
        log_path = os.path.normpath(
            log_override if os.path.isabs(log_override)
            else os.path.join(battery_dir, log_override))
        os.makedirs(os.path.dirname(log_path), exist_ok=True)
    elif rerun_failed:
        log_path = os.path.join(battery_dir, 'rerun.log')
    elif only or after:
        log_path = os.path.join(battery_dir, 'targeted.log')
    else:
        log_path = os.path.join(battery_dir, 'latest.log')
    with open(log_path, 'w', encoding='utf-8', errors='replace') as _stream:
        _stream.write(''.join(log_parts))
    import json as _json
    if full_run:
        failed_record = bad
    elif rerun_failed:
        failed_record = sorted((previous_bad - set(picked)) | set(bad))
    else:
        failed_record = None
    if failed_record is not None:
        with open(failed_path, 'w', encoding='utf-8') as _stream:
            _json.dump(failed_record, _stream, indent=1)
    print('-' * 46)
    if total_skipped:
        print('%-28s skipped=%d (%s)'
              % ('SKIPPED', total_skipped, ', '.join(skipped_files)))
    print('%-28s %3d tests  %s' % ('TOTAL', total,
                                   'OK' if not bad else 'FAIL: %s' % bad))
    print('LOG    %s' % log_path)
    if failed_record is None:
        print('FAILED %s untouched (targeted run; full-run record kept)'
              % failed_path)
    else:
        print('FAILED %s (%d file(s); rerun: python tests/run_all.py --rerun-failed)'
              % (failed_path, len(failed_record)))
    sys.exit(1 if bad else 0)
