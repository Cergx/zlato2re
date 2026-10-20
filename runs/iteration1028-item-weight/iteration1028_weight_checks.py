"""The Iteration1028 item-weight acceptance checks, injected into the consumer flow.

The checks run inside the real production-Tk consumer (the patched Iteration959
smoke, which drives the port's own current-owner inventory and detail view):

  * the selected 1019 row shows the PACKAGED weight line `Вес: 0.1 кг`;
  * the 812 money row stays the informative control - no weight line;
  * a wrong weight SOURCE (a corrupted `items\\data\\1019.itm` stat tail) makes
    the observing value check FAIL, and the restored production input makes it
    pass again;
  * the gameplay signature never changes.
"""
import inspect
import json

CHECKS = []
CONFIG = {'scale': 1, 'out': None}


def configure(scale, out):
    CONFIG['scale'] = scale
    CONFIG['out'] = out


def run(ctx, live_button, signature):
    from replay import input_play
    detail_ctx = inspect.getclosurevars(
        ctx['refresh_inventory_detail_controls']).nonlocals
    detail_label = inspect.getclosurevars(
        detail_ctx['show_inventory_detail']).nonlocals['inventory_detail_label']
    detail_buttons = detail_ctx['inventory_detail_buttons_frame']

    def detail_button(reference):
        prefix = 'reference=%d ' % reference
        matches = [button for button in detail_buttons.winfo_children()
                   if button.winfo_exists()
                   and prefix in str(button.cget('text'))]
        assert len(matches) == 1, [
            button.cget('text') for button in detail_buttons.winfo_children()]
        return matches[0]

    live_button('Show inventory preview').invoke()
    before = signature()

    detail_button(812).invoke()
    control_text = str(detail_label.cget('text'))
    assert 'Вес' not in control_text, control_text
    assert 'Деньги' in control_text, control_text

    detail_button(1019).invoke()
    selected_text = str(detail_label.cget('text'))
    weight_text = 'Вес: 0.1 кг'
    assert weight_text in selected_text, selected_text
    assert signature() == before, 'inspection changed gameplay state'
    CHECKS.append({
        'case': '1019 detail shows the packaged stat-tail weight line',
        'weight_line': weight_text,
        'money_control_has_no_weight_line': True,
        'gameplay_signature_unchanged': True,
        'scale': CONFIG['scale']})

    import item_catalog

    class MutatedItemsPak:
        """The production pak with the 1019 stat tail's weight dword corrupted."""

        def __init__(self, pak):
            self._pak = pak
            self.by_name = pak.by_name

        def read(self, member):
            payload = self._pak.read(member)
            if member != r'items\data\1019.itm':
                return payload
            import struct
            from item_catalog import parse_tag4_item_record
            offset = parse_tag4_item_record(payload)['tail_offset'] + 12
            changed = bytearray(payload)
            struct.pack_into('<I', changed, offset, 21)
            return bytes(changed)

    real_resolver = item_catalog.resolve_item_weight

    def mutated_resolver(items_pak, template_id):
        # The same packaged reader, over a corrupted stat tail: the wrong
        # SOURCE, not a substituted literal.
        return real_resolver(MutatedItemsPak(items_pak), template_id)

    try:
        item_catalog.resolve_item_weight = mutated_resolver
        detail_button(1019).invoke()
        mutated_text = str(detail_label.cget('text'))
        assert weight_text not in mutated_text, mutated_text
        # A corrupted weight source leaves the weight UNSUPPORTED: the
        # supported member is pinned by its exact bytes.
        assert 'Вес' not in mutated_text, mutated_text
        assert signature() == before, 'mutated inspection changed gameplay state'
    finally:
        item_catalog.resolve_item_weight = real_resolver
    detail_button(1019).invoke()
    restored_text = str(detail_label.cget('text'))
    assert weight_text in restored_text, restored_text
    assert signature() == before, 'restored inspection changed gameplay state'
    CHECKS.append({
        'case': 'wrong weight source rejected, restored production input accepted',
        'mutation_removed_native_weight_line': True,
        'corrupt_source_yields_unsupported_weight': True,
        'restored_consumer_recovered_weight_line': True,
        'gameplay_signature_unchanged': True,
        'scale': CONFIG['scale']})
    # Leave the consumer exactly as the flow found it.
    live_button('Hide inventory preview').invoke()
    assert signature() == before, 'closing the view changed gameplay state'
    if CONFIG['out'] is not None:
        out = CONFIG['out']
        out.mkdir(parents=True, exist_ok=True)
        (out / 'weight-checks.json').write_text(
            json.dumps({'iteration1028_weight_checks': CHECKS},
                       ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def write_result(path):
    path.write_text(json.dumps({'iteration1028_weight_checks': CHECKS},
                               ensure_ascii=False, indent=2) + '\n',
                    encoding='utf-8')
