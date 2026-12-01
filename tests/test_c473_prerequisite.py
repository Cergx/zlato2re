"""C473: decisive retained-evidence audit of the P382 paper prerequisite."""
import hashlib
import json
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OBS = os.path.join(ROOT, 'runs', 'iteration946-p382-request-02',
                   'request-observation.json')
C440 = os.path.join(ROOT, 'runs', 'iteration2544-c440',
                    'consumer-result.json')
GRAPH = os.path.join(ROOT, 'runs', 'iteration2552-c443',
                     'producer-graph.json')
OUT = os.path.join(ROOT, 'runs', 'iteration2620-c473', 'audit.json')


class C473PrerequisiteTest(unittest.TestCase):
    def test_request_notice_do_not_earn_paper(self):
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        obs = json.load(open(OBS, encoding='utf-8'))
        get_weapon = []
        hero_items = {}
        for snap in obs['snapshots']:
            value = snap['named']['variables'][
                'L1_Svetlograd_n1_GetWeapon']['double']
            get_weapon.append(value)
            actors = snap['owners']['actors']
            containers = snap['owners']['containers']
            hero_items[snap['label']] = {
                'equipment': [row['reference'] for row in
                              containers[str(actors['22']
                                              ['equipment_owner_key'])]['items']],
                'current': [row['reference'] for row in
                            containers[str(actors['22']
                                            ['current_owner_key'])]['items']],
            }
        self.assertEqual(get_weapon, [0.0, 0.0, 0.0])
        for label, owners in hero_items.items():
            self.assertNotIn(971, owners['current'])
            self.assertNotIn(971, owners['equipment'])
            self.assertNotIn(713, owners['current'])
            self.assertNotIn(919, owners['current'])

        c440 = json.load(open(C440, encoding='utf-8'))
        stdout = c440['route']['stdout']
        self.assertIn('Page 2033 (L1_2.P382_Weaponary_Leader)', stdout)
        self.assertIn('Choice 2 -> reply 2036.', stdout)
        self.assertIn('Page 2037 (L1_2.P382_Weaponary_Leader)', stdout)
        self.assertIn('Choice 1 -> reply 2038.', stdout)
        self.assertIn('Page 274 (L1_2.P382_Weaponary_Leader)', stdout)
        self.assertIn('Тебе необходимо получить бумагу', stdout)
        self.assertIn('Choices: choose 1=2043', stdout)
        self.assertNotIn('QST_1_0_1', stdout)
        self.assertNotIn('Page 2117', stdout)

        graph = json.load(open(GRAPH, encoding='utf-8'))
        self.assertEqual(graph['transfer_hits'], [])
        self.assertTrue(any(row['item'] == 'QST_1_0_1'
                            for row in graph['call_results']))
        self.assertEqual(
            sorted(guard['expected'] for guard in graph['predecessor_guards']),
            [10443, 13600, 13612, 16546])
        self.assertEqual(graph['resource']['sha256'],
                         '41537755168509997edd337e55e6b5dbb8c55559f1cf88e883e6c4d5711ce2d0')

        audit = {
            'method': 'retained original-game request observation + reached '
                      'port notice + ordinary Kotar graph',
            'desktop_gate': 'closed: idle 109.5s < 120s; unchanged run not retried',
            'original_game': {
                'get_weapon_after_request': get_weapon,
                'hero_owner_references': hero_items,
                'request_page': 2037,
                'reply': 2036,
            },
            'port': {
                'pages': [2033, 2037, 274],
                'notice': 'paper from Supreme Priest Kotar required',
                'reply_274': 2043,
                'grant_page_2117_reached': False,
            },
            'kotar_graph': {
                'qst_transfer_calls': len([row for row in graph['call_results']
                                           if row['item'] == 'QST_1_0_1']),
                'transfer_hits': graph['transfer_hits'],
                'guards': graph['predecessor_guards'],
            },
            'conclusion': 'NOT ESTABLISHED: reply2036 and the page274 notice '
                          'leave GetWeapon=0 and no QST_1_0_1/713/919 in Hero '
                          'owners; no ordinary Kotar transfer was reached.',
            'first_missing_link': 'ordinary authored QST_1_0_1/GetWeapon=2 '
                                  'producer after the P382 request',
            'hashes': {path: hashlib.sha256(open(path, 'rb').read()).hexdigest()
                       for path in (OBS, C440, GRAPH)},
        }
        with open(OUT, 'w', encoding='utf-8') as stream:
            json.dump(audit, stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
