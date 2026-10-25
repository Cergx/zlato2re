"""Supported dialogue headers plus explicit PORT_ONLY viewer retirement.

The initial dialogue uses a calculated admitted Server generation reset.
Actor/client admission and the Client cache constructor remain separate;
ordinary reply and close generations are calculated. The explicit dismissal
only clears the port presentation and does not model native D_CloseDialog.
"""
from dataclasses import dataclass
import struct


@dataclass(frozen=True)
class DialogueDelivery:
    generation: int
    active: bool

    def _next_generation(self):
        if not self.active:
            raise ValueError('no admitted active conversation to process')
        if not isinstance(self.generation, int) or not 0 <= self.generation <= 0xffffffff:
            raise ValueError('dialogue generation is not a native uint32')
        return (self.generation + 1) & 0xffffffff

    def page(self, phrase_word, reply_words):
        """Publish the supported D_Say/ordered D_Answer output prefix.

        Native D_Say resets the output list and inserts its raw word first.
        D_Answer appends words; preparation copies the head phrase and sets
        count=list_length-1. Reply payload/actor/audio wire fields are not
        synthesized here; the caller retains its calculated ordered content.
        """
        generation = self._next_generation()
        if (not isinstance(phrase_word, int) or not 0 <= phrase_word <= 0xffffffff
                or any(not isinstance(word, int) or not 0 <= word <= 0xffffffff
                       for word in reply_words)):
            raise ValueError('dialogue output is not a native uint32 word list')
        header = struct.pack('<III', generation, phrase_word, len(reply_words))
        return DialogueDelivery(generation, True), header

    def close(self):
        """Finish an eligible active reply whose D_CloseDialog gate passed.

        Native reply preparation increments context+0x2C0. Its close branch
        releases the active script and clears the presentation block, retaining
        the new generation. Only the three-word Client clear prefix is modeled;
        actor/auxiliary fields, audio payloads and host cadence are not invented.
        """
        generation = self._next_generation()
        return DialogueDelivery(generation, False), struct.pack('<III', generation, 0, 0)

    def dismiss_port_only(self):
        """Retire an active viewer page without claiming native close behavior."""
        generation = self._next_generation()
        return DialogueDelivery(generation, False), struct.pack('<III', generation, 0, 0)
