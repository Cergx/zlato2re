"""Source-backed initial dialogue contract for the registered RL_5 actor.

The slot1 RL_5 session shows three registered type2 entities; the client
entity ID2 is Земфира, whose person script
scripts\\persons\\l2_1.p143_zemfira.scr declares
res_name "L0.P1044_Zemfira". Her authored dialogue is the D143 graph:

  * the level person record levels\\single\\l2_2_1\\l2_2_1.sef gives the
    Земфира person scr_dialog "zlato_czen_1\\l2_1.p143_zemfira.d143.age",
    and the Server dialogue loader resolves that key through the packaged
    template scripts\\dialogs\\%s.cs into the exact member
    scripts\\dialogs\\zlato_czen_1\\l2_1.p143_zemfira.d143.age.cs;
  * the ally descriptor scripts\\ally_sprite.scr names the same graph in its
    trailing annotation //L2_1.P143_Zemfira.D143 (a comment, so it is a
    cross-reference and not the loader input).

The initial page is that graph entered with a fresh dialogue (LastPhrase 0)
and the two persisted L23 variables it reads on the initial path. Their values
come from the configured save; they are never defaulted. The calculated page
is compared against the independently observed native frame recorded in
evidence/product-iteration-1049.json.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ZEMFIRA_RESOURCE = 'L0.P1044_Zemfira'
ZEMFIRA_PERSON_ID = 'L2_1.P143_Zemfira'
ZEMFIRA_PERSON_SCRIPT = r'scripts\persons\l2_1.p143_zemfira.scr'
ZEMFIRA_LEVEL = 'l2_2_1'
ZEMFIRA_DISPLAY_NAME = 'Земфира'
ZEMFIRA_DIALOGUE_KEY = r'zlato_czen_1\l2_1.p143_zemfira.d143.age'
ZEMFIRA_DIALOGUE_MEMBER = (
    r'scripts\dialogs\zlato_czen_1\l2_1.p143_zemfira.d143.age.cs')
ZEMFIRA_WORLD_VARIABLES = ('L23_IvlisHome_HelpIvlis', 'L23_zevfira_povtor')
ZEMFIRA_ALLY_MEMBER = r'scripts\ally_sprite.scr'
ZEMFIRA_ALLY_ANNOTATION = 'L2_1.P143_Zemfira.D143'


class DialogueEntryError(ValueError):
    """The authored dialogue or its entry inputs are not source-backed."""


def dialogue_member_for_key(key):
    """The packaged dialogue member the Server template names for a key.

    Server CBDialogServer::OpenDialog formats scripts\\dialogs\\%s.cs from the
    caller key, so the key is used verbatim and only the prefix and suffix
    are added.
    """
    if not isinstance(key, str) or not key or '\\' not in key:
        raise DialogueEntryError('dialogue key is not a scene-qualified path')
    if key.endswith('.cs') or '\\' not in key:
        raise DialogueEntryError('dialogue key is not a scene-qualified path')
    return 'scripts\\dialogs\\' + key + '.cs'


def authored_dialogue(pak_levels, pak_scripts, level=ZEMFIRA_LEVEL,
                      display_name=ZEMFIRA_DISPLAY_NAME):
    """The authored dialogue key of one level person, from the level record.

    The level person record is the loader input; the ally annotation is only a
    cross-reference. The person id is joined to its person script, whose
    res_name is the client-side appearance resource of the registered actor.
    """
    from sef_text import level_inhabitants

    rows = [row for row in level_inhabitants(pak_levels, level)
            if row[3] == display_name]
    if len(rows) != 1:
        raise DialogueEntryError(
            'expected one %s person in %s, found %d'
            % (display_name, level, len(rows)))
    person_id, _position, _direction, _name, scr_dialog, tribe, _mover, _inv = rows[0]
    if not scr_dialog:
        raise DialogueEntryError('person record carries no scr_dialog key')
    if person_id != ZEMFIRA_PERSON_ID:
        raise DialogueEntryError('person id is not %s' % ZEMFIRA_PERSON_ID)
    member = dialogue_member_for_key(scr_dialog)
    if member not in pak_scripts.by_name:
        raise DialogueEntryError('authored dialogue member is not packaged')
    return {'person_id': person_id, 'scr_dialog': scr_dialog, 'tribe': tribe,
            'dialogue_member': member,
            'appearance_resource': person_script_resource(pak_scripts)}


def person_script_resource(pak_scripts):
    """The res_name the person script declares for the Zemfira person."""
    text = pak_scripts.read(ZEMFIRA_PERSON_SCRIPT).decode('cp1251')
    names = [line.split(':', 1)[1].strip().strip('"')
             for line in text.splitlines()
             if line.strip().startswith('res_name:')]
    if len(names) != 1 or names[0] != ZEMFIRA_RESOURCE:
        raise DialogueEntryError('person script does not declare res_name %s'
                                 % ZEMFIRA_RESOURCE)
    return names[0]


def verify_ally_cross_reference(pak_scripts):
    """The ally descriptor annotation that names the same graph.

    The annotation is a trailing comment, so it is a cross-reference only; the
    level person record is the loader input.
    """
    text = pak_scripts.read(ZEMFIRA_ALLY_MEMBER).decode('cp1251')
    lines = [line.strip() for line in text.splitlines()
             if ZEMFIRA_RESOURCE in line]
    if len(lines) != 1:
        raise DialogueEntryError('expected one %s ally descriptor, found %d'
                                 % (ZEMFIRA_RESOURCE, len(lines)))
    if ZEMFIRA_ALLY_ANNOTATION not in lines[0]:
        raise DialogueEntryError('ally descriptor no longer names the graph')
    return lines[0]


def zemfira_entry_state(save_rows):
    """Initial dialogue state for Земфира from persisted saved variables.

    A fresh dialogue enters with LastPhrase 0: the D143 root compares
    LastPhrase against 0 and the observed native page is only reachable on
    that branch. The two L23 variables are read from the save; an absent or
    non-numeric value fails closed instead of becoming zero.
    """
    if not isinstance(save_rows, dict):
        raise DialogueEntryError('saved variables are not a mapping')
    state = {}
    for name in ZEMFIRA_WORLD_VARIABLES:
        if name not in save_rows:
            raise DialogueEntryError('saved variable %r is absent' % name)
        value = save_rows[name]
        if (not isinstance(value, (int, float)) or isinstance(value, bool)
                or not math.isfinite(value)):
            raise DialogueEntryError('saved variable %r is not finite numeric'
                                     % name)
        state[name] = float(value)
    if 'LastAnswer' not in save_rows:
        raise DialogueEntryError('saved variable LastAnswer is absent')
    answer = save_rows['LastAnswer']
    if (not isinstance(answer, (int, float)) or isinstance(answer, bool)
            or not math.isfinite(answer)):
        raise DialogueEntryError('saved variable LastAnswer is not finite numeric')
    state['LastAnswer'] = float(answer)
    state['LastPhrase'] = 0.0
    return state


def zemfira_graph(pak_scripts, member=ZEMFIRA_DIALOGUE_MEMBER):
    """Parse the exact packaged dialogue graph, or fail closed."""
    from cs_reader import read_cs

    raw = pak_scripts.read(member)
    parsed = read_cs(raw)
    if parsed.get('tier') != 'A':
        raise DialogueEntryError('dialogue graph is not a Tier-A stream')
    if parsed.get('end') != len(raw):
        raise DialogueEntryError('dialogue graph does not close exactly')
    if parsed.get('out_of_range_links'):
        raise DialogueEntryError('dialogue graph has out-of-range links')
    return parsed['nodes']


def zemfira_initial_page(pak_scripts, save_rows):
    """Calculate the Земфира initial page from the exact packaged graph.

    Returns the strict evaluator result: phrase_key, reply_keys and the
    calculated state. No reply is selected and no effect is applied.
    """
    from cs_dialogue import evaluate_supported_dialogue

    nodes = zemfira_graph(pak_scripts)
    state = zemfira_entry_state(save_rows)
    return evaluate_supported_dialogue(nodes, state)


def page_text(pak_sdb, phrase_key, reply_keys):
    """Exact SDB text of the calculated page, in page order."""
    from sdb_text import phrase_by_key

    payload = pak_sdb.read('sdb\\dialogs\\dialogsphrases.sdb')
    return [(key, phrase_by_key(payload, key))
            for key in [phrase_key] + list(reply_keys)]
