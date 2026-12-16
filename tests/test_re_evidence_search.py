"""Evidence search tool: matching rules, field paths, ordering, real controls."""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(_ROOT, 'tools'))
import re_evidence_search as search  # noqa: E402


def run_query(*argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        search.main(list(argv))
    return buf.getvalue()


def hit(path, ident, ctx=None):
    for h in search.search_file(Path(path), search.make_tests(search.tokens_of(ident)), 0,
                                ctx=ctx):
        yield h


class TestSyntheticMatching(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        docs = {
            'a.json': {'title': 'Илон тест', 'chain': {'res_name': 'M14_Ghost_Guard',
                                                       'status': 'PROVEN'},
                       'addr': '0x1401B504', 'keyed': {'0x5a8': 4}},
            'b.json': {'claim': 'FUN_1401b504 drains AP', 'status': 'REJECTED',
                       'correction': 'superseded by c'},
            'c.json': {'range': '1401b504..1401b583', 'text': 'функция 1401b504',
                       'bare': 'movl 5a8(%esi), %eax', 'trap': '14015a8f'},
        }
        for name, doc in docs.items():
            (self.dir / name).write_text(json.dumps(doc, ensure_ascii=False), encoding='utf-8')

    def tearDown(self):
        self.tmp.cleanup()

    def files_for(self, *query):
        out = run_query(*query, '--files', '--evidence', str(self.dir))
        return [Path(ln).name for ln in out.splitlines()[1:]]

    def test_every_address_spelling_matches_the_same_documents(self):
        base = self.files_for('0x1401b504')
        self.assertEqual(len(base), 3)
        for query in ('1401B504', 'FUN_1401b504', 'sub_1401b504', '1401b504..1401b583'):
            self.assertEqual(self.files_for(query), base, query)

    def test_cyrillic_is_case_and_composition_insensitive(self):
        self.assertEqual(self.files_for('Илон'), ['a.json'])
        self.assertEqual(self.files_for('ИЛОН'), ['a.json'])
        self.assertEqual(self.files_for('илон'), ['a.json'])

    def test_field_path_and_parent_status(self):
        hits = list(hit(self.dir / 'a.json', 'M14_Ghost_Guard'))
        self.assertEqual([h['path'] for h in hits], ['chain.res_name'])
        self.assertEqual(hits[0]['tags'], ['status=PROVEN'])

    def test_object_keys_are_matched_and_marked(self):
        hits = list(hit(self.dir / 'a.json', '0x5a8'))
        self.assertEqual([(h['path'], h['key']) for h in hits], [('keyed.0x5a8', True)])

    def test_short_offset_matches_bare_hex_with_word_boundary(self):
        hits = [h for h in hit(self.dir / 'c.json', '+0x5a8')]
        self.assertEqual([h['path'] for h in hits], ['bare'])
        # '14015a8f' contains 5a8 but adjacent to hex digits: the offset form
        # must not match it (a bare text token still does - documented limit).
        self.assertNotIn('trap', [h['path'] for h in hits])

    def test_tokens_are_anded_by_default_and_ored_with_any(self):
        # AND is inside one leaf: the title carries both words.
        self.assertEqual(self.files_for('Илон', 'тест'), ['a.json'])
        self.assertEqual(self.files_for('Илон', 'M14_Ghost_Guard'), [])
        self.assertEqual(self.files_for('Илон', 'M14_Ghost_Guard', '--any'),
                         ['a.json'])

    def test_retraction_is_tagged_and_never_resolved(self):
        out = run_query('FUN_1401b504', '--evidence', str(self.dir))
        self.assertIn('b.json', out)
        self.assertIn('status=REJECTED', out)

    def test_output_is_deterministic(self):
        one = run_query('1401b504', '--context', '40', '--evidence', str(self.dir))
        two = run_query('1401b504', '--context', '40', '--evidence', str(self.dir))
        strip = lambda s: [ln for ln in s.splitlines() if '(no cache)' not in ln]
        self.assertEqual(strip(one), strip(two))

    def test_broken_json_is_reported_not_fatal(self):
        (self.dir / 'broken.json').write_text('{not json', encoding='utf-8')
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            out = run_query('Илон', '--evidence', str(self.dir))
        self.assertIn('a.json', out)
        self.assertIn('broken.json', err.getvalue())


class TestRealCorpusControls(unittest.TestCase):
    """The controls from the task, run against the committed corpus."""

    def test_run35_leads_to_the_record_and_its_source(self):
        hits = list(hit(_ROOT + '/evidence/turn-ap-episode-20261216.json', 'run35'))
        paths = [h['path'] for h in hits]
        self.assertTrue(any(p.startswith('sources.runs') for p in paths), paths)
        self.assertTrue(any('live-run35' in str(h['value']) for h in hits))

    def test_5a8_record_shows_readers_and_correction(self):
        hits = list(hit(_ROOT + '/evidence/ilon-approach-20261216.json', '0x5a8', ctx=120))
        record = [h for h in hits if h['path'] == 'static_mode_field.field']
        self.assertEqual(len(record), 1)
        near = ' '.join(record[0]['siblings'])
        self.assertIn('readers:', near)      # more than one consumer
        self.assertIn('correction:', near)   # the later correction, shown beside it

    def test_ilon_query_reaches_the_uniqueness_limit(self):
        hits = list(hit(_ROOT + '/evidence/ilon-ai-turn-20261216.json', 'Илон'))
        texts = ' '.join(str(h['value']) for h in hits)
        self.assertIn('P357_Evil_Ghost', texts)
        self.assertIn('M14_Ghost_Guard', texts)
        paths = {h['path'] for h in hits}
        self.assertIn('identity_20261216.display_name_is_not_unique', paths)


if __name__ == '__main__':
    unittest.main()
