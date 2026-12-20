"""Project-specific accounting/transition checks; never launches agents or RE.

Budget semantics: plan `N` is the number of unique substantive starts permitted
between two reviews of the same cycle (the review interval), and
`review_baseline` is the factual high-water already covered by a completed
review. `status` returns `review_due` when the interval is spent, NOT when work
must stop: at that point a completed `re-strategist` decision either extends the
same cycle with a new finite interval (a plan revision + ready revision receipt
applied by `revise`) or closes the cycle and activates a successor. The cycle
itself keeps a hard maximum of `HARD_CYCLE_MAX` unique starts, after which the
cycle must be closed honestly rather than extended again.
"""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import re

STATUS = 'reviews/workflow-status.json'
PLAN = 'AUTONOMOUS_RE_TASK_PLAN.md'
REPORTS = 'AUTONOMOUS_RE_REPORTS.md'
STATE = 'AUTONOMOUS_RE_STATE.md'
RESULTS = 'AUTONOMOUS_RE_RESULTS_RU.md'
HARD_CYCLE_MAX = 10
REVISION_DECISIONS = ('extend_budget', 'revise_approach')


class WorkflowError(ValueError):
    pass


def text(root, name):
    return inside(root, name).read_text(encoding='utf-8')


def inside(root, name):
    root = Path(root).resolve()
    p = (root / name).resolve()
    if not p.is_relative_to(root):
        raise WorkflowError('path leaves project: ' + str(name))
    return p


def metadata(source, tag):
    found = re.findall(r'<!-- ' + re.escape(tag) + r' (\{[^\n]*\}) -->', source)
    if len(found) != 1:
        raise WorkflowError('expected one ' + tag + ' header')
    return json.loads(found[0])


def entries(source, tag):
    return [json.loads(s) for s in re.findall(r'<!-- ' + re.escape(tag) + r' (\{[^\n]*\}) -->', source)]

def validate_recorded_utc(value):
    """Validate an optional legacy-compatible UTC result timestamp."""
    if (not isinstance(value, str) or not value or value.strip() != value
            or len(value) <= 10 or value[10] != 'T'):
        raise WorkflowError(
            'recorded_utc must be a timezone-aware UTC ISO 8601 date-time')
    normalized = value[:-1] + '+00:00' if value.endswith('Z') else value
    try:
        recorded = datetime.datetime.fromisoformat(normalized)
    except ValueError as exc:
        raise WorkflowError(
            'recorded_utc must be a timezone-aware UTC ISO 8601 date-time') from exc
    if (recorded.tzinfo is None
            or recorded.utcoffset() != datetime.timedelta(0)):
        raise WorkflowError(
            'recorded_utc must be a timezone-aware UTC ISO 8601 date-time')
    return recorded


def digest(root, name):
    return hashlib.sha256(inside(root, name).read_bytes()).hexdigest()


def write_text(root, name, value):
    # All production writes additionally pass the configured protected-root guard.
    from automation.host_paths import assert_writable_target
    p = assert_writable_target(inside(root, name))
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(value, encoding='utf-8')


