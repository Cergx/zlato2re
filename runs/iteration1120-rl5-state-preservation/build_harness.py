"""Build the Iteration1120 checkpoint state-preservation Tk acceptance harness."""
import hashlib
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

RUN = Path('runs/iteration1120-rl5-state-preservation')
BASE = Path('runs/iteration1119-rl5-checkpoint-positive/base_viewer_verify.py')
DEST = RUN / 'viewer_verify.py'
source = BASE.read_text(encoding='utf-8')
base_sha256 = hashlib.sha256(BASE.read_bytes()).hexdigest()
from automation.host_paths import immutable_input_roots, resolve_host_path

project = resolve_host_path('project_root').resolve()
assert RUN.resolve().is_relative_to(project)
for protected_name, protected_path in immutable_input_roots().items():
    protected_path = protected_path.resolve()
    assert (RUN.resolve() != protected_path
            and protected_path not in RUN.resolve().parents), protected_name


def sub(old, new, count=1):
    global source
    actual = source.count(old)
    assert actual == count, (actual, old[:120])
    source = source.replace(old, new, count)


RUN.mkdir(parents=True, exist_ok=True)
sub('iteration1114-rl5-checkpoint-cross',
    'iteration1120-rl5-state-preservation', count=2)
sub("        'iteration': 1114,\n        'cycle_id': 'RE-C042',\n        'revision': 1,",
    "        'iteration': 1120,\n        'cycle_id': 'RE-C042',\n        'revision': 3,")
sub("    out.mkdir(parents=True, exist_ok=True)",
    "    out.mkdir(parents=True, exist_ok=True)\n"
    "    acquisition_source_identity = source_identity()\n"
    "    acquisition_harness_sha256 = hashlib.sha256(\n"
    "        Path(__file__).read_bytes()).hexdigest()\n"
    "    checkpoint_payload_at_start = None\n"
    "    checkpoint_document_at_start = None\n"
    "    if arm in ('checkpoint-resume', 'checkpoint-resume-unconfigured',\n"
    "               'checkpoint-resume-ablated'):\n"
    "        checkpoint_payload_at_start = Path(CHECKPOINT_PATH).read_bytes()\n"
    "        checkpoint_document_at_start = json.loads(\n"
    "            checkpoint_payload_at_start.decode('utf-8'))\n"
    "        (out / 'checkpoint-read-before-launch.json').write_bytes(\n"
    "            checkpoint_payload_at_start)")
sub("        # The RESTORE-ONLY ablation: the restore's application of the\n"
    "        # settled position and camera is removed for this execution only,\n"
    "        # so the fresh process starts from its initial capture.\n",
    "        # The RESTORE-ONLY ablation removes the complete movement-state\n"
    "        # application while retaining checkpoint parsing and UI controls.\n")
sub("        def no_restore_position(self, world_position, camera):\n",
    "        def no_restore_position(self, world_position, float_world, camera,\n"
    "                                heading, camera_follow_enabled):\n")
sub("            if arm == 'checkpoint-resume':\n"
    "                # The PUBLISHED restored state, read from the fresh\n"
    "                # process's own session.\n",
    "            if arm in ('checkpoint-resume', 'checkpoint-resume-unconfigured',\n"
    "                       'checkpoint-resume-ablated'):\n"
    "                # The PUBLISHED movement state in this fresh process.\n")
sub("                    'world': list(movement.controlled.world_position),\n"
    "                    'cell': list(movement.current_cell),\n"
    "                    'camera': list(movement.camera),\n",
    "                    'world': list(movement.controlled.world_position),\n"
    "                    'float_world': list(movement.controlled.float_world),\n"
    "                    'cell': list(movement.current_cell),\n"
    "                    'camera': list(movement.camera),\n"
    "                    'heading': movement.heading,\n"
    "                    'camera_follow_enabled': movement.camera_follow_enabled,\n")
sub("                counters['restored_state'] = restored\n"
    "                labelling = []\n",
    "                counters['restored_state'] = restored\n"
    "                if checkpoint_document_at_start is not None:\n"
    "                    counters['checkpoint_read_before_launch'] = {\n"
    "                        'bytes': len(checkpoint_payload_at_start),\n"
    "                        'sha256': hashlib.sha256(\n"
    "                            checkpoint_payload_at_start).hexdigest()}\n"
    "                    if arm in ('checkpoint-resume',\n"
    "                               'checkpoint-resume-unconfigured'):\n"
    "                        expected = checkpoint_document_at_start\n"
    "                        for saved, live in (\n"
    "                                ('world_position', 'world'),\n"
    "                                ('float_world', 'float_world'),\n"
    "                                ('cell', 'cell'), ('camera', 'camera'),\n"
    "                                ('heading', 'heading'),\n"
    "                                ('camera_follow_enabled',\n"
    "                                 'camera_follow_enabled'),\n"
    "                                ('party_members', 'party_members'),\n"
    "                                ('session_overrides', 'session_overrides')):\n"
    "                            expect(restored[live] == expected[saved],\n"
    "                                   'restored %s differs from prelaunch bytes'\n"
    "                                   % saved)\n"
    "                labelling = []\n")
