"""Save worn record -> wear.pak resource set: the bounded contract.

Source of every field (nothing is guessed):

  uid        save BT_HERO worn record ``item_reference`` (group 2)
  tech, lit  ``sdb\\items\\tech_names.sdb`` / ``lit_names.sdb`` via
             :func:`item_labels.load_item_labels`
  group, slot ``scripts\\herowear.scr`` via :func:`wear_slots.load_wear_slots`
  directories  wear.pak member paths ``wear\\<profile>\\<kind>\\<group>\\...``,
             matched case-insensitively on the group name

A record whose item, group or resource set is absent raises
:class:`WearResourceRefusal` naming the missing field - it is never
silently skipped. The active-profile selection at run time is NOT part of
this contract (not decoded); the contract only lists the resources that
exist for the worn groups.
"""
from __future__ import annotations

import collections

BACK = '\\'
REASONS = ('unknown_item', 'unknown_group', 'no_resource')


class WearResourceRefusal(Exception):
    """A worn record cannot be resolved to a wear.pak resource set."""

    def __init__(self, reason, uid=None, field=None, value=None):
        if reason not in REASONS:
            raise ValueError('unknown refusal reason %r' % (reason,))
        self.reason = reason
        self.uid = uid
        self.field = field
        self.value = value
        detail = []
        if uid is not None:
            detail.append('uid %s' % uid)
        if field is not None:
            detail.append('%s=%r' % (field, value))
        super().__init__('%s: %s' % (reason, ' '.join(detail) or '-'))


def resource_directories(wear_pak):
    """group (lowercase) -> sorted ``<profile>/<kind>`` pairs from the index."""
    found = collections.defaultdict(set)
    for name in wear_pak.by_name:
        parts = name.split(BACK)
        if len(parts) >= 5 and parts[0] == 'wear':
            found[parts[3].lower()].add('%s/%s' % (parts[1], parts[2]))
    return {key: sorted(value) for key, value in found.items()}


def resolve_worn_resource(uid, labels, slots, directories):
    """The contract: one worn uid -> its resource set or a named refusal."""
    label = labels.get(uid)
    if not label or not label.get('tech'):
        raise WearResourceRefusal('unknown_item', uid=uid, field='uid',
                                  value=uid)
    tech = label['tech']
    entry = slots.get(tech)
    if not entry or not entry.get('group'):
        raise WearResourceRefusal('unknown_group', uid=uid, field='tech',
                                  value=tech)
    group = entry['group']
    pairs = directories.get(group.lower())
    if not pairs:
        raise WearResourceRefusal('no_resource', uid=uid, field='group',
                                  value=group)
    return {
        'uid': uid,
        'tech': tech,
        'lit': label.get('lit'),
        'group': group,
        'slot': entry.get('slot'),
        'directories': list(pairs),
        'kinds': sorted({pair.split('/')[1] for pair in pairs}),
        'profiles': sorted({pair.split('/')[0] for pair in pairs}),
    }
