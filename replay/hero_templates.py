"""Hero creation templates (Default/Fighter/Mage/Thief), headless port.

Parses scripts/hero.scr: 7 base stats + reputation + experience +
starting skills + creation pools. Default carries the pools
(300 person + 10 skill points, matching slot0 Vertas xppts 300);
the three presets spend theirs (pools 0). Skill semantics stay in
the skill ports; costs are not authored here.
"""
from __future__ import annotations

import os
import re

from automation.host_paths import resolve_host_path
from replay.pak_reader import Pak

STATS = ('strength', 'constitution', 'dexterity', 'perception',
         'intelligence', 'wisdom', 'luck')


def load_hero_templates() -> dict[str, dict]:
    """name -> {stats, reputation, experience, skills, pools}."""
    base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
    raw = Pak(os.path.join(base, 'scripts.pak')).read('scripts\\hero.scr')
    text = raw.decode('cp866', 'replace')
    found = {}
    for match in re.finditer(r'name:\s*"([^"]+)"\s*\{(.*?)\n\}',
                             text, re.S):
        name, body = match.group(1), match.group(2)
        stats = tuple(int(re.search(r'%s:\s*(\d+)' % stat, body).group(1))
                      for stat in STATS)
        skills = {skill: int(value) for skill, value in
                  re.findall(r'(SKILL_[A-Z_]+)\s+(\d+)', body)}
        pools = {
            'skill_points': int(re.search(r'skill_points:\s*(\d+)',
                                          body).group(1)),
            'person_points': int(re.search(r'person_points:\s*(\d+)',
                                           body).group(1))}
        found[name] = {
            'stats': stats,
            'reputation': int(re.search(r'reputation:\s*(\d+)',
                                        body).group(1)),
            'experience': int(re.search(r'experience:\s*(\d+)',
                                        body).group(1)),
            'skills': skills, 'pools': pools}
    if len(found) != 4:
        raise ValueError('template drift: %r' % sorted(found))
    return found