sub("                expect(readback is not None\n"
    "                       and readback.get('readback') == 'POLICY_SET'\n"
    "                       and readback.get('policy_code') == 1,\n"
    "                       'the restored policy is not the stored authored one: %r'\n"
    "                       % (readback,))\n",
    "                if arm == 'checkpoint-resume':\n"
    "                    expect(readback is not None\n"
    "                           and readback.get('readback') == 'POLICY_SET'\n"
    "                           and readback.get('policy_code') == 1,\n"
    "                           'the restored policy is not the stored authored one: %r'\n"
    "                           % (readback,))\n"
    "                elif arm == 'checkpoint-resume-unconfigured':\n"
    "                    expect(not checkpoint_document_at_start['policies']\n"
    "                           and not checkpoint_document_at_start['policy_flags'],\n"
    "                           'the no-policy checkpoint contains authored state')\n"
    "                    expect(readback is not None\n"
    "                           and readback.get('readback') == 'NO_POLICY',\n"
    "                           'the unconfigured session gained a policy: %r'\n"
    "                           % (readback,))\n"
    "                if arm in ('checkpoint-resume',\n"
    "                           'checkpoint-resume-unconfigured'):\n"
    "                    frame().save(out / 'checkpoint-restored-before-stage.png')\n")
sub("            counters['camera_before'] = list(movement.camera)\n"
    "            live_button('Enable camera follow (PORT_ONLY)').invoke()\n"
    "            root.update()\n"
    "            counters['camera_after'] = list(movement.camera)\n"
    "            if arm == 'checkpoint-resume':\n",
    "            counters['camera_before'] = list(movement.camera)\n"
    "            keep_restored_follow = (\n"
    "                arm in ('checkpoint-resume', 'checkpoint-resume-unconfigured')\n"
    "                and movement.camera_follow_enabled)\n"
    "            if keep_restored_follow:\n"
    "                follow_button = live_button(\n"
    "                    'Disable camera follow (PORT_ONLY)')\n"
    "                counters['restored_follow_button'] = str(\n"
    "                    follow_button.cget('text'))\n"
    "            else:\n"
    "                live_button('Enable camera follow (PORT_ONLY)').invoke()\n"
    "            root.update()\n"
    "            counters['camera_after'] = list(movement.camera)\n"
    "            if keep_restored_follow:\n")
sub("            if arm == 'checkpoint-write':\n"
    "                step(save_checkpoint_control, 250)\n"
    "                return\n",
    "            if arm == 'checkpoint-write':\n"
    "                step(move_to_checkpoint_state, 250)\n"
    "                return\n")
sub("        def save_checkpoint_control():\n",
    "        def move_to_checkpoint_state():\n"
    "            counters['phase'] = 'move-to-checkpoint-state'\n"
    "            click_image(*cell_screen((59, 83)))\n"
    "            settle_then(after_checkpoint_move)\n\n"
    "        def after_checkpoint_move():\n"
    "            counters['checkpoint_pre_save_state'] = {\n"
    "                'world': list(movement.controlled.world_position),\n"
    "                'float_world': list(movement.controlled.float_world),\n"
    "                'cell': list(movement.current_cell),\n"
    "                'camera': list(movement.camera),\n"
    "                'heading': movement.heading,\n"
    "                'camera_follow_enabled': movement.camera_follow_enabled}\n"
    "            expect(movement.current_cell == (59, 83),\n"
    "                   'checkpoint movement did not settle on (59,83)')\n"
    "            expect(movement.heading == 4,\n"
    "                   'checkpoint movement did not produce settled heading 4')\n"
    "            expect(movement.camera_follow_enabled,\n"
    "                   'checkpoint movement lost camera-follow mode')\n"
    "            frame().save(out / 'checkpoint-pre-save-settled.png')\n"
    "            step(save_checkpoint_control, 250)\n\n"
    "        def save_checkpoint_control():\n")
