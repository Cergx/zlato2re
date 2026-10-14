"""Supported Server close continuation, not full Type12 wire or scheduling.

The caller supplies the generation of an admitted active conversation. The
viewer seeds it from its independently anchored incoming record; native
constructor, actor admission and normal-page production remain separate.
"""
from dataclasses import dataclass
import struct


@dataclass(frozen=True)
class DialogueDelivery:
    generation: int
    active: bool

    def close(self):
        """Finish an eligible active reply whose D_CloseDialog gate passed.

        Native reply preparation increments context+0x2C0. Its close branch
        releases the active script and clears the presentation block, retaining
        the new generation. Only the three-word Client clear prefix is modeled;
        actor/auxiliary fields, audio payloads and host cadence are not invented.
        """
        if not self.active:
            raise ValueError('no admitted active conversation to close')
        if not isinstance(self.generation, int) or not 0 <= self.generation <= 0xffffffff:
            raise ValueError('dialogue generation is not a native uint32')
        generation = (self.generation + 1) & 0xffffffff
        return DialogueDelivery(generation, False), struct.pack('<III', generation, 0, 0)
