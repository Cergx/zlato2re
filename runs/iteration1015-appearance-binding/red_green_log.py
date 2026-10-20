r"""Iteration1015 red/green execution log for the RE-C029 appearance binding.

The C029 milestone replaced the RL_5 controlled actor's bare global resource
constant with an EXPLICIT binding that is resolved through the native client
chain (person id -> scripts\persons\<id>.scr -> res_name: ->
persons\<res>\<res>.pad + persons\<res>\animation\<state>.csx) and that fails
closed on an absent or mismatched chain.

This script produces the inspectable "fails on the old defect" artifact. It
never modifies the working tree: the RED case loads a SCRATCH COPY of the
PRE-CHANGE production module, extracted from git, and runs the SAME observing
probes against both module versions.

  GREEN  the current production module -> every probe holds.
  RED    the pre-change module (git HEAD) -> the probes that describe the
         removed behaviour fail: a bare resource name is accepted, and a
         family the chain does not resolve to is accepted silently.
  GREEN  the current production module again -> still holding (the scratch run
         never touched the working tree).

Run:  python runs/iteration1015-appearance-binding/red_green_log.py
"""
import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRATCH = ROOT / 'runs' / 'iteration1015-appearance-binding' / '.tmp-red-green-binding'
LOG = ROOT / 'runs' / 'iteration1015-appearance-binding' / 'red-green-log.json'
MODULE = 'replay/entity_presentation.py'
# PINNED, NOT "HEAD": the pre-change module is the PARENT of the Iteration1015
# commit. Using the moving HEAD label would silently turn the RED phase green
# once the new module is committed - false evidence, not a failing probe.
PRE_CHANGE_REVISION = 'e59e244'
# A scratch module that still contains the new API is the wrong revision.
ABSENT_IN_PRE_CHANGE = 'AppearanceBinding'


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git_show(revision, relative):
    return subprocess.run(['git', 'show', '%s:%s' % (revision, relative)],
                          capture_output=True, check=True, cwd=str(ROOT)).stdout


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def probes(module, scripts, persons):
    """The observing probes. The SAME code runs against both module versions."""
    results = {}

    # 1. A bare resource name must be refused: the module may no longer
    #    associate a family with the controlled entity on its own.
    try:
        module.EntityPresentation('l0.p1035_siger')
        results['bare_resource_name_refused'] = False
        results['bare_resource_name_error'] = None
    except module.PresentationResourceError as exc:
        results['bare_resource_name_refused'] = True
        results['bare_resource_name_error'] = str(exc)

    # 2. A binding whose chain resolves to a DIFFERENT family must be refused
    #    instead of silently loading that other family.
    binding = getattr(module, 'AppearanceBinding', None)
    resolver = getattr(module, 'resolve_appearance_binding', None)
    if binding is None or resolver is None:
        results['mismatched_binding_refused'] = False
        results['mismatched_binding_error'] = (
            'the module has no binding concept')
        results['chain_resolution_available'] = False
    else:
        try:
            resolver(binding(person_id='l0.p142_siger',
                             res_name='l0.p1045_bandits_male03'),
                     scripts, persons)
            results['mismatched_binding_refused'] = False
            results['mismatched_binding_error'] = None
        except module.PresentationResourceError as exc:
            results['mismatched_binding_refused'] = True
            results['mismatched_binding_error'] = str(exc)
        results['chain_resolution_available'] = True

    # 3. The declared binding must resolve through the chain to the family the
    #    producer then uses.
    if binding is None or resolver is None:
        results['chain_resolves_declared_family'] = False
    else:
        try:
            resolved = resolver(binding(person_id='l0.p142_siger',
                                       res_name='l0.p1035_siger'),
                                scripts, persons)
            results['chain_resolves_declared_family'] = (
                resolved['res_name'] == 'L0.P1035_Siger'
                and resolved['family'] == 'l0.p1035_siger'
                and resolved['person_script']
                == 'scripts\\persons\\l0.p142_siger.scr')
        except Exception as exc:
            results['chain_resolves_declared_family'] = False
            results['chain_resolve_error'] = repr(exc)

    results['all_probes_hold'] = all(
        results[key] for key in ('bare_resource_name_refused',
                                 'mismatched_binding_refused',
                                 'chain_resolves_declared_family'))
    return results


def main():
    sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]
    import scene_render as sr
    scripts, persons = sr._appearance_paks()

    phases = []
    scratch_module = SCRATCH / 'entity_presentation_pre_change.py'
    pre_change_sha = None
    if SCRATCH.exists():
        shutil.rmtree(SCRATCH)
    SCRATCH.mkdir(parents=True)
    try:
        source = git_show(PRE_CHANGE_REVISION, MODULE)
        if ABSENT_IN_PRE_CHANGE.encode('utf-8') in source:
            raise SystemExit(
                'the pinned pre-change revision %s already contains %r: the RED '
                'phase would be green by construction' % (PRE_CHANGE_REVISION,
                                                          ABSENT_IN_PRE_CHANGE))
        scratch_module.write_bytes(source)
        pre_change_sha = hashlib.sha256(source).hexdigest()

        # GREEN: the current production module.
        current = load_module(ROOT / 'replay' / 'entity_presentation.py',
                              'entity_presentation_current')
        green = probes(current, scripts, persons)
        phases.append({'phase': 'GREEN', 'module': 'current production module',
                       'module_sha256': sha256(ROOT / 'replay' / 'entity_presentation.py'),
                       'probes': green, 'expected': 'all probes hold',
                       'holds': green['all_probes_hold']})

        # RED: the pre-change module from git.
        old = load_module(scratch_module, 'entity_presentation_pre_change')
        red = probes(old, scripts, persons)
        phases.append({'phase': 'RED', 'module': 'pre-change module (%s)'
                       % PRE_CHANGE_REVISION,
                       'module_sha256': pre_change_sha,
                       'probes': red,
                       'expected': 'the removed behaviour is observed',
                       'holds': not red['all_probes_hold']})

        # GREEN again: the scratch run must not have touched the production tree.
        again = load_module(ROOT / 'replay' / 'entity_presentation.py',
                            'entity_presentation_current_again')
        green2 = probes(again, scripts, persons)
        phases.append({'phase': 'GREEN-again', 'module': 'current production module',
                       'module_sha256': sha256(ROOT / 'replay' / 'entity_presentation.py'),
                       'probes': green2, 'expected': 'all probes hold',
                       'holds': green2['all_probes_hold']})
    finally:
        if SCRATCH.exists():
            shutil.rmtree(SCRATCH)

    ok = all(phase['holds'] for phase in phases)
    log = {'iteration': 'Iteration1015', 'cycle_id': 'RE-C029',
           'pre_change_revision': PRE_CHANGE_REVISION,
           'module': MODULE,
           'pre_change_module_sha256': pre_change_sha,
           'production_module_sha256': sha256(ROOT / 'replay' / 'entity_presentation.py'),
           'working_tree_modified': False,
           'phases': phases, 'ok': ok}
    LOG.write_text(json.dumps(log, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'ok': ok,
                      'phases': [{'phase': p['phase'], 'holds': p['holds'],
                                  'probes': {k: v for k, v in p['probes'].items()
                                             if isinstance(v, bool)}}
                                 for p in phases]}, indent=2))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
