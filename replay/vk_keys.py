"""Client.dll WM_KEYDOWN virtual-key dispatch (FUN_12035758).

The WndProc (0x120C9B05) forwards the message wParam (a Win32
virtual key) to FUN_12035758 on the edit-line receiver
(global 0x12110924).  The dispatcher bounds-checks vk to
0x09..0x78 (``lea -9(%edx)`` / ``cmp $0x6f``) and jumps through
the table at 0x1212555C indexed by the RAW vk*4.  Every handler
is an edit-widget operation on the receiver's text line (cursor
field +0x5220c, text buffer +0x520f8, history index +0x420e8):
cursor moves, history recall, delete, page up/down, submit,
cancel, and Ctrl-gated clipboard cut/copy/paste
(GetKeyState(VK_LCONTROL=0xa2) & 0x8000).  All targets return 1
(key consumed) except ESCAPE, which returns 0 so the WndProc
chain falls through to DefWindowProc.  Out-of-range keys land
on the shared no-op default (0x12035A9A: return 1).

Table read section-mapped from Client.dll 2026-12-15 (22 distinct
slots in 0x00..0x7f; out-of-range slots hold adjacent data and
are unreachable).  This module ports only the classification
(vk -> action/handled); the edit primitives themselves are
Tk-native in port viewers and stay out of scope.
"""
from __future__ import annotations

VK_MIN = 0x09
VK_MAX = 0x78
DEFAULT_TARGET = 0x12035A9A

# vk -> (handler VA, action). Clipboard actions fire only with
# Ctrl held; without it they are consumed no-ops.
VK_DISPATCH = {
    0x09: (0x12035AAC, 'complete'),       # VK_TAB: history completion
    0x0D: (0x12035A60, 'submit'),         # VK_RETURN
    0x1B: (0x12035A40, 'cancel'),         # VK_ESCAPE (returns 0)
    0x21: (0x12035A37, 'page_down'),      # VK_NEXT
    0x22: (0x12035A2E, 'page_up'),        # VK_PRIOR
    0x23: (0x12035A1D, 'cursor_end'),     # VK_END
    0x24: (0x120359FC, 'cursor_home'),    # VK_HOME
    0x25: (0x120359A8, 'cursor_left'),    # VK_LEFT
    0x26: (0x1203592B, 'history_prev'),   # VK_UP (index +1)
    0x27: (0x120358D7, 'cursor_right'),   # VK_RIGHT
    0x28: (0x12035865, 'history_next'),   # VK_DOWN (index -1)
    0x2E: (0x1203582A, 'delete_char'),    # VK_DELETE
    0x43: (0x1203580F, 'copy'),           # VK_C (Ctrl)
    0x56: (0x120357F4, 'paste'),          # VK_V (Ctrl, CF_TEXT)
    0x58: (0x120357D9, 'cut'),            # VK_X (Ctrl)
    0x63: (0x1203580F, 'copy'),           # numpad-3 slot (Ctrl)
    0x76: (0x120357F4, 'paste'),          # VK_F7 (Ctrl)
    0x78: (0x120357D9, 'cut'),            # VK_F9 (Ctrl)
}

_CLIPBOARD_ACTIONS = frozenset(('copy', 'paste', 'cut'))


def classify(vk: int, *, ctrl: bool = False) -> tuple[str, bool]:
    """FUN_12035758 outcome for one virtual key.

    Returns (action, handled): handled is the dispatcher's
    return value (1 = consumed, 0 = fall through).  ESCAPE is
    the only in-range key returning 0.  Clipboard actions
    degrade to 'noop' without Ctrl (still consumed).  Keys
    outside 0x09..0x78 hit the shared no-op default.
    """
    entry = VK_DISPATCH.get(vk) if VK_MIN <= vk <= VK_MAX else None
    if entry is None:
        return ('noop', True)
    action = entry[1]
    if action in _CLIPBOARD_ACTIONS and not ctrl:
        return ('noop', True)
    if action == 'cancel':
        return (action, False)
    return (action, True)
