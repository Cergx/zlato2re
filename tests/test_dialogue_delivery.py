"""Admitted close transitions, including generation wrap and inactive reuse."""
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


if __name__=='__main__':
    unittest.main()