def write_status(root, value):
    write_text(root, STATUS, json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def read_status(root):
    w = json.loads(text(root, STATUS))
    if w.get('schema') != 1:
        raise WorkflowError('unsupported workflow status schema')
    return w


def plan(root):
    p = metadata(text(root, PLAN), 're-plan')
    required = ('cycle_id', 'revision', 'status', 'type', 'global_milestone',
                'baseline_iteration', 'review_baseline', 'N', 'latest_review')
    if any(k not in p for k in required):
        raise WorkflowError('incomplete task plan metadata')
    for k in ('revision', 'baseline_iteration', 'review_baseline', 'N'):
        if type(p[k]) is not int:
            raise WorkflowError('plan ' + k + ' must be integer')
    if p['status'] != 'active' or not 1 <= p['N'] <= HARD_CYCLE_MAX or p['revision'] < 1:
        raise WorkflowError('plan inactive or revision/N outside bounds')
    if p['review_baseline'] < p['baseline_iteration']:
        raise WorkflowError('review baseline predates cycle baseline')
    return p


def accounting(source, cycle):
    header = metadata(source, 're-reports')
    if header['cycle_id'] != cycle:
        raise WorkflowError('active report cycle mismatch')
    starts, reports = entries(source, 're-start'), entries(source, 're-report')
    if source.count('<!-- /re-report -->') != len(reports):
        raise WorkflowError('incomplete report: recover before new work')
    for rows in (starts, reports):
        seen = set()
        for r in rows:
            n = r.get('iteration')
            if (r.get('cycle_id') != cycle or type(n) is not int or n in seen
                    or r.get('iteration_id') != 'Iteration' + str(n)):
                raise WorkflowError('duplicate/mismatched iteration accounting')
            seen.add(n)
    return header, starts, reports


def status(root):
    w = read_status(root)
    if w.get('review'):
        return {'decision': 'review_pending', 'review': w['review'], 'reporting': w.get('reporting')}
    p = plan(root)
    if w['active_cycle'] != p['cycle_id']:
        raise WorkflowError('plan transition not activated')
    header, starts, reports = accounting(text(root, REPORTS), p['cycle_id'])
    if header['review_baseline'] != p['review_baseline']:
        raise WorkflowError('report/review baseline mismatch')
    m = re.search(r'^Iteration: (\d+)\s*$', text(root, STATE), re.M)
    if not m:
        raise WorkflowError('factual STATE iteration missing')
    high = int(m[1]); base = p['review_baseline']
    started = {r['iteration'] for r in starts}; finished = {r['iteration'] for r in reports}
    known = started | finished
    settled = {n for n in known if n <= base}
    if not settled <= finished:
        raise WorkflowError('reviewed interval has unfinished starts')
    missing = sorted(set(range(base + 1, high + 1)) - known)
    unfinished = sorted(started - finished)
    interval = sorted(n for n in known if n > base)
    result = {'cycle_id': p['cycle_id'], 'revision': p['revision'], 'N': p['N'],
              'review_baseline': base, 'cycle_hard_max': HARD_CYCLE_MAX,
              'counted_iterations': len(known), 'iteration_ids': sorted(known),
              'starts_since_review': len(interval), 'remaining_in_cycle': HARD_CYCLE_MAX - len(known),
              'unreported_highwater': missing, 'unfinished': unfinished,
              'reporting': w.get('reporting')}
    if missing:
        result['decision'] = 'reconcile_accounting'
    elif unfinished:
        result['decision'] = 'recover_interrupted_iteration'
    elif known and max(known) > high:
        result['decision'] = 'update_factual_state'
    elif len(known) >= HARD_CYCLE_MAX:
        result['decision'] = 'cycle_hard_max_reached'
    elif len(interval) >= p['N']:
        result['decision'] = 'review_due'
    else:
        result['decision'] = 'execute_reporting_pending' if w.get('reporting') else 'execute'
    result['next_iteration'] = max([high, base, *known]) + 1
    return result


def begin(root, iteration, *, primary=None):
    s = status(root)
    if iteration in s.get('unfinished', []):
        return {'decision': 'already_started', 'iteration': iteration,
                'instruction': 'Recover accounting/cleanup; this does not authorize more RE under the old ID.'}
    if s['decision'] != 'execute':
        raise WorkflowError('cannot begin: ' + s['decision'])
    if iteration != s['next_iteration']:
        raise WorkflowError('iteration must be next unused factual/accounting ID')
    row = {'iteration': iteration, 'iteration_id': 'Iteration' + str(iteration),
           'cycle_id': s['cycle_id'], 'started_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
    if primary is not None:
        from tools.omp_loop import reserve_begin
        reserve_begin(primary, iteration)
    write_text(root, REPORTS, text(root, REPORTS) + '\n<!-- re-start ' + json.dumps(row) + ' -->\n')
    return {'decision': 'start_recorded', **row}


def finish(root, iteration, outcome, body_path):
    p = plan(root); source = text(root, REPORTS)
    _, starts, reports = accounting(source, p['cycle_id'])
    body = text(root, body_path).strip()
    if not body or '<!-- re-' in body or '<!-- /re-' in body:
        raise WorkflowError('report body empty or contains reserved markers')
    sha = hashlib.sha256(body.encode('utf-8')).hexdigest()
    prior = [r for r in reports if r['iteration'] == iteration]
    if prior:
        if prior[0]['body_sha256'] == sha and prior[0]['outcome'] == outcome:
            return {'decision': 'already_reported', 'iteration': iteration}
        raise WorkflowError('different final report already exists; retain original and correct explicitly')
    if not any(r['iteration'] == iteration for r in starts):
        raise WorkflowError('missing start; reconcile from STATE/evidence before finishing')
    if outcome not in ('completed', 'partial', 'failed', 'research-only', 'interrupted'):
        raise WorkflowError('invalid iteration outcome')
    row = {'iteration': iteration, 'iteration_id': 'Iteration' + str(iteration),
           'cycle_id': p['cycle_id'], 'outcome': outcome, 'body_sha256': sha}
    write_text(root, REPORTS, source + '\n<!-- re-report ' + json.dumps(row) + ' -->\n' + body + '\n<!-- /re-report -->\n')
    return {'decision': 'report_recorded', 'words': len(body.split()), **row}


def request_review(root, reason):
    if not reason.strip():
        raise WorkflowError('specific review reason required')
    w = read_status(root)
    if w.get('review'):
        return {'decision': 'already_pending', 'review': w['review']}
    w['review'] = {'status': 'pending', 'cycle_id': w['active_cycle'], 'reason': reason, 'agent_id': None}
    write_status(root, w)
    return {'decision': 'review_pending', 'review': w['review']}


def verify_transition(root, receipt_path):
    r = json.loads(text(root, receipt_path))
    if r.get('schema') != 1 or r.get('status') != 'ready':
        raise WorkflowError('transition not ready; preserve reports and resume review')
    p = plan(root)
    if p['cycle_id'] != r['next_cycle'] or p['latest_review'] != r['review_path']:
        raise WorkflowError('receipt/plan review or cycle mismatch')
    high = re.search(r'^Iteration: (\d+)\s*$', text(root, STATE), re.M)
    if not high or p['review_baseline'] != int(high[1]):
        raise WorkflowError('new review baseline must match factual STATE high-water')
    for name, field in ((PLAN, 'next_plan_sha256'), ('AUTONOMOUS_RE_GLOBAL_PLAN.md', 'global_plan_sha256'),
                        ('AUTONOMOUS_RE_USER_ACTIONS.md', 'user_actions_sha256'),
                        (REPORTS, 'reports_sha256'), (r['review_path'], 'review_sha256')):
        if digest(root, name) != r[field]:
            raise WorkflowError('transition hash mismatch: ' + name)
    _, starts, reports = accounting(text(root, REPORTS), r['next_cycle'])
    if starts or reports:
        raise WorkflowError('new reports were not safely initialized empty')
    if metadata(text(root, REPORTS), 're-reports')['review_baseline'] != p['review_baseline']:
        raise WorkflowError('new report baseline mismatch')
    archives = r['archives']
    for a in archives:
        if digest(root, a['path']) != a['sha256']:
            raise WorkflowError('archive missing/changed: ' + a['path'])
    if r['closed_cycle'] is not None:
        kinds = {a['kind']: a['path'] for a in archives}
        if set(kinds) != {'task_plan', 'reports', 'closure'} or len(archives) != 3:
            raise WorkflowError('closed cycle needs final plan, reports and closure archives before reset')
        old = metadata(text(root, kinds['task_plan']), 're-plan')
        if old['cycle_id'] != r['closed_cycle'] or kinds['closure'] != r['closure_path']:
            raise WorkflowError('closed-cycle archive mismatch')
        old_header, old_starts, old_reports = accounting(text(root, kinds['reports']), r['closed_cycle'])
        if old_header['review_baseline'] != old['review_baseline']:
            raise WorkflowError('archived report baseline disagrees with final plan')
        if {x['iteration'] for x in old_starts} != {x['iteration'] for x in old_reports}:
            raise WorkflowError('interrupted accounting must be recovered before closure')
        closure = json.loads(text(root, r['closure_path']))
        if (closure.get('cycle_id') != r['closed_cycle'] or closure.get('final_revision') != old['revision']
                or closure.get('status') not in ('completed', 'partial', 'blocked', 'superseded') or not closure.get('outcome')):
            raise WorkflowError('invalid closed-cycle outcome/revision')
        ids = sorted(x['iteration'] for x in old_reports)
        if closure.get('iteration_range') != ([ids[0], ids[-1]] if ids else None):
            raise WorkflowError('closed-cycle range disagrees with archived reports')
    elif archives or r['closure_path'] is not None:
        raise WorkflowError('bootstrap must not fabricate a closed cycle')
    return r


def verify_revision(root, receipt_path):
    """Verify an in-cycle plan revision that keeps the cycle open and re-arms work.

    This is the legal continuation path after a completed review whose decision is
    to extend the interval budget or revise the approach inside the same cycle. It
    never resets accounting, never closes the cycle and never creates reporting.
    """
    r = json.loads(text(root, receipt_path))
    if r.get('schema') != 1 or r.get('status') != 'ready':
        raise WorkflowError('revision not ready; preserve reports and resume review')
    if r.get('kind') != 'in_cycle_plan_revision':
        raise WorkflowError('revision receipt kind must be in_cycle_plan_revision')
    if r.get('closed_cycle') is not None or r.get('cycle_remains_open') is not True:
        raise WorkflowError('in-cycle revision must keep the cycle open; use verify-transition for a closure')
    if r.get('decision') not in REVISION_DECISIONS:
        raise WorkflowError('revision decision must be one of ' + ', '.join(REVISION_DECISIONS))
    p = plan(root)
    if p['cycle_id'] != r['next_cycle'] or r.get('cycle_id', r['next_cycle']) != r['next_cycle']:
        raise WorkflowError('revision receipt cycle does not match the active plan')
    if r.get('review_budget') != p['N']:
        raise WorkflowError('revision receipt budget disagrees with the plan N')
    high = re.search(r'^Iteration: (\d+)\s*$', text(root, STATE), re.M)
    if not high:
        raise WorkflowError('factual STATE iteration missing')
    if p['review_baseline'] != int(high[1]) or r.get('review_baseline') != p['review_baseline']:
        raise WorkflowError('revision review baseline must equal the factual STATE high-water')
    if p['latest_review'] != r['review_path']:
        raise WorkflowError('plan latest_review disagrees with the revision review')
    for name, field in ((PLAN, 'next_plan_sha256'), ('AUTONOMOUS_RE_GLOBAL_PLAN.md', 'global_plan_sha256'),
                        ('AUTONOMOUS_RE_USER_ACTIONS.md', 'user_actions_sha256'),
                        (REPORTS, 'reports_sha256'), (r['review_path'], 'review_sha256')):
        if digest(root, name) != r[field]:
            raise WorkflowError('revision hash mismatch: ' + name)
    if r.get('disposition_path') and digest(root, r['disposition_path']) != r.get('disposition_sha256'):
        raise WorkflowError('revision disposition hash mismatch')
    archives = r.get('archives') or []
    kinds = {}
    for a in archives:
        if digest(root, a['path']) != a['sha256']:
            raise WorkflowError('revision archive missing/changed: ' + a['path'])
        kinds[a['kind']] = a['path']
    if 'task_plan' not in kinds or 'reports' not in kinds:
        raise WorkflowError('a revision must archive the superseded plan and the pre-revision reports')
    old = metadata(text(root, kinds['task_plan']), 're-plan')
    if old['cycle_id'] != p['cycle_id'] or old['revision'] + 1 != p['revision']:
        raise WorkflowError('archived plan must be the immediately superseded same-cycle revision')
    if kinds.get('closure') and json.loads(text(root, kinds['closure'])).get('cycle_closed') is not False:
        raise WorkflowError('revision closure must declare cycle_closed:false')
    header, starts, reports = accounting(text(root, REPORTS), p['cycle_id'])
    if header['review_baseline'] != p['review_baseline']:
        raise WorkflowError('report/plan review baseline mismatch')
    if {x['iteration'] for x in starts} != {x['iteration'] for x in reports}:
        raise WorkflowError('unfinished accounting must be recovered before a revision')
    ids = sorted(x['iteration'] for x in reports)
    if r.get('preserved_iterations') != ids:
        raise WorkflowError('revision must preserve every prior start/report')
    if len(ids) >= HARD_CYCLE_MAX:
        raise WorkflowError('cycle hard maximum reached: close the cycle and choose a new task')
    if any(n > p['review_baseline'] for n in ids):
        raise WorkflowError('review baseline must cover every counted start')
    _, old_starts, old_reports = accounting(text(root, kinds['reports']), p['cycle_id'])
    if sorted(x['iteration'] for x in old_reports) != ids or sorted(x['iteration'] for x in old_starts) != ids:
        raise WorkflowError('archived reports must preserve the same iteration accounting')
    return r


def revise(root, receipt_path):
    w = read_status(root)
    if (w.get('last_transition') or {}).get('receipt') == receipt_path:
        return {'decision': 'already_revised', 'active_cycle': w['active_cycle']}
    r = verify_revision(root, receipt_path)
    if w.get('reporting'):
        raise WorkflowError('acknowledge prior pending results before another strategic revision')
    p = plan(root)
    pending = w.get('review')
    if pending and pending.get('cycle_id') != w['active_cycle']:
        raise WorkflowError('wrong pending review for revision')
    w['review'] = None
    w['last_transition'] = {'id': r['transition_id'], 'receipt': receipt_path,
                            'kind': 'in_cycle_plan_revision', 'cycle_remains_open': True}
    w['last_review'] = {'cycle_id': w['active_cycle'], 'revision': p['revision'] - 1,
                        'review_path': r['review_path'], 'receipt': receipt_path,
                        'disposition': r.get('disposition_path'), 'status': 'resolved',
                        'resolved_by': 'default', 'agent_id': (pending or {}).get('agent_id'),
                        'decision': r['decision'],
                        'authorized': {'revision': p['revision'], 'review_budget': p['N'],
                                       'review_baseline': p['review_baseline'],
                                       'cycle_hard_max': HARD_CYCLE_MAX,
                                       'starts_preserved': r['preserved_iterations']}}
    write_status(root, w)
    return {'decision': 'revision_activated', 'cycle_id': p['cycle_id'], 'revision': p['revision'],
            'review_budget': p['N'], 'review_baseline': p['review_baseline'],
            'next_iteration': status(root)['next_iteration']}


def activate(root, receipt_path):
    w = read_status(root)
    if (w.get('last_transition') or {}).get('receipt') == receipt_path:
        return {'decision': 'already_activated', 'active_cycle': w['active_cycle']}
    r = verify_transition(root, receipt_path)
    if w.get('reporting'):
        raise WorkflowError('acknowledge prior pending results before another strategic transition')
    if not w.get('review'):
        raise WorkflowError('activation requires a pending review')
    expected = r['closed_cycle'] or r['transition_id']
    if w['review']['cycle_id'] != expected:
        raise WorkflowError('wrong pending review for receipt')
    # Administrative handoffs may explicitly declare that no Russian report is
    # owed (zero starts, no outcome). Honor that disposition instead of queuing
    # a fabricated cycle_result. Older receipts omit the field and retain the
    # historical reporter-required behavior.
    if r.get('reporter_required', True):
        reporting = {'status': 'pending', 'cycle_id': expected,
                     'kind': 'cycle_result' if r['closed_cycle'] else 'bootstrap_status',
                     'agent_id': None, 'input_receipt': receipt_path,
                     'recorded_utc_required': True}
        decision = 'activated_reporting_pending'
    else:
        reporting = None
        decision = 'activated'
    w.update(active_cycle=r['next_cycle'], review=None,
             last_transition={'id': r['transition_id'], 'receipt': receipt_path},
             reporting=reporting)
    write_status(root, w)
    return {'decision': decision, 'active_cycle': w['active_cycle'], 'reporting': w['reporting']}


def reported(root, cycle):
    w = read_status(root); pending = w.get('reporting')
    source = text(root, RESULTS)
    blocks = re.findall(r'<!-- re-result (\{[^\n]*\}) -->\s*(.*?)\s*<!-- /re-result -->', source, re.S)
    matches = [(json.loads(m), b) for m, b in blocks if json.loads(m).get('cycle_id') == cycle]
    all_matches = [r for r in entries(source, 're-result') if r.get('cycle_id') == cycle]
    if (len(matches) != 1 or len(all_matches) != 1 or not matches[0][1].strip()
            or '<!-- re-result ' in matches[0][1]):
        raise WorkflowError('missing, incomplete or duplicate result: retain pending marker')
    if 'recorded_utc' in matches[0][0]:
        validate_recorded_utc(matches[0][0]['recorded_utc'])
    if not pending:
        return {'decision': 'already_acknowledged', 'cycle_id': cycle}
    if pending.get('last_attempt', {}).get('status') == 'execution_completed_content_incomplete':
        raise WorkflowError('report content failed independent verification; retain pending marker until authorized recovery')
    if pending['cycle_id'] != cycle or matches[0][0]['kind'] != pending['kind']:
        raise WorkflowError('reporter entry does not match pending source cycle/kind')
    # Older pending records lack this flag; their timestamp-less markers remain valid.
    if pending.get('recorded_utc_required') and 'recorded_utc' not in matches[0][0]:
        raise WorkflowError('new result requires recorded_utc; retain pending marker')
    w['reporting'] = None
    write_status(root, w)
    return {'decision': 'report_acknowledged', 'cycle_id': cycle}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('status')
    b = commands.add_parser('begin'); b.add_argument('--iteration', type=int, required=True)
    f = commands.add_parser('finish'); f.add_argument('--iteration', type=int, required=True)
    f.add_argument('--outcome', required=True); f.add_argument('--body', required=True)
    q = commands.add_parser('request-review'); q.add_argument('--reason', required=True)
    for command in ('verify-transition', 'verify-revision', 'activate', 'revise'):
        a = commands.add_parser(command); a.add_argument('--receipt', required=True)
    a = commands.add_parser('reported'); a.add_argument('--cycle', required=True)
    args = parser.parse_args()
    from automation.host_paths import resolve_host_path
    root = resolve_host_path('project_root')
    try:
        if args.command == 'status': result = status(root)
        elif args.command == 'begin':
            from tools.omp_loop import primary_turn
            result = begin(root, args.iteration, primary=primary_turn(root))
        elif args.command == 'finish': result = finish(root, args.iteration, args.outcome, args.body)
        elif args.command == 'request-review': result = request_review(root, args.reason)
        elif args.command == 'verify-transition':
            r = verify_transition(root, args.receipt)
            result = {'decision': 'transition_verified', 'transition_id': r['transition_id'], 'next_cycle': r['next_cycle']}
        elif args.command == 'verify-revision':
            r = verify_revision(root, args.receipt)
            result = {'decision': 'revision_verified', 'transition_id': r['transition_id'],
                      'cycle_id': r['next_cycle'], 'review_budget': r['review_budget'],
                      'review_baseline': r['review_baseline'],
                      'preserved_iterations': r['preserved_iterations']}
        elif args.command == 'activate': result = activate(root, args.receipt)
        elif args.command == 'revise': result = revise(root, args.receipt)
        else: result = reported(root, args.cycle)
    except (WorkflowError, RuntimeError, KeyError, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({'decision': 'blocked', 'error': str(exc)}))
        raise SystemExit(1)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    main()
