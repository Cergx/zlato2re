"""Cast effect entry points (static anchors for the live HWBP).

0x1402914C (lookup): ecx = manager [0x14088DC4], stack = name value
[0x14089740]; returns the effect entry (eax, NULL-tested).
0x1404BF8C (consumer): ecx = [0x14088DF8], stack = [entry+0x10].
Found past the cast queue (0x1403FF1C ends in a log + a virtual
[edx+0x10] call on the BSS object [0x14088E2C], so the vtable is
runtime-only). Break on the consumer to catch the block writer.
"""
from __future__ import annotations

LOOKUP_VA = 0x1402914C
CONSUMER_VA = 0x1404BF8C
MANAGER_GLOBAL = 0x14088DC4
CONSUMER_MANAGER = 0x14088DF8
