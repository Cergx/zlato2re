"""Cycle budget and recoverable transitions; isolated project-local fixtures only."""
from pathlib import Path
import hashlib
import json
import re
import sys
import tempfile
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from automation.host_paths import assert_writable_target, resolve_host_path
from tools import re_workflow as w
from tools.omp_loop import Primary


class TestCycleWorkflow(unittest.TestCase):
    def setUp(self):
        base = assert_writable_target(resolve_host_path('project_root') / 'runs')
        self.temp = tempfile.TemporaryDirectory(prefix='workflow-tests-', dir=base)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.put(w.STATE, 'Iteration: 946\nCurrent NEXT: fixture only\n')
        self.set_plan('C1', 946, 5)
        self.put(w.REPORTS, self.header('C1', 946))
        self.put(w.STATUS, json.dumps({'schema': 1, 'active_cycle': 'C1', 'review': None,
                                      'reporting': None, 'last_transition': None}))
        for p in ('AUTONOMOUS_RE_GLOBAL_PLAN.md', 'AUTONOMOUS_RE_USER_ACTIONS.md', 'AUTONOMOUS_RE_LOOP.md'):
            self.put(p, 'Fixture: not a real plan or RE outcome.\n')
        self.put('body.md', 'Intended: fixture. Actual: interrupted sample. No port gameplay. '
                 'Evidence: fixture only. Verification: accounting assertions. Next: fixture. '
                 'Usage/time: unavailable.\n')

    def put(self, p, value):
        f = assert_writable_target(self.root / p); f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(value, encoding='utf-8')

    def get(self, p):
        return (self.root / p).read_text(encoding='utf-8')

    def header(self, cycle, baseline):
        return '<!-- re-reports ' + json.dumps({'cycle_id': cycle, 'review_baseline': baseline}) + ' -->\n'

    def set_plan(self, cycle, baseline, n, review='reviews/review-C1.md', revision=1):
        self.put(w.PLAN, '<!-- re-plan ' + json.dumps({'cycle_id': cycle, 'revision': revision,
                 'status': 'active', 'type': 'investigation', 'global_milestone': 'G1',
                 'baseline_iteration': baseline, 'review_baseline': baseline, 'N': n,
                 'latest_review': review}) + ' -->\nFixture target/acceptance.\n')

    def complete(self, n, outcome='completed'):
        w.begin(self.root, n)
        self.put(w.STATE, 'Iteration: %d\nCurrent NEXT: fixture only\n' % n)
        w.finish(self.root, n, outcome, 'body.md')

    def test_only_a_native_response_boundary_unlocks_next_start(self):
        transcript = self.root / 'native-omp-session.jsonl'
        primary = Primary('session', transcript, self.root / 'markers')
        def append(**row):
            with transcript.open('a', encoding='utf-8') as stream:
                stream.write(json.dumps(row) + '\n')
        append(type='session', id='session')
        with self.assertRaisesRegex(RuntimeError, 'Invalid native session'):
            w.begin(self.root, 947, primary=primary._replace(session_id='wrong'))
        w.begin(self.root, 947, primary=primary)
        self.put(w.STATE, 'Iteration: 947\nCurrent NEXT: fixture only\n')
        w.finish(self.root, 947, 'completed', 'body.md')
        before = w.status(self.root)
        for reason in ('toolUse', 'error', 'aborted'):
            append(type='message', id='a1', message=dict(role='assistant', stopReason=reason))
            with self.assertRaisesRegex(RuntimeError, 'One start'):
                w.begin(self.root, 948, primary=primary)
            self.assertEqual(w.status(self.root), before)
        append(type='message', id='b2', message=dict(role='assistant', stopReason='stop'))
        self.assertEqual(w.begin(self.root, 948, primary=primary)['decision'], 'start_recorded')
        self.assertEqual(w.begin(self.root, 948, primary=primary)['decision'], 'already_started')

    def test_budget_counts_failures_research_and_interrupted_iterations(self):
        for n, outcome in zip(range(947, 952), ('failed', 'research-only', 'interrupted', 'partial', 'completed')):
            self.complete(n, outcome)
        self.assertEqual(w.status(self.root)['counted_iterations'], 5)
        self.assertEqual(w.status(self.root)['decision'], 'review_due')
        with self.assertRaises(w.WorkflowError): w.begin(self.root, 952)

    def test_started_interruption_counts_and_start_retry_cannot_authorize_more_work(self):
        w.begin(self.root, 947)
        before = self.get(w.REPORTS)
        self.assertEqual(w.begin(self.root, 947)['decision'], 'already_started')
        self.assertEqual(self.get(w.REPORTS), before)
        self.assertEqual(w.status(self.root)['counted_iterations'], 1)
        with self.assertRaises(w.WorkflowError): w.begin(self.root, 948)
        self.put(w.STATE, 'Iteration: 947\n')
        w.finish(self.root, 947, 'interrupted', 'body.md')
        self.assertEqual(w.status(self.root)['decision'], 'execute')

    def test_final_report_is_idempotent_but_conflicting_retry_is_rejected(self):
        self.complete(947, 'failed'); before = self.get(w.REPORTS)
        self.assertEqual(w.finish(self.root, 947, 'failed', 'body.md')['decision'], 'already_reported')
        self.assertEqual(self.get(w.REPORTS), before)
        self.put('body.md', 'A different claim. Usage/time unavailable.')
        with self.assertRaises(w.WorkflowError): w.finish(self.root, 947, 'completed', 'body.md')
        self.assertEqual(self.get(w.REPORTS), before)

    def test_early_review_holds_execution_and_duplicate_request_preserves_owner(self):
        w.request_review(self.root, 'two materially equivalent attempts failed')
        state = w.read_status(self.root); state['review']['agent_id'] = 'ExistingReviewer'
        w.write_status(self.root, state)
        result = w.request_review(self.root, 'another reason')
        self.assertEqual(result['review']['agent_id'], 'ExistingReviewer')
        with self.assertRaises(w.WorkflowError): w.begin(self.root, 947)

    def test_lost_start_or_report_cannot_evade_budget_by_renaming_preparation(self):
        self.put(w.STATE, 'Iteration: 948\n')
        result = w.status(self.root)
        self.assertEqual(result['decision'], 'reconcile_accounting')
        self.assertEqual(result['unreported_highwater'], [947, 948])
        with self.assertRaises(w.WorkflowError): w.begin(self.root, 949)

    def test_invalid_budget_and_duplicate_report_block_new_work(self):
        for n in (0, 11):
            self.set_plan('C1', 946, n)
            with self.assertRaises(w.WorkflowError): w.status(self.root)
        self.set_plan('C1', 946, 5); self.complete(947)
        source = self.get(w.REPORTS)
        self.put(w.REPORTS, source + source[source.index('<!-- re-report '):])
        with self.assertRaises(w.WorkflowError): w.status(self.root)

    def transition(self):
        self.complete(947, 'research-only')
        old_plan, old_reports = self.get(w.PLAN), self.get(w.REPORTS)
        w.request_review(self.root, 'bounded outcome reached')
        self.put('reviews/archive/C1/task-plan-r1.md', old_plan)
        self.put('reviews/archive/C1/iteration-reports.md', old_reports)
        self.put('reviews/archive/C1/closure.json', json.dumps({'cycle_id': 'C1',
                 'final_revision': 1, 'status': 'partial', 'outcome': 'Fixture observation, no port gameplay',
                 'iteration_range': [947, 947]}))
        self.put('reviews/review-C1.md', 'Fixture review; no real RE happened.\n')
        self.set_plan('C2', 947, 2)
        self.put(w.REPORTS, self.header('C2', 947))
        archives = [{'kind': kind, 'path': path, 'sha256': w.digest(self.root, path)} for kind, path in (
            ('task_plan', 'reviews/archive/C1/task-plan-r1.md'),
            ('reports', 'reviews/archive/C1/iteration-reports.md'),
            ('closure', 'reviews/archive/C1/closure.json'))]
        r = {'schema': 1, 'status': 'ready', 'transition_id': 'C1', 'closed_cycle': 'C1',
             'next_cycle': 'C2', 'review_path': 'reviews/review-C1.md',
             'review_sha256': w.digest(self.root, 'reviews/review-C1.md'),
             'next_plan_sha256': w.digest(self.root, w.PLAN),
             'global_plan_sha256': w.digest(self.root, 'AUTONOMOUS_RE_GLOBAL_PLAN.md'),
             'user_actions_sha256': w.digest(self.root, 'AUTONOMOUS_RE_USER_ACTIONS.md'),
             'reports_sha256': w.digest(self.root, w.REPORTS),
             'closure_path': 'reviews/archive/C1/closure.json', 'archives': archives}
        self.put('receipt.json', json.dumps(r))
        return r

    def test_missing_archive_prevents_activation_without_clearing_pending_review(self):
        self.transition(); before = self.get(w.STATUS); reports = self.get(w.REPORTS)
        (self.root / 'reviews/archive/C1/iteration-reports.md').unlink()
        with self.assertRaises((w.WorkflowError, OSError)): w.activate(self.root, 'receipt.json')
        self.assertEqual(self.get(w.STATUS), before)
        self.assertEqual(self.get(w.REPORTS), reports)

    def test_interrupted_review_and_completed_activation_are_recoverable(self):
        r = self.transition(); r['status'] = 'preparing'; self.put('receipt.json', json.dumps(r))
        self.assertEqual(w.status(self.root)['decision'], 'review_pending')
        with self.assertRaises(w.WorkflowError): w.activate(self.root, 'receipt.json')
        r['status'] = 'ready'; self.put('receipt.json', json.dumps(r))
        self.assertEqual(w.activate(self.root, 'receipt.json')['active_cycle'], 'C2')
        self.assertEqual(w.status(self.root)['decision'], 'execute_reporting_pending')
        self.assertEqual(w.activate(self.root, 'receipt.json')['decision'], 'already_activated')
        self.assertIsNotNone(w.read_status(self.root)['reporting'])

    def test_administrative_no_reporter_receipt_activates_without_pending_result(self):
        r = self.transition()
        r['reporter_required'] = False
        self.put('receipt.json', json.dumps(r))
        self.assertEqual(w.activate(self.root, 'receipt.json')['decision'], 'activated')
        self.assertIsNone(w.read_status(self.root)['reporting'])
        self.assertEqual(w.status(self.root)['decision'], 'execute')
        self.assertEqual(w.begin(self.root, 948)['decision'], 'start_recorded')

    def test_incomplete_reporting_is_retained_and_ack_retry_does_not_reopen_it(self):
        self.transition(); w.activate(self.root, 'receipt.json')
        # A pending record created before timestamp enforcement has no requirement flag.
        legacy_status = w.read_status(self.root)
        legacy_status['reporting'].pop('recorded_utc_required')
        w.write_status(self.root, legacy_status)
        prefix = '<!-- re-result {"kind":"cycle_result","cycle_id":"C1"} -->\n'
        self.put(w.RESULTS, prefix + 'Незавершённая запись.')
        with self.assertRaises(w.WorkflowError): w.reported(self.root, 'C1')
        self.assertIsNotNone(w.read_status(self.root)['reporting'])
        reports_before = self.get(w.REPORTS)
        with self.assertRaisesRegex(w.WorkflowError, 'execute_reporting_pending'):
            w.begin(self.root, 948)
        self.assertEqual(self.get(w.REPORTS), reports_before)
        self.put(w.RESULTS, prefix + 'Результат учебной фикстуры, не игровое исследование.\n<!-- /re-result -->\n')
        self.assertEqual(w.reported(self.root, 'C1')['decision'], 'report_acknowledged')
        self.assertNotIn('"recorded_utc"', self.get(w.RESULTS))
        self.assertEqual(w.reported(self.root, 'C1')['decision'], 'already_acknowledged')
        self.assertEqual(w.activate(self.root, 'receipt.json')['decision'], 'already_activated')
        self.assertIsNone(w.read_status(self.root)['reporting'])
        self.assertEqual(w.begin(self.root, 948)['decision'], 'start_recorded')

    def test_content_rejection_blocks_ack_even_for_complete_valid_block(self):
        self.transition(); w.activate(self.root, 'receipt.json')
        status = w.read_status(self.root)
        status['reporting']['last_attempt'] = {
            'status': 'execution_completed_content_incomplete',
            'reason': 'independent content verification failed',
        }
        w.write_status(self.root, status)
        source = ('<!-- re-result {"kind":"cycle_result","cycle_id":"C1",'
                  '"recorded_utc":"2025-01-02T03:04:05Z"} -->\n'
                  'Incomplete result.\n<!-- /re-result -->\n')
        self.put(w.RESULTS, source)
        before = self.get(w.STATUS)
        with self.assertRaisesRegex(w.WorkflowError, 'content failed'):
            w.reported(self.root, 'C1')
        self.assertEqual(self.get(w.STATUS), before)
        self.assertEqual(self.get(w.RESULTS), source)
        with self.assertRaisesRegex(w.WorkflowError, 'execute_reporting_pending'):
            w.begin(self.root, 948)

    def test_new_reporting_requires_recorded_utc(self):
        self.transition(); w.activate(self.root, 'receipt.json')
        pending = w.read_status(self.root)['reporting']
        self.assertTrue(pending['recorded_utc_required'])
        metadata = {'kind': 'cycle_result', 'cycle_id': 'C1'}
        source = ('<!-- re-result ' + json.dumps(metadata, separators=(',', ':'))
                  + ' -->\nРезультат учебной фикстуры.\n<!-- /re-result -->\n')
        self.put(w.RESULTS, source)
        with self.assertRaisesRegex(w.WorkflowError, 'requires recorded_utc'):
            w.reported(self.root, 'C1')
        self.assertEqual(self.get(w.RESULTS), source)
        self.assertIsNotNone(w.read_status(self.root)['reporting'])

    def test_recorded_utc_is_accepted_and_preserved_on_ack_retry(self):
        self.transition(); w.activate(self.root, 'receipt.json')
        self.assertEqual(
            w.validate_recorded_utc('2025-01-02T03:04:05Z').utcoffset().total_seconds(),
            0)
        recorded_utc = '2025-01-02T03:04:05.678901+00:00'
        metadata = {'kind': 'cycle_result', 'cycle_id': 'C1',
                    'recorded_utc': recorded_utc}
        source = ('<!-- re-result ' + json.dumps(metadata, separators=(',', ':'))
                  + ' -->\nРезультат учебной фикстуры.\n<!-- /re-result -->\n')
        self.put(w.RESULTS, source)
        self.assertEqual(w.reported(self.root, 'C1')['decision'], 'report_acknowledged')
        self.assertEqual(self.get(w.RESULTS), source)
        self.assertEqual(w.reported(self.root, 'C1')['decision'], 'already_acknowledged')
        self.assertEqual(self.get(w.RESULTS), source)
        self.assertEqual(json.loads(re.search(
            r'<!-- re-result (\{[^\n]*\}) -->', self.get(w.RESULTS)).group(1))[
                'recorded_utc'], recorded_utc)

    def test_invalid_recorded_utc_keeps_reporting_pending(self):
        self.transition(); w.activate(self.root, 'receipt.json')
        invalid_values = (
            '2026-02-30T12:00:00+00:00',
            '2026-10-23T21:00:00',
            '2026-10-23T21:00:00+02:00',
            'not-a-timestamp',
            123,
        )
        for value in invalid_values:
            with self.subTest(recorded_utc=value):
                metadata = {'kind': 'cycle_result', 'cycle_id': 'C1',
                            'recorded_utc': value}
                source = ('<!-- re-result '
                          + json.dumps(metadata, separators=(',', ':'))
                          + ' -->\nРезультат учебной фикстуры.\n'
                          + '<!-- /re-result -->\n')
                self.put(w.RESULTS, source)
                with self.assertRaisesRegex(w.WorkflowError, 'recorded_utc'):
                    w.reported(self.root, 'C1')
                self.assertEqual(self.get(w.RESULTS), source)
                self.assertIsNotNone(w.read_status(self.root)['reporting'])


    def test_default_accounting_does_not_rewrite_owner_plans_or_russian_results(self):
        self.put(w.RESULTS, 'Existing reporter-owned result.\n')
        owned = [w.PLAN, w.RESULTS, 'AUTONOMOUS_RE_GLOBAL_PLAN.md',
                 'AUTONOMOUS_RE_USER_ACTIONS.md', 'AUTONOMOUS_RE_LOOP.md']
        before = {p: self.get(p) for p in owned}
        self.complete(947, 'failed'); w.request_review(self.root, 'precise blocker invalidates route')
        self.assertEqual({p: self.get(p) for p in owned}, before)


    def revision(self, high, new_n=2, decision='extend_budget', cycle='C1'):
        """Archive the superseded plan/pre-revision reports and write a ready in-cycle receipt."""
        old_plan, old_reports = self.get(w.PLAN), self.get(w.REPORTS)
        self.put('reviews/archive/C1/task-plan-r1.md', old_plan)
        self.put('reviews/archive/C1/iteration-reports-pre-r2.md', old_reports)
        self.put('reviews/review-C1.md', 'Fixture review of the first interval.\n')
        self.set_plan(cycle, high, new_n, review='reviews/review-C1.md', revision=2)
        preserved = sorted(json.loads(m)['iteration']
                           for m in re.findall(r'<!-- re-report (\{[^\n]*\}) -->', old_reports))
        self.put(w.REPORTS, self.header(cycle, high) + old_reports.split(' -->\n', 1)[1])
        archives = [{'kind': kind, 'path': path, 'sha256': w.digest(self.root, path)} for kind, path in (
            ('task_plan', 'reviews/archive/C1/task-plan-r1.md'),
            ('reports', 'reviews/archive/C1/iteration-reports-pre-r2.md'))]
        r = {'schema': 1, 'status': 'ready', 'kind': 'in_cycle_plan_revision',
             'transition_id': 'C1-r1-to-r2', 'cycle_id': cycle, 'closed_cycle': None,
             'cycle_remains_open': True, 'next_cycle': cycle, 'decision': decision,
             'review_budget': new_n, 'review_baseline': high, 'preserved_iterations': preserved,
             'review_path': 'reviews/review-C1.md',
             'review_sha256': w.digest(self.root, 'reviews/review-C1.md'),
             'next_plan_sha256': w.digest(self.root, w.PLAN),
             'global_plan_sha256': w.digest(self.root, 'AUTONOMOUS_RE_GLOBAL_PLAN.md'),
             'user_actions_sha256': w.digest(self.root, 'AUTONOMOUS_RE_USER_ACTIONS.md'),
             'reports_sha256': w.digest(self.root, w.REPORTS), 'archives': archives}
        self.put('revision.json', json.dumps(r))
        return r

    def test_review_interval_budget_reopens_work_after_a_strategist_decision(self):
        for n in range(947, 952):
            self.complete(n)
        spent = w.status(self.root)
        self.assertEqual(spent['decision'], 'review_due')
        self.assertEqual(spent['starts_since_review'], 5)
        with self.assertRaises(w.WorkflowError): w.begin(self.root, 952)
        self.revision(951, new_n=2)
        result = w.revise(self.root, 'revision.json')
        self.assertEqual(result['decision'], 'revision_activated')
        self.assertEqual(result['review_budget'], 2)
        self.assertEqual(result['next_iteration'], 952)
        reopened = w.status(self.root)
        self.assertEqual(reopened['decision'], 'execute')
        self.assertEqual(reopened['next_iteration'], 952)
        self.assertEqual(reopened['counted_iterations'], 5)
        self.assertEqual(reopened['starts_since_review'], 0)
        self.assertEqual(reopened['cycle_hard_max'], 10)
        self.assertEqual(reopened['remaining_in_cycle'], 5)
        state = w.read_status(self.root)
        self.assertIsNone(state['review'])
        self.assertEqual(state['last_review']['decision'], 'extend_budget')
        self.assertEqual(state['last_review']['authorized']['starts_preserved'], [947, 948, 949, 950, 951])
        self.assertEqual(state['last_transition']['kind'], 'in_cycle_plan_revision')
        self.assertEqual(w.revise(self.root, 'revision.json')['decision'], 'already_revised')
        self.complete(952)
        self.assertEqual(w.status(self.root)['decision'], 'execute')
        self.complete(953)
        after = w.status(self.root)
        self.assertEqual(after['decision'], 'review_due')
        self.assertEqual(after['counted_iterations'], 7)
        self.assertEqual(after['remaining_in_cycle'], 3)

    def test_pending_review_blocks_work_and_unready_revision_is_held(self):
        for n in range(947, 952):
            self.complete(n)
        w.request_review(self.root, 'interval spent; decide the continuation')
        self.assertEqual(w.status(self.root)['decision'], 'review_pending')
        with self.assertRaises(w.WorkflowError): w.begin(self.root, 952)
        r = self.revision(951, new_n=2)
        r['status'] = 'preparing'; self.put('revision.json', json.dumps(r))
        with self.assertRaises(w.WorkflowError): w.revise(self.root, 'revision.json')
        self.assertIsNotNone(w.read_status(self.root)['review'])
        self.put('revision.json', json.dumps(dict(r, status='ready')))
        self.assertEqual(w.revise(self.root, 'revision.json')['decision'], 'revision_activated')
        self.assertIsNone(w.read_status(self.root)['review'])
        self.assertEqual(w.status(self.root)['decision'], 'execute')

    def test_cycle_hard_max_requires_an_honest_close_not_another_extension(self):
        self.set_plan('C1', 946, 10)
        for n in range(947, 957):
            self.complete(n)
        reached = w.status(self.root)
        self.assertEqual(reached['decision'], 'cycle_hard_max_reached')
        self.assertEqual(reached['remaining_in_cycle'], 0)
        self.assertEqual(reached['counted_iterations'], 10)
        with self.assertRaises(w.WorkflowError): w.begin(self.root, 957)
        self.revision(956, new_n=2)
        with self.assertRaises(w.WorkflowError): w.revise(self.root, 'revision.json')

    def test_revision_cannot_drop_starts_or_reset_accounting(self):
        for n in range(947, 952):
            self.complete(n)
        w.request_review(self.root, 'interval spent')
        r = self.revision(951, new_n=2)
        source = self.get(w.REPORTS)
        self.put(w.REPORTS, self.header('C1', 951))
        with self.assertRaises(w.WorkflowError): w.revise(self.root, 'revision.json')
        self.put(w.REPORTS, source)
        self.put('revision.json', json.dumps(dict(r, preserved_iterations=[947, 948])))
        with self.assertRaises(w.WorkflowError): w.revise(self.root, 'revision.json')
        self.put('revision.json', json.dumps(dict(r, review_baseline=949)))
        with self.assertRaises(w.WorkflowError): w.revise(self.root, 'revision.json')
        self.assertEqual(w.status(self.root)['decision'], 'review_pending')
        self.assertIsNotNone(w.read_status(self.root)['review'])
        self.assertEqual(self.get(w.REPORTS), source)
        self.put('revision.json', json.dumps(r))
        self.assertEqual(w.revise(self.root, 'revision.json')['decision'], 'revision_activated')
        self.assertEqual(w.status(self.root)['counted_iterations'], 5)
        self.assertEqual(w.status(self.root)['decision'], 'execute')


if __name__ == '__main__':
    unittest.main()