sub("                counters['checkpoint_bytes'] = os.path.getsize(CHECKPOINT_PATH)\n"
    "                with open(CHECKPOINT_PATH, 'rb') as stream:\n"
    "                    counters['checkpoint_sha256'] = hashlib.sha256(\n"
    "                        stream.read()).hexdigest()\n",
    "                with open(CHECKPOINT_PATH, 'rb') as stream:\n"
    "                    checkpoint_payload = stream.read()\n"
    "                checkpoint_document = json.loads(\n"
    "                    checkpoint_payload.decode('utf-8'))\n"
    "                counters['checkpoint_bytes'] = len(checkpoint_payload)\n"
    "                counters['checkpoint_sha256'] = hashlib.sha256(\n"
    "                    checkpoint_payload).hexdigest()\n"
    "                counters['checkpoint_written_state'] = {\n"
    "                    'world': list(movement.controlled.world_position),\n"
    "                    'float_world': list(movement.controlled.float_world),\n"
    "                    'cell': list(movement.current_cell),\n"
    "                    'camera': list(movement.camera),\n"
    "                    'heading': movement.heading,\n"
    "                    'camera_follow_enabled': movement.camera_follow_enabled}\n"
    "                for saved, live in (\n"
    "                        ('world_position', 'world'),\n"
    "                        ('float_world', 'float_world'),\n"
    "                        ('cell', 'cell'), ('camera', 'camera'),\n"
    "                        ('heading', 'heading'),\n"
    "                        ('camera_follow_enabled',\n"
    "                         'camera_follow_enabled')):\n"
    "                    expect(checkpoint_document[saved] ==\n"
    "                           counters['checkpoint_written_state'][live],\n"
    "                           'writer checkpoint %s differs from live state'\n"
    "                           % saved)\n")
sub("            click_image(*cell_screen(RESUME_CELL))\n"
    "            settle_then(after_resume)\n",
    "            target = ((59, 83) if arm == 'checkpoint-write-unconfigured'\n"
    "                      else RESUME_CELL)\n"
    "            click_image(*cell_screen(target))\n"
    "            settle_then(after_resume)\n")
sub("            expect(counters['after_resume']['cell'] == list(RESUME_CELL),\n"
    "                   'the ground command did not settle the actor on %r: %r'\n"
    "                   % (list(RESUME_CELL), counters['after_resume']))\n"
    "            step(quit_viewer, 250)\n",
    "            target = ((59, 83) if arm == 'checkpoint-write-unconfigured'\n"
    "                      else RESUME_CELL)\n"
    "            expect(counters['after_resume']['cell'] == list(target),\n"
    "                   'the ground command did not settle the actor on %r: %r'\n"
    "                   % (list(target), counters['after_resume']))\n"
    "            if arm == 'checkpoint-write-unconfigured':\n"
    "                step(save_checkpoint_control, 250)\n"
    "                return\n"
    "            step(quit_viewer, 250)\n")
sub("        if arm == 'checkpoint-write':\n"
    "            argv += ['--checkpoint-path', CHECKPOINT_PATH]\n"
    "        elif arm == 'checkpoint-resume':\n"
    "            argv += ['--resume-checkpoint', CHECKPOINT_PATH]\n",
    "        if arm in ('checkpoint-write', 'checkpoint-write-unconfigured'):\n"
    "            argv += ['--checkpoint-path', CHECKPOINT_PATH]\n"
    "        elif arm in ('checkpoint-resume',\n"
    "                     'checkpoint-resume-unconfigured',\n"
    "                     'checkpoint-resume-ablated'):\n"
    "            argv += ['--resume-checkpoint', CHECKPOINT_PATH]\n")
sub("        'source_identity': source_identity(),\n"
    "        'harness_sha256': hashlib.sha256(\n"
    "            Path(__file__).read_bytes()).hexdigest(),\n"
    "        'base_harness_sha256': hashlib.sha256(\n"
    "            Path('runs/iteration1109-ally-cancel-refusal/'\n"
    "                 'viewer_verify.py').read_bytes()).hexdigest(),",
    "        'source_identity_at_start': acquisition_source_identity,\n"
    "        'source_identity_at_exit': source_identity(),\n"
    "        'harness_sha256_at_start': acquisition_harness_sha256,\n"
    "        'harness_sha256_at_exit': hashlib.sha256(\n"
    "            Path(__file__).read_bytes()).hexdigest(),\n"
    "        'base_harness_sha256': '" + base_sha256 + "',\n"
    "        'checkpoint_read_before_launch': (\n"
    "            {'bytes': len(checkpoint_payload_at_start),\n"
    "             'sha256': hashlib.sha256(\n"
    "                 checkpoint_payload_at_start).hexdigest()}\n"
    "            if checkpoint_payload_at_start is not None else None),")
sub("RESUME_CELL = (71, 79)\n",
    "RESUME_CELL = (71, 79)\nCHECKPOINT_CELL = (59, 83)\n")
sub("or arm == 'checkpoint-resume'",
    "or arm in ('checkpoint-resume', 'checkpoint-write-unconfigured')",
    count=2)
sub("cell_screen((59, 83))", "cell_screen(CHECKPOINT_CELL)")
sub("movement.current_cell == (59, 83)",
    "movement.current_cell == CHECKPOINT_CELL")
sub("target = ((59, 83) if arm == 'checkpoint-write-unconfigured'",
    "target = (CHECKPOINT_CELL if arm == 'checkpoint-write-unconfigured'",
    count=2)
DEST.write_text(source, encoding='utf-8')
print('base_harness_sha256', base_sha256)
print('built_harness_sha256', hashlib.sha256(DEST.read_bytes()).hexdigest())
print('written', DEST)
