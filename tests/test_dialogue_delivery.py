"""Admitted normal/close lifecycle, including wrap and inactive reuse."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'replay'))
from dialogue_delivery import DialogueDelivery
from interaction import DialoguePresentation


class TestDialogueDelivery(unittest.TestCase):
    def test_close_releases_context_and_clears_both_client_caches(self):
        delivery=DialogueDelivery(6,True)
        presentation=DialoguePresentation(6,content={'phrase':0x31ca})
        next_delivery,header=delivery.close()
        def forbidden(_):
            self.fail('clear attempted content lookup')
        self.assertEqual(presentation.receive(header,forbidden),'CLEARED')
        self.assertTrue(presentation.closed)
        self.assertEqual((presentation.cached_id,presentation.mirror_id),(7,7))
        self.assertEqual(next_delivery,DialogueDelivery(7,False))
        self.assertTrue(delivery.active)

    def test_port_only_dismiss_retires_without_native_close_claim(self):
        import struct
        delivery = DialogueDelivery(6, True)
        presentation = DialoguePresentation(6, content={'phrase': 0x40A2})
        dismissed, header = delivery.dismiss_port_only()
        self.assertEqual(struct.unpack('<III', header), (7, 0, 0))
        self.assertEqual(presentation.receive(
            header, lambda _record: self.fail('clear must not resolve content')),
            'CLEARED')
        self.assertEqual(dismissed, DialogueDelivery(7, False))
        self.assertTrue(delivery.active)
        with self.assertRaises(ValueError):
            dismissed.dismiss_port_only()

    def test_uint32_wrap_still_changes_generation_and_clears(self):
        delivery,header=DialogueDelivery(0xffffffff,True).close()
        presentation=DialoguePresentation(0xffffffff,content={'phrase':1})
        self.assertEqual(presentation.receive(header,lambda _:self.fail('lookup')),'CLEARED')
        self.assertEqual((delivery.generation,presentation.cached_id,presentation.mirror_id),(0,0,0))
        self.assertFalse(delivery.active)
        self.assertTrue(presentation.closed)

    def test_released_context_cannot_generate_another_reply_close(self):
        released,_=DialogueDelivery(123,True).close()
        with self.assertRaises(ValueError):
            released.close()
        self.assertEqual(released,DialogueDelivery(124,False))

    def test_consecutive_pages_replace_phrase_and_reply_count(self):
        import struct
        delivery=DialogueDelivery(1,True)
        presentation=DialoguePresentation(1,content={'phrase':99})
        for generation,phrase,replies in ((2,43,(11,12)),(3,44,(13,)),(4,45,())):
            delivery,header=delivery.page(phrase,replies)
            self.assertEqual(struct.unpack('<III',header),(generation,phrase,len(replies)))
            self.assertEqual(presentation.receive(
                header,lambda raw: {'phrase':struct.unpack_from('<I',raw,4)[0]}),'DISPLAYED')
            self.assertEqual(presentation.content,{'phrase':phrase})
            self.assertEqual((presentation.cached_id,presentation.mirror_id),(generation,generation))
            self.assertTrue(delivery.active)

    def test_normal_page_preserves_uint32_word_at_generation_wrap(self):
        import struct
        delivery,header=DialogueDelivery(0xffffffff,True).page(0xffff1234,(0xffffffff,))
        self.assertEqual(struct.unpack('<III',header),(0,0xffff1234,1))
        self.assertEqual(delivery,DialogueDelivery(0,True))

    def test_zero_zero_normal_output_clears_display_without_releasing_context(self):
        delivery,header=DialogueDelivery(2,True).page(0,())
        presentation=DialoguePresentation(2,content={'phrase':1})
        self.assertEqual(presentation.receive(header,lambda _:self.fail('lookup')),'CLEARED')
        self.assertTrue(presentation.closed)
        self.assertTrue(delivery.active)

    def test_inactive_context_cannot_publish_a_normal_page(self):
        delivery=DialogueDelivery(8,False)
        with self.assertRaises(ValueError):
            delivery.page(1,(2,))
        self.assertEqual(delivery,DialogueDelivery(8,False))

    def test_explicit_re_admission_resets_only_dialogue_generation(self):
        import struct
        delivery=DialogueDelivery(0,True)
        presentation=DialoguePresentation(0,content=None)
        delivery,first_header=delivery.page(0x3203,(0x321A,))
        self.assertEqual(struct.unpack('<III',first_header),(1,0x3203,1))
        self.assertEqual(presentation.receive(
            first_header,lambda _: {'phrase':0x3203}),'DISPLAYED')
        delivery,close_header=delivery.close()
        self.assertEqual(struct.unpack('<III',close_header),(2,0,0))
        self.assertEqual(presentation.receive(
            close_header,lambda _:self.fail('clear must not resolve content')),'CLEARED')
        self.assertTrue(presentation.closed)
        self.assertEqual(delivery,DialogueDelivery(2,False))

        # The next explicitly admitted session gets generation one while the
        # existing presentation cache still holds close generation two.
        repeat_delivery=DialogueDelivery(0,True)
        repeat_delivery,repeat_header=repeat_delivery.page(0x3203,(0x321A,))
        self.assertEqual(struct.unpack('<III',repeat_header),(1,0x3203,1))
        self.assertEqual(presentation.receive(
            repeat_header,lambda _: {'phrase':0x3203}),'DISPLAYED')
        self.assertEqual(presentation.content,{'phrase':0x3203})
        self.assertEqual((presentation.cached_id,presentation.mirror_id),(1,1))
        self.assertEqual(repeat_delivery,DialogueDelivery(1,True))


if __name__=='__main__':
    unittest.main()
