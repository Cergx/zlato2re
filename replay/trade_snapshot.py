"""Bounded, source-pinned captured trade state for one Gryn transaction.

This is not a native inventory reader or a general merchant-stock model. The
snapshot binds one observed item INSTANCE to the exact P388 resource preview;
quote arithmetic reuses the measured Client.dll price helper, and purchase
returns a new immutable ledger only after every transfer guard succeeds.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
import json
from pathlib import Path


MAX_SNAPSHOT_BYTES = 65536


class TradeSnapshotError(ValueError):
    """The captured trade document or requested transaction is unsupported."""


def _object(value, label):
    if not isinstance(value, dict):
        raise TradeSnapshotError('%s must be an object' % label)
    return value


def _uint(value, label, maximum=0xffffffff):
    if (not isinstance(value, int) or isinstance(value, bool)
            or not 0 <= value <= maximum):
        raise TradeSnapshotError('%s must be an unsigned integer' % label)
    return value


def _text(value, label):
    if not isinstance(value, str) or not value:
        raise TradeSnapshotError('%s must be non-empty text' % label)
    return value


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise TradeSnapshotError('duplicate JSON key %r' % key)
        result[key] = value
    return result


@dataclass(frozen=True)
class TradeOwnedRecord:
    instance_id: int
    reference: int
    amount: int


@dataclass(frozen=True)
class TradeParty:
    owner_key: int
    capacity: int
    inventory_ids: tuple[int, ...]
    wallet_id: int
    wallet_reference: int
    money: int
    known_records: tuple[TradeOwnedRecord, ...]
    complete_inventory: bool

    def reference_counts(self):
        counts = {}
        for row in self.known_records:
            counts[row.reference] = counts.get(row.reference, 0) + row.amount
        return counts

    def with_money(self, amount):
        wallet = replace(self, money=amount)
        if amount == 0:
            return replace(
                wallet,
                inventory_ids=tuple(value for value in self.inventory_ids
                                    if value != self.wallet_id),
                known_records=tuple(row for row in self.known_records
                                    if row.instance_id != self.wallet_id))
        rows = tuple(
            replace(row, amount=amount) if row.instance_id == self.wallet_id else row
            for row in self.known_records)
        return replace(wallet, known_records=rows)


@dataclass(frozen=True)
class TradeItemInstance:
    instance_id: int
    reference: int
    kind: int
    base_price: int
    raw_flags: int
    amount: int
    durability: int
    modifier_count: int
    effects: tuple[str, ...]
    technical_name: str


@dataclass(frozen=True)
class TradeQuote:
    instance_id: int
    reference: int
    unit_price: int
    quantity: int
    total: int
    buyer_money: int


TRADE_MERCHANT_PERSON_ID = 'L1_2.P388_Kojemyaka'
TRADE_MERCHANT_POSITION = (238, 266)
TRADE_INVENTORY_REFERENCE = 'inv008_weapon_trader'
TRADE_BUYER_OWNER_KEY = 171
TRADE_SELLER_OWNER_KEY = 138
P662_MERCHANT_PERSON_ID = 'L0.P662_potiontraider1'
P662_MERCHANT_POSITION = (155, 123)
P662_INVENTORY_REFERENCE = 'inv019_alchemist_trader'
P662_SELLER_OWNER_KEY = 140
P707_MERCHANT_PERSON_ID = 'L0.P707_spelltraider2'
P707_MERCHANT_POSITION = (140, 135)
P707_INVENTORY_REFERENCE = 'inv020_caster_trader'
P707_SELLER_OWNER_KEY = 141
P655_MERCHANT_PERSON_ID = 'L0.P655_weapontraides1'
P655_MERCHANT_POSITION = (221, 173)
P655_INVENTORY_REFERENCE = 'inv009_armor_trader'
P655_SELLER_OWNER_KEY = 142
P448_MERCHANT_PERSON_ID = 'L0.P448_Life_Potion_Trader'
P448_MERCHANT_POSITION = (200, 149)
P448_INVENTORY_REFERENCE = 'inv019_jeveler'
P448_SELLER_OWNER_KEY = 143
P711_MERCHANT_PERSON_ID = 'L0.P711_citizen8'
P711_MERCHANT_POSITION = (157, 144)
P711_INVENTORY_REFERENCE = 'inv013_barman'
P711_SELLER_OWNER_KEY = 144
P55_MERCHANT_PERSON_ID = 'L2_1.P55_Korchma_Trader1'
P55_MERCHANT_POSITION = (233, 155)
P55_INVENTORY_REFERENCE = 'inv009_armor_trader'
P55_SELLER_OWNER_KEY = 145
P55_SAVE_CHUNK = 'L2_1'
P56_MERCHANT_PERSON_ID = 'L2_1.P56_Korchma_Trader2'
P56_MERCHANT_POSITION = (196, 175)
P56_INVENTORY_REFERENCE = 'inv019_alchemist_trader'
P56_SELLER_OWNER_KEY = 146
P57_MERCHANT_PERSON_ID = 'L2_1.P57_Korchma_Trader3'
P57_MERCHANT_POSITION = (96, 160)
P57_INVENTORY_REFERENCE = 'inv020_caster_trader'
P57_SELLER_OWNER_KEY = 147
P353_MERCHANT_PERSON_ID = 'L2_1.P353_Krutaya_Mafia_Trader'
P353_MERCHANT_POSITION = (202, 130)
P353_INVENTORY_REFERENCE = 'inv008_weapon_trader'
P353_SELLER_OWNER_KEY = 148
P725_MERCHANT_PERSON_ID = 'L0.P725_weapontraider2'
P725_MERCHANT_POSITION = (175, 341)
P725_INVENTORY_REFERENCE = 'inv008_weapon_trader'
P725_SELLER_OWNER_KEY = 149
P654_MERCHANT_PERSON_ID = 'L0.P654_spelltraider1'
P654_MERCHANT_POSITION = (191, 342)
P654_INVENTORY_REFERENCE = 'inv020_caster_trader'
P654_SELLER_OWNER_KEY = 150
P707L7_MERCHANT_PERSON_ID = 'L0.P707_spelltraider2'
P707L7_MERCHANT_POSITION = (203, 206)
P707L7_INVENTORY_REFERENCE = 'inv020_caster_trader'
P707L7_SELLER_OWNER_KEY = 151
P662L4_MERCHANT_PERSON_ID = 'L0.P662_potiontraider1'
P662L4_MERCHANT_POSITION = (86, 97)
P662L4_INVENTORY_REFERENCE = 'inv019_alchemist_trader'
P662L4_SELLER_OWNER_KEY = 152
P735_MERCHANT_PERSON_ID = 'L0.P735_weapontraider3'
P735_MERCHANT_POSITION = (72, 140)
P735_INVENTORY_REFERENCE = 'inv009_armor_trader'
P735_SELLER_OWNER_KEY = 153
P725L7_MERCHANT_PERSON_ID = 'L0.P725_weapontraider2'
P725L7_MERCHANT_POSITION = (119, 233)
P725L7_INVENTORY_REFERENCE = 'inv008_weapon_trader'
P725L7_SELLER_OWNER_KEY = 154
P654L4_MERCHANT_PERSON_ID = 'L0.P654_spelltraider1'
P654L4_MERCHANT_POSITION = (49, 113)
P654L4_INVENTORY_REFERENCE = 'inv020_caster_trader'
P654L4_SELLER_OWNER_KEY = 155
P662L5_MERCHANT_PERSON_ID = 'L0.P662_potiontraider1'
P662L5_MERCHANT_POSITION = (65, 129)
P662L5_INVENTORY_REFERENCE = 'inv019_alchemist_trader'
P662L5_SELLER_OWNER_KEY = 156
P662L3_MERCHANT_PERSON_ID = 'L0.P662_potiontraider1'
P662L3_MERCHANT_POSITION = (152, 201)
P662L3_INVENTORY_REFERENCE = 'inv019_alchemist_trader'
P662L3_SELLER_OWNER_KEY = 157
P707L11_MERCHANT_PERSON_ID = 'L0.P707_spelltraider2'
P707L11_MERCHANT_POSITION = (81, 153)
P707L11_INVENTORY_REFERENCE = 'inv020_caster_trader'
P707L11_SELLER_OWNER_KEY = 158
P736_MERCHANT_PERSON_ID = 'L0.P736_spelltraider2'
P736_MERCHANT_POSITION = (169, 172)
P736_INVENTORY_REFERENCE = 'inv020_caster_trader'
P736_SELLER_OWNER_KEY = 159
P448L10_MERCHANT_PERSON_ID = 'L0.P448_Life_Potion_Trader'
P448L10_MERCHANT_POSITION = (256, 252)
P448L10_INVENTORY_REFERENCE = 'inv019_jeveler'
P448L10_SELLER_OWNER_KEY = 160
P725L11_MERCHANT_PERSON_ID = 'L0.P725_weapontraider2'
P725L11_MERCHANT_POSITION = (56, 116)
P725L11_INVENTORY_REFERENCE = 'inv008_weapon_trader'
P725L11_SELLER_OWNER_KEY = 161
P662L11_MERCHANT_PERSON_ID = 'L0.P662_potiontraider1'
P662L11_MERCHANT_POSITION = (47, 125)
P662L11_INVENTORY_REFERENCE = 'inv019_alchemist_trader'
P662L11_SELLER_OWNER_KEY = 162
P707L13_MERCHANT_PERSON_ID = 'L0.P707_spelltraider2'
P707L13_MERCHANT_POSITION = (68, 46)
P707L13_INVENTORY_REFERENCE = 'inv020_caster_trader'
P707L13_SELLER_OWNER_KEY = 163
P735L12_MERCHANT_PERSON_ID = 'L0.P735_weapontraider3'
P735L12_MERCHANT_POSITION = (107, 60)
P735L12_INVENTORY_REFERENCE = 'inv009_armor_trader'
P735L12_SELLER_OWNER_KEY = 164
P662L12_MERCHANT_PERSON_ID = 'L0.P662_potiontraider1'
P662L12_MERCHANT_POSITION = (97, 67)
P662L12_INVENTORY_REFERENCE = 'inv019_alchemist_trader'
P662L12_SELLER_OWNER_KEY = 165
P736L14_MERCHANT_PERSON_ID = 'L0.P736_spelltraider2'
P736L14_MERCHANT_POSITION = (159, 193)
P736L14_INVENTORY_REFERENCE = 'inv020_caster_trader'
P736L14_SELLER_OWNER_KEY = 166
P388L14_MERCHANT_PERSON_ID = 'L1_2.P388_Kojemyaka'
P388L14_MERCHANT_POSITION = (95, 193)
P388L14_INVENTORY_REFERENCE = 'inv009_armor_trader'
P388L14_SELLER_OWNER_KEY = 167
P707L6_MERCHANT_PERSON_ID = 'L0.P707_spelltraider2'
P707L6_MERCHANT_POSITION = (164, 9)
P707L6_INVENTORY_REFERENCE = 'inv020_caster_trader'
P707L6_SELLER_OWNER_KEY = 168
P448L9_MERCHANT_PERSON_ID = 'L0.P448_Life_Potion_Trader'
P448L9_MERCHANT_POSITION = (168, 32)
P448L9_INVENTORY_REFERENCE = 'inv019_jeveler'
P448L9_SELLER_OWNER_KEY = 169
P448L92_MERCHANT_PERSON_ID = 'L0.P448_Life_Potion_Trader'
P448L92_MERCHANT_POSITION = (140, 226)
P448L92_INVENTORY_REFERENCE = 'inv009_armor_trader'
P448L92_SELLER_OWNER_KEY = 227
P655L9_MERCHANT_PERSON_ID = 'L0.P655_weapontraides1'
P655L9_MERCHANT_POSITION = (67, 224)
P655L9_INVENTORY_REFERENCE = 'inv008_weapon_trader'
P655L9_SELLER_OWNER_KEY = 170
P725L42_MERCHANT_PERSON_ID = 'L0.P725_weapontraider2'
P725L42_MERCHANT_POSITION = (35, 54)
P725L42_INVENTORY_REFERENCE = 'inv009_armor_trader'
P725L42_SELLER_OWNER_KEY = 171
P725L10_MERCHANT_PERSON_ID = 'L0.P725_weapontraider2'
P725L10_MERCHANT_POSITION = (47, 41)
P725L10_INVENTORY_REFERENCE = 'inv008_weapon_trader'
P725L10_SELLER_OWNER_KEY = 172
P736L7_MERCHANT_PERSON_ID = 'L0.P736_spelltraider2'
P736L7_MERCHANT_POSITION = (98, 168)
P736L7_INVENTORY_REFERENCE = 'inv020_caster_trader'
P736L7_SELLER_OWNER_KEY = 173
P654L7_MERCHANT_PERSON_ID = 'L0.P654_spelltraider1'
P654L7_MERCHANT_POSITION = (139, 212)
P654L7_INVENTORY_REFERENCE = 'inv019_alchemist_trader'
P654L7_SELLER_OWNER_KEY = 174
P654L6_MERCHANT_PERSON_ID = 'L0.P654_spelltraider1'
P654L6_MERCHANT_POSITION = (156, 124)
P654L6_INVENTORY_REFERENCE = 'inv019_alchemist_trader'
P654L6_SELLER_OWNER_KEY = 175
P662L33_MERCHANT_PERSON_ID = 'L0.P662_potiontraider1'
P662L33_MERCHANT_POSITION = (111, 74)
P662L33_INVENTORY_REFERENCE = 'inv013_barman'
P662L33_SELLER_OWNER_KEY = 176
P716L5_MERCHANT_PERSON_ID = 'L0.P716_traider1'
P716L5_MERCHANT_POSITION = (131, 43)
P716L5_INVENTORY_REFERENCE = 'inv019_jeveler'
P716L5_SELLER_OWNER_KEY = 177
P716L7_MERCHANT_PERSON_ID = 'L0.P716_traider1'
P716L7_MERCHANT_POSITION = (160, 193)
P716L7_INVENTORY_REFERENCE = 'inv009_armor_trader'
P716L7_SELLER_OWNER_KEY = 178
P662L111_MERCHANT_PERSON_ID = 'L0.P662_potiontraider1'
P662L111_MERCHANT_POSITION = (90, 157)
P662L111_INVENTORY_REFERENCE = 'inv019_alchemist_trader'
P662L111_SELLER_OWNER_KEY = 179
P661L6_MERCHANT_PERSON_ID = 'L0.P661_spelltraider2'
P661L6_MERCHANT_POSITION = (181, 34)
P661L6_INVENTORY_REFERENCE = 'inv019_jeveler'
P661L6_SELLER_OWNER_KEY = 180
P716L112_MERCHANT_PERSON_ID = 'L0.P716_traider1'
P716L112_MERCHANT_POSITION = (30, 141)
P716L112_INVENTORY_REFERENCE = 'inv019_jeveler'
P716L112_SELLER_OWNER_KEY = 181
P300L4_MERCHANT_PERSON_ID = 'L4_1.P300_Marvian_Trader'
P300L4_MERCHANT_POSITION = (98, 141)
P300L4_INVENTORY_REFERENCE = 'inv009_armor_trader'
P300L4_SELLER_OWNER_KEY = 182
P472L10_MERCHANT_PERSON_ID = 'L6_2.P472_Marvian_Potion_Trader'
P472L10_MERCHANT_POSITION = (174, 266)
P472L10_INVENTORY_REFERENCE = 'inv019_alchemist_trader'
P472L10_SELLER_OWNER_KEY = 183
P517L13_MERCHANT_PERSON_ID = 'L13_1.P517_Boat_Trader'
P517L13_MERCHANT_POSITION = (81, 46)
P517L13_INVENTORY_REFERENCE = 'inv013_barman'
P517L13_SELLER_OWNER_KEY = 184
P517L14_MERCHANT_PERSON_ID = 'L13_1.P517_Boat_Trader'
P517L14_MERCHANT_POSITION = (115, 150)
P517L14_INVENTORY_REFERENCE = 'inv019_jeveler'
P517L14_SELLER_OWNER_KEY = 185
P195L6_MERCHANT_PERSON_ID = 'L6_2.P195_Capital_Trader'
P195L6_MERCHANT_POSITION = (147, 168)
P195L6_INVENTORY_REFERENCE = 'inv013_barman'
P195L6_SELLER_OWNER_KEY = 186
P447L9_MERCHANT_PERSON_ID = 'L9_2.P447_Trash_Trader'
P447L9_MERCHANT_POSITION = (82, 212)
P447L9_INVENTORY_REFERENCE = 'inv019_alchemist_trader'
P447L9_SELLER_OWNER_KEY = 187
P779L123_MERCHANT_PERSON_ID = 'L0.P779_smith3'
P779L123_MERCHANT_POSITION = (95, 155)
P779L123_INVENTORY_REFERENCE = 'inv008_weapon_trader'
P779L123_SELLER_OWNER_KEY = 188
P779L52_MERCHANT_PERSON_ID = 'L0.P779_smith3'
P779L52_MERCHANT_POSITION = (180, 123)
P779L52_INVENTORY_REFERENCE = 'inv009_armor_trader'
P779L52_SELLER_OWNER_KEY = 189
P779L62_MERCHANT_PERSON_ID = 'L0.P779_smith3'
P779L62_MERCHANT_POSITION = (207, 25)
P779L62_INVENTORY_REFERENCE = 'inv009_armor_trader'
P779L62_SELLER_OWNER_KEY = 190
P526L14_MERCHANT_PERSON_ID = 'L11.P526_Literate_Smith'
P526L14_MERCHANT_POSITION = (118, 205)
P526L14_INVENTORY_REFERENCE = 'inv008_weapon_trader'
P526L14_SELLER_OWNER_KEY = 191
P166L10_MERCHANT_PERSON_ID = 'L50.P166_Varuh'
P166L10_MERCHANT_POSITION = (278, 269)
P166L10_INVENTORY_REFERENCE = 'inv009_armor_trader'
P166L10_SELLER_OWNER_KEY = 192
P724L11_MERCHANT_PERSON_ID = 'L0.P724_smith1'
P724L11_MERCHANT_POSITION = (80, 164)
P724L11_INVENTORY_REFERENCE = 'inv009_armor_trader'
P724L11_SELLER_OWNER_KEY = 193
P617L112_MERCHANT_PERSON_ID = 'L3.P617_SilkManufacturer'
P617L112_MERCHANT_POSITION = (61, 161)
P617L112_INVENTORY_REFERENCE = 'inv020_caster_trader'
P617L112_SELLER_OWNER_KEY = 194
P318L121_MERCHANT_PERSON_ID = 'L3_3.P318_Bugs_Trader'
P318L121_MERCHANT_POSITION = (36, 170)
P318L121_INVENTORY_REFERENCE = 'inv019_jeveler'
P318L121_SELLER_OWNER_KEY = 195
P166L194_MERCHANT_PERSON_ID = 'L50.P166_Varuh'
P166L194_MERCHANT_POSITION = (19, 50)
P166L194_INVENTORY_REFERENCE = 'inv009_armor_trader'
P166L194_SELLER_OWNER_KEY = 196
P876L21_MERCHANT_PERSON_ID = 'L0.P876_Old_wizard'
P876L21_MERCHANT_POSITION = (185, 157)
P876L21_INVENTORY_REFERENCE = 'inv020_caster_trader'
P876L21_SELLER_OWNER_KEY = 197
P696L21_MERCHANT_PERSON_ID = 'L0.P696_citizen9'
P696L21_MERCHANT_POSITION = (264, 197)
P696L21_INVENTORY_REFERENCE = 'inv013_barman'
P696L21_SELLER_OWNER_KEY = 198
P777L11_MERCHANT_PERSON_ID = 'L0.P777_sister1'
P777L11_MERCHANT_POSITION = (62, 167)
P777L11_INVENTORY_REFERENCE = 'inv013_barman'
P777L11_SELLER_OWNER_KEY = 199
P584L62_MERCHANT_PERSON_ID = 'L7.P584_Karav_4Caravaner2'
P584L62_MERCHANT_POSITION = (185, 36)
P584L62_INVENTORY_REFERENCE = 'inv008_weapon_trader'
P584L62_SELLER_OWNER_KEY = 200
P543L141_MERCHANT_PERSON_ID = 'L10.P543_Anarchists_Agent'
P543L141_MERCHANT_POSITION = (120, 89)
P543L141_INVENTORY_REFERENCE = 'inv019_alchemist_trader'
P543L141_SELLER_OWNER_KEY = 201
P787L33_MERCHANT_PERSON_ID = 'L0.P787_lekar5'
P787L33_MERCHANT_POSITION = (234, 330)
P787L33_INVENTORY_REFERENCE = 'inv019_alchemist_trader'
P787L33_SELLER_OWNER_KEY = 202
P231L42_MERCHANT_PERSON_ID = 'L42.P231_Old_Man'
P231L42_MERCHANT_POSITION = (102, 43)
P231L42_INVENTORY_REFERENCE = 'inv019_jeveler'
P231L42_SELLER_OWNER_KEY = 203
P654L33_MERCHANT_PERSON_ID = 'L0.P654_spelltraider1'
P654L33_MERCHANT_POSITION = (190, 265)
P654L33_INVENTORY_REFERENCE = 'inv019_jeveler'
P654L33_SELLER_OWNER_KEY = 204
P787L72_MERCHANT_PERSON_ID = 'L0.P787_lekar5'
P787L72_MERCHANT_POSITION = (154, 255)
P787L72_INVENTORY_REFERENCE = 'inv019_alchemist_trader'
P787L72_SELLER_OWNER_KEY = 205
P729L422_MERCHANT_PERSON_ID = 'L0.P729_smith2'
P729L422_MERCHANT_POSITION = (28, 48)
P729L422_INVENTORY_REFERENCE = 'inv008_weapon_trader'
P729L422_SELLER_OWNER_KEY = 206
P570L42_MERCHANT_PERSON_ID = 'L0.P570_Marvia_civil2'
P570L42_MERCHANT_POSITION = (70, 61)
P570L42_INVENTORY_REFERENCE = 'inv009_armor_trader'
P570L42_SELLER_OWNER_KEY = 207
P348L421_MERCHANT_PERSON_ID = 'L3_2.P348_Marvian_Tipograf3'
P348L421_MERCHANT_POSITION = (79, 63)
P348L421_INVENTORY_REFERENCE = 'inv020_caster_trader'
P348L421_SELLER_OWNER_KEY = 208
P677L52_MERCHANT_PERSON_ID = 'L0.P677_citizen3'
P677L52_MERCHANT_POSITION = (156, 139)
P677L52_INVENTORY_REFERENCE = 'inv019_alchemist_trader'
P677L52_SELLER_OWNER_KEY = 209
P675L62_MERCHANT_PERSON_ID = 'L0.P675_citizen1'
P675L62_MERCHANT_POSITION = (223, 52)
P675L62_INVENTORY_REFERENCE = 'inv019_jeveler'
P675L62_SELLER_OWNER_KEY = 210
P648L62_MERCHANT_PERSON_ID = 'L0.P648_monk1'
P648L62_MERCHANT_POSITION = (114, 211)
P648L62_INVENTORY_REFERENCE = 'inv019_alchemist_trader'
P648L62_SELLER_OWNER_KEY = 211
P708L72_MERCHANT_PERSON_ID = 'L0.P708_richwoman5'
P708L72_MERCHANT_POSITION = (203, 226)
P708L72_INVENTORY_REFERENCE = 'inv019_jeveler'
P708L72_SELLER_OWNER_KEY = 212
P648L91_MERCHANT_PERSON_ID = 'L0.P648_monk1'
P648L91_MERCHANT_POSITION = (81, 35)
P648L91_INVENTORY_REFERENCE = 'inv019_alchemist_trader'
P648L91_SELLER_OWNER_KEY = 213
P671L92_MERCHANT_PERSON_ID = 'L0.P671_caravaner2'
P671L92_MERCHANT_POSITION = (16, 92)
P671L92_INVENTORY_REFERENCE = 'inv013_barman'
P671L92_SELLER_OWNER_KEY = 214
P174L921_MERCHANT_PERSON_ID = 'L7_2.P174_Documents_Maker'
P174L921_MERCHANT_POSITION = (149, 120)
P174L921_INVENTORY_REFERENCE = 'inv013_barman'
P174L921_SELLER_OWNER_KEY = 215
P589L21_MERCHANT_PERSON_ID = 'L2.P589_Kor_AferistFriend'
P589L21_MERCHANT_POSITION = (149, 126)
P589L21_INVENTORY_REFERENCE = 'inv019_jeveler'
P589L21_SELLER_OWNER_KEY = 216
P324L19_MERCHANT_PERSON_ID = 'L0.P324_Bugs_Traders_Concurent1'
P324L19_MERCHANT_POSITION = (253, 120)
P324L19_INVENTORY_REFERENCE = 'inv019_jeveler'
P324L19_SELLER_OWNER_KEY = 217
P167L53_MERCHANT_PERSON_ID = 'L53_2.P167_Smith_Hermit'
P167L53_MERCHANT_POSITION = (24, 69)
P167L53_INVENTORY_REFERENCE = 'inv008_weapon_trader'
P167L53_SELLER_OWNER_KEY = 218
P418L122_MERCHANT_PERSON_ID = 'L7_2.P418_Prolem_Ustranitel'
P418L122_MERCHANT_POSITION = (146, 117)
P418L122_INVENTORY_REFERENCE = 'inv013_barman'
P418L122_SELLER_OWNER_KEY = 219
P114L192_MERCHANT_PERSON_ID = 'L62.P114_Volkodlak_Human'
P114L192_MERCHANT_POSITION = (52, 41)
P114L192_INVENTORY_REFERENCE = 'inv013_barman'
P114L192_SELLER_OWNER_KEY = 220
P570L122_MERCHANT_PERSON_ID = 'L0.P570_Marvia_civil2'
P570L122_MERCHANT_POSITION = (39, 51)
P570L122_INVENTORY_REFERENCE = 'inv013_barman'
P570L122_SELLER_OWNER_KEY = 221
P74L221_MERCHANT_PERSON_ID = 'L2_2.P74_Piven'
P74L221_MERCHANT_POSITION = (134, 58)
P74L221_INVENTORY_REFERENCE = 'inv013_barman'
P74L221_SELLER_OWNER_KEY = 222
P88L312_MERCHANT_PERSON_ID = 'L3.P88_Ra_Town_Jeveler'
P88L312_MERCHANT_POSITION = (53, 40)
P88L312_INVENTORY_REFERENCE = 'inv019_jeveler'
P88L312_SELLER_OWNER_KEY = 223
P231L421_MERCHANT_PERSON_ID = 'L42.P231_Old_Man'
P231L421_MERCHANT_POSITION = (47, 45)
P231L421_INVENTORY_REFERENCE = 'inv013_barman'
P231L421_SELLER_OWNER_KEY = 224
P567L721_MERCHANT_PERSON_ID = 'L9.P567_Baloon_Trader'
P567L721_MERCHANT_POSITION = (34, 54)
P567L721_INVENTORY_REFERENCE = 'inv013_barman'
P567L721_SELLER_OWNER_KEY = 225
P567L92_MERCHANT_PERSON_ID = 'L9.P567_Baloon_Trader'
P567L92_MERCHANT_POSITION = (185, 160)
P567L92_INVENTORY_REFERENCE = 'inv020_caster_trader'
P567L92_SELLER_OWNER_KEY = 226
# Merchant identity registry for generated/save-derived terminal trade.
# Seller owner keys for non-Gryn merchants are explicit builder inputs
# (runtime owner ids are unstable and never joined on); the Gryn entry
# is the captured pair identity. 'gryn' also admits the captured pair.
MERCHANT_REGISTRY = {
    'gryn': {'person_id': TRADE_MERCHANT_PERSON_ID,
             'position': TRADE_MERCHANT_POSITION,
             'inventory_reference': TRADE_INVENTORY_REFERENCE,
             'seller_owner_key': TRADE_SELLER_OWNER_KEY},
    'p662': {'person_id': P662_MERCHANT_PERSON_ID,
             'position': P662_MERCHANT_POSITION,
             'inventory_reference': P662_INVENTORY_REFERENCE,
             'seller_owner_key': P662_SELLER_OWNER_KEY},
    'p707': {'person_id': P707_MERCHANT_PERSON_ID,
             'position': P707_MERCHANT_POSITION,
             'inventory_reference': P707_INVENTORY_REFERENCE,
             'seller_owner_key': P707_SELLER_OWNER_KEY},
    'p655': {'person_id': P655_MERCHANT_PERSON_ID,
             'position': P655_MERCHANT_POSITION,
             'inventory_reference': P655_INVENTORY_REFERENCE,
             'seller_owner_key': P655_SELLER_OWNER_KEY},
    'p448': {'person_id': P448_MERCHANT_PERSON_ID,
             'position': P448_MERCHANT_POSITION,
             'inventory_reference': P448_INVENTORY_REFERENCE,
             'seller_owner_key': P448_SELLER_OWNER_KEY},
    'p711': {'person_id': P711_MERCHANT_PERSON_ID,
             'position': P711_MERCHANT_POSITION,
             'inventory_reference': P711_INVENTORY_REFERENCE,
             'seller_owner_key': P711_SELLER_OWNER_KEY},
    'p55': {'person_id': P55_MERCHANT_PERSON_ID,
            'position': P55_MERCHANT_POSITION,
            'inventory_reference': P55_INVENTORY_REFERENCE,
            'seller_owner_key': P55_SELLER_OWNER_KEY,
            'chunk': P55_SAVE_CHUNK, 'level': 'l2_1'},
    'p56': {'person_id': P56_MERCHANT_PERSON_ID,
            'position': P56_MERCHANT_POSITION,
            'inventory_reference': P56_INVENTORY_REFERENCE,
            'seller_owner_key': P56_SELLER_OWNER_KEY,
            'chunk': 'L2_1', 'level': 'l2_1'},
    'p57': {'person_id': P57_MERCHANT_PERSON_ID,
            'position': P57_MERCHANT_POSITION,
            'inventory_reference': P57_INVENTORY_REFERENCE,
            'seller_owner_key': P57_SELLER_OWNER_KEY,
            'chunk': 'L2_1', 'level': 'l2_1'},
    'p353': {'person_id': P353_MERCHANT_PERSON_ID,
             'position': P353_MERCHANT_POSITION,
             'inventory_reference': P353_INVENTORY_REFERENCE,
             'seller_owner_key': P353_SELLER_OWNER_KEY,
             'chunk': 'L2_1', 'level': 'l2_1'},
    'p725': {'person_id': P725_MERCHANT_PERSON_ID,
             'position': P725_MERCHANT_POSITION,
             'inventory_reference': P725_INVENTORY_REFERENCE,
             'seller_owner_key': P725_SELLER_OWNER_KEY,
             'chunk': 'L3_3', 'level': 'l3_3'},
    'p654': {'person_id': P654_MERCHANT_PERSON_ID,
             'position': P654_MERCHANT_POSITION,
             'inventory_reference': P654_INVENTORY_REFERENCE,
             'seller_owner_key': P654_SELLER_OWNER_KEY,
             'chunk': 'L3_3', 'level': 'l3_3'},
    'p707l7': {'person_id': P707L7_MERCHANT_PERSON_ID,
               'position': P707L7_MERCHANT_POSITION,
               'inventory_reference': P707L7_INVENTORY_REFERENCE,
               'seller_owner_key': P707L7_SELLER_OWNER_KEY,
               'chunk': 'L7_2', 'level': 'l7_2'},
    'p662l4': {'person_id': P662L4_MERCHANT_PERSON_ID,
               'position': P662L4_MERCHANT_POSITION,
               'inventory_reference': P662L4_INVENTORY_REFERENCE,
               'seller_owner_key': P662L4_SELLER_OWNER_KEY,
               'chunk': 'L4_1', 'level': 'l4_1'},
    'p735': {'person_id': P735_MERCHANT_PERSON_ID,
             'position': P735_MERCHANT_POSITION,
             'inventory_reference': P735_INVENTORY_REFERENCE,
             'seller_owner_key': P735_SELLER_OWNER_KEY,
             'chunk': 'L7_1', 'level': 'l7_1'},
    'p725l7': {'person_id': P725L7_MERCHANT_PERSON_ID,
               'position': P725L7_MERCHANT_POSITION,
               'inventory_reference': P725L7_INVENTORY_REFERENCE,
               'seller_owner_key': P725L7_SELLER_OWNER_KEY,
               'chunk': 'L7_2', 'level': 'l7_2'},
    'p654l4': {'person_id': P654L4_MERCHANT_PERSON_ID,
               'position': P654L4_MERCHANT_POSITION,
               'inventory_reference': P654L4_INVENTORY_REFERENCE,
               'seller_owner_key': P654L4_SELLER_OWNER_KEY,
               'chunk': 'L4_1', 'level': 'l4_1'},
    'p662l5': {'person_id': P662L5_MERCHANT_PERSON_ID,
               'position': P662L5_MERCHANT_POSITION,
               'inventory_reference': P662L5_INVENTORY_REFERENCE,
               'seller_owner_key': P662L5_SELLER_OWNER_KEY,
               'chunk': 'L5_1', 'level': 'l5_1'},
    'p662l3': {'person_id': P662L3_MERCHANT_PERSON_ID,
               'position': P662L3_MERCHANT_POSITION,
               'inventory_reference': P662L3_INVENTORY_REFERENCE,
               'seller_owner_key': P662L3_SELLER_OWNER_KEY,
               'chunk': 'L3_2', 'level': 'l3_2'},
    'p707l11': {'person_id': P707L11_MERCHANT_PERSON_ID,
                'position': P707L11_MERCHANT_POSITION,
                'inventory_reference': P707L11_INVENTORY_REFERENCE,
                'seller_owner_key': P707L11_SELLER_OWNER_KEY,
                'chunk': 'L11_1', 'level': 'l11_1'},
    'p736': {'person_id': P736_MERCHANT_PERSON_ID,
             'position': P736_MERCHANT_POSITION,
             'inventory_reference': P736_INVENTORY_REFERENCE,
             'seller_owner_key': P736_SELLER_OWNER_KEY,
             'chunk': 'L10_2', 'level': 'l10_2'},
    'p448l10': {'person_id': P448L10_MERCHANT_PERSON_ID,
                'position': P448L10_MERCHANT_POSITION,
                'inventory_reference': P448L10_INVENTORY_REFERENCE,
                'seller_owner_key': P448L10_SELLER_OWNER_KEY,
                'chunk': 'L10_2', 'level': 'l10_2'},
    'p725l11': {'person_id': P725L11_MERCHANT_PERSON_ID,
                'position': P725L11_MERCHANT_POSITION,
                'inventory_reference': P725L11_INVENTORY_REFERENCE,
                'seller_owner_key': P725L11_SELLER_OWNER_KEY,
                'chunk': 'L11_2', 'level': 'l11_2'},
    'p662l11': {'person_id': P662L11_MERCHANT_PERSON_ID,
                'position': P662L11_MERCHANT_POSITION,
                'inventory_reference': P662L11_INVENTORY_REFERENCE,
                'seller_owner_key': P662L11_SELLER_OWNER_KEY,
                'chunk': 'L11_2', 'level': 'l11_2'},
    'p707l13': {'person_id': P707L13_MERCHANT_PERSON_ID,
                'position': P707L13_MERCHANT_POSITION,
                'inventory_reference': P707L13_INVENTORY_REFERENCE,
                'seller_owner_key': P707L13_SELLER_OWNER_KEY,
                'chunk': 'L13_1', 'level': 'l13_1'},
    'p735l12': {'person_id': P735L12_MERCHANT_PERSON_ID,
                'position': P735L12_MERCHANT_POSITION,
                'inventory_reference': P735L12_INVENTORY_REFERENCE,
                'seller_owner_key': P735L12_SELLER_OWNER_KEY,
                'chunk': 'L12_1', 'level': 'l12_1'},
    'p662l12': {'person_id': P662L12_MERCHANT_PERSON_ID,
                'position': P662L12_MERCHANT_POSITION,
                'inventory_reference': P662L12_INVENTORY_REFERENCE,
                'seller_owner_key': P662L12_SELLER_OWNER_KEY,
                'chunk': 'L12_1', 'level': 'l12_1'},
    'p736l14': {'person_id': P736L14_MERCHANT_PERSON_ID,
                'position': P736L14_MERCHANT_POSITION,
                'inventory_reference': P736L14_INVENTORY_REFERENCE,
                'seller_owner_key': P736L14_SELLER_OWNER_KEY,
                'chunk': 'L14_1', 'level': 'l14_1'},
    'p388l14': {'person_id': P388L14_MERCHANT_PERSON_ID,
                'position': P388L14_MERCHANT_POSITION,
                'inventory_reference': P388L14_INVENTORY_REFERENCE,
                'seller_owner_key': P388L14_SELLER_OWNER_KEY,
                'chunk': 'L14_2', 'level': 'l14_2'},
    'p707l6': {'person_id': P707L6_MERCHANT_PERSON_ID,
               'position': P707L6_MERCHANT_POSITION,
               'inventory_reference': P707L6_INVENTORY_REFERENCE,
               'seller_owner_key': P707L6_SELLER_OWNER_KEY,
               'chunk': 'L6_2', 'level': 'l6_2'},
    'p448l9': {'person_id': P448L9_MERCHANT_PERSON_ID,
               'position': P448L9_MERCHANT_POSITION,
               'inventory_reference': P448L9_INVENTORY_REFERENCE,
               'seller_owner_key': P448L9_SELLER_OWNER_KEY,
               'chunk': 'L9_1', 'level': 'l9_1'},
    'p448l92': {'person_id': P448L92_MERCHANT_PERSON_ID,
                'position': P448L92_MERCHANT_POSITION,
                'inventory_reference': P448L92_INVENTORY_REFERENCE,
                'seller_owner_key': P448L92_SELLER_OWNER_KEY,
                'chunk': 'L9_2', 'level': 'l9_2'},
    'p655l9': {'person_id': P655L9_MERCHANT_PERSON_ID,
               'position': P655L9_MERCHANT_POSITION,
               'inventory_reference': P655L9_INVENTORY_REFERENCE,
               'seller_owner_key': P655L9_SELLER_OWNER_KEY,
               'chunk': 'L9_2', 'level': 'l9_2'},
    'p725l42': {'person_id': P725L42_MERCHANT_PERSON_ID,
                'position': P725L42_MERCHANT_POSITION,
                'inventory_reference': P725L42_INVENTORY_REFERENCE,
                'seller_owner_key': P725L42_SELLER_OWNER_KEY,
                'chunk': 'L4_2_2', 'level': 'l4_2_2'},
    'p725l10': {'person_id': P725L10_MERCHANT_PERSON_ID,
                'position': P725L10_MERCHANT_POSITION,
                'inventory_reference': P725L10_INVENTORY_REFERENCE,
                'seller_owner_key': P725L10_SELLER_OWNER_KEY,
                'chunk': 'L10_1_1', 'level': 'l10_1_1'},
    'p736l7': {'person_id': P736L7_MERCHANT_PERSON_ID,
               'position': P736L7_MERCHANT_POSITION,
               'inventory_reference': P736L7_INVENTORY_REFERENCE,
               'seller_owner_key': P736L7_SELLER_OWNER_KEY,
               'chunk': 'L7_1', 'level': 'l7_1'},
    'p654l7': {'person_id': P654L7_MERCHANT_PERSON_ID,
               'position': P654L7_MERCHANT_POSITION,
               'inventory_reference': P654L7_INVENTORY_REFERENCE,
               'seller_owner_key': P654L7_SELLER_OWNER_KEY,
               'chunk': 'L7_1', 'level': 'l7_1'},
    'p654l6': {'person_id': P654L6_MERCHANT_PERSON_ID,
               'position': P654L6_MERCHANT_POSITION,
               'inventory_reference': P654L6_INVENTORY_REFERENCE,
               'seller_owner_key': P654L6_SELLER_OWNER_KEY,
               'chunk': 'L6_1', 'level': 'l6_1'},
    'p662l33': {'person_id': P662L33_MERCHANT_PERSON_ID,
                'position': P662L33_MERCHANT_POSITION,
                'inventory_reference': P662L33_INVENTORY_REFERENCE,
                'seller_owner_key': P662L33_SELLER_OWNER_KEY,
                'chunk': 'L3_3', 'level': 'l3_3'},
    'p716l5': {'person_id': P716L5_MERCHANT_PERSON_ID,
               'position': P716L5_MERCHANT_POSITION,
               'inventory_reference': P716L5_INVENTORY_REFERENCE,
               'seller_owner_key': P716L5_SELLER_OWNER_KEY,
               'chunk': 'L5_1', 'level': 'l5_1'},
    'p716l7': {'person_id': P716L7_MERCHANT_PERSON_ID,
               'position': P716L7_MERCHANT_POSITION,
               'inventory_reference': P716L7_INVENTORY_REFERENCE,
               'seller_owner_key': P716L7_SELLER_OWNER_KEY,
               'chunk': 'L7_2', 'level': 'l7_2'},
    'p662l111': {'person_id': P662L111_MERCHANT_PERSON_ID,
                 'position': P662L111_MERCHANT_POSITION,
                 'inventory_reference': P662L111_INVENTORY_REFERENCE,
                 'seller_owner_key': P662L111_SELLER_OWNER_KEY,
                 'chunk': 'L11_1', 'level': 'l11_1'},
    'p661l6': {'person_id': P661L6_MERCHANT_PERSON_ID,
               'position': P661L6_MERCHANT_POSITION,
               'inventory_reference': P661L6_INVENTORY_REFERENCE,
               'seller_owner_key': P661L6_SELLER_OWNER_KEY,
               'chunk': 'L6_1', 'level': 'l6_1'},
    'p716l112': {'person_id': P716L112_MERCHANT_PERSON_ID,
                 'position': P716L112_MERCHANT_POSITION,
                 'inventory_reference': P716L112_INVENTORY_REFERENCE,
                 'seller_owner_key': P716L112_SELLER_OWNER_KEY,
                 'chunk': 'L11_2', 'level': 'l11_2'},
    'p300l4': {'person_id': P300L4_MERCHANT_PERSON_ID,
               'position': P300L4_MERCHANT_POSITION,
               'inventory_reference': P300L4_INVENTORY_REFERENCE,
               'seller_owner_key': P300L4_SELLER_OWNER_KEY,
               'chunk': 'L4_1', 'level': 'l4_1'},
    'p472l10': {'person_id': P472L10_MERCHANT_PERSON_ID,
                'position': P472L10_MERCHANT_POSITION,
                'inventory_reference': P472L10_INVENTORY_REFERENCE,
                'seller_owner_key': P472L10_SELLER_OWNER_KEY,
                'chunk': 'L10_2', 'level': 'l10_2'},
    'p517l13': {'person_id': P517L13_MERCHANT_PERSON_ID,
                'position': P517L13_MERCHANT_POSITION,
                'inventory_reference': P517L13_INVENTORY_REFERENCE,
                'seller_owner_key': P517L13_SELLER_OWNER_KEY,
                'chunk': 'L13_1', 'level': 'l13_1'},
    'p517l14': {'person_id': P517L14_MERCHANT_PERSON_ID,
                'position': P517L14_MERCHANT_POSITION,
                'inventory_reference': P517L14_INVENTORY_REFERENCE,
                'seller_owner_key': P517L14_SELLER_OWNER_KEY,
                'chunk': 'L14_2', 'level': 'l14_2'},
    'p195l6': {'person_id': P195L6_MERCHANT_PERSON_ID,
               'position': P195L6_MERCHANT_POSITION,
               'inventory_reference': P195L6_INVENTORY_REFERENCE,
               'seller_owner_key': P195L6_SELLER_OWNER_KEY,
               'chunk': 'L6_1', 'level': 'l6_1'},
    'p447l9': {'person_id': P447L9_MERCHANT_PERSON_ID,
               'position': P447L9_MERCHANT_POSITION,
               'inventory_reference': P447L9_INVENTORY_REFERENCE,
               'seller_owner_key': P447L9_SELLER_OWNER_KEY,
               'chunk': 'L9_2', 'level': 'l9_2'},
    'p779l123': {'person_id': P779L123_MERCHANT_PERSON_ID,
                 'position': P779L123_MERCHANT_POSITION,
                 'inventory_reference': P779L123_INVENTORY_REFERENCE,
                 'seller_owner_key': P779L123_SELLER_OWNER_KEY,
                 'chunk': 'L12_3', 'level': 'l12_3'},
    'p779l52': {'person_id': P779L52_MERCHANT_PERSON_ID,
                'position': P779L52_MERCHANT_POSITION,
                'inventory_reference': P779L52_INVENTORY_REFERENCE,
                'seller_owner_key': P779L52_SELLER_OWNER_KEY,
                'chunk': 'L5_2', 'level': 'l5_2'},
    'p779l62': {'person_id': P779L62_MERCHANT_PERSON_ID,
                'position': P779L62_MERCHANT_POSITION,
                'inventory_reference': P779L62_INVENTORY_REFERENCE,
                'seller_owner_key': P779L62_SELLER_OWNER_KEY,
                'chunk': 'L6_2', 'level': 'l6_2'},
    'p526l14': {'person_id': P526L14_MERCHANT_PERSON_ID,
                'position': P526L14_MERCHANT_POSITION,
                'inventory_reference': P526L14_INVENTORY_REFERENCE,
                'seller_owner_key': P526L14_SELLER_OWNER_KEY,
                'chunk': 'L14_1', 'level': 'l14_1'},
    'p166l10': {'person_id': P166L10_MERCHANT_PERSON_ID,
                'position': P166L10_MERCHANT_POSITION,
                'inventory_reference': P166L10_INVENTORY_REFERENCE,
                'seller_owner_key': P166L10_SELLER_OWNER_KEY,
                'chunk': 'L10_2', 'level': 'l10_2'},
    'p724l11': {'person_id': P724L11_MERCHANT_PERSON_ID,
                'position': P724L11_MERCHANT_POSITION,
                'inventory_reference': P724L11_INVENTORY_REFERENCE,
                'seller_owner_key': P724L11_SELLER_OWNER_KEY,
                'chunk': 'L11_1', 'level': 'l11_1'},
    'p617l112': {'person_id': P617L112_MERCHANT_PERSON_ID,
                 'position': P617L112_MERCHANT_POSITION,
                 'inventory_reference': P617L112_INVENTORY_REFERENCE,
                 'seller_owner_key': P617L112_SELLER_OWNER_KEY,
                 'chunk': 'L11_2', 'level': 'l11_2'},
    'p318l121': {'person_id': P318L121_MERCHANT_PERSON_ID,
                 'position': P318L121_MERCHANT_POSITION,
                 'inventory_reference': P318L121_INVENTORY_REFERENCE,
                 'seller_owner_key': P318L121_SELLER_OWNER_KEY,
                 'chunk': 'L12_1', 'level': 'l12_1'},
    'p166l194': {'person_id': P166L194_MERCHANT_PERSON_ID,
                 'position': P166L194_MERCHANT_POSITION,
                 'inventory_reference': P166L194_INVENTORY_REFERENCE,
                 'seller_owner_key': P166L194_SELLER_OWNER_KEY,
                 'chunk': 'L19_4', 'level': 'l19_4'},
    'p876l21': {'person_id': P876L21_MERCHANT_PERSON_ID,
                'position': P876L21_MERCHANT_POSITION,
                'inventory_reference': P876L21_INVENTORY_REFERENCE,
                'seller_owner_key': P876L21_SELLER_OWNER_KEY,
                'chunk': 'L2_1', 'level': 'l2_1'},
    'p696l21': {'person_id': P696L21_MERCHANT_PERSON_ID,
                'position': P696L21_MERCHANT_POSITION,
                'inventory_reference': P696L21_INVENTORY_REFERENCE,
                'seller_owner_key': P696L21_SELLER_OWNER_KEY,
                'chunk': 'L2_1', 'level': 'l2_1'},
    'p777l11': {'person_id': P777L11_MERCHANT_PERSON_ID,
                'position': P777L11_MERCHANT_POSITION,
                'inventory_reference': P777L11_INVENTORY_REFERENCE,
                'seller_owner_key': P777L11_SELLER_OWNER_KEY,
                'chunk': 'L11_1', 'level': 'l11_1'},
    'p584l62': {'person_id': P584L62_MERCHANT_PERSON_ID,
                'position': P584L62_MERCHANT_POSITION,
                'inventory_reference': P584L62_INVENTORY_REFERENCE,
                'seller_owner_key': P584L62_SELLER_OWNER_KEY,
                'chunk': 'L6_2', 'level': 'l6_2'},
    'p543l141': {'person_id': P543L141_MERCHANT_PERSON_ID,
                 'position': P543L141_MERCHANT_POSITION,
                 'inventory_reference': P543L141_INVENTORY_REFERENCE,
                 'seller_owner_key': P543L141_SELLER_OWNER_KEY,
                 'chunk': 'L14_1', 'level': 'l14_1'},
    'p787l33': {'person_id': P787L33_MERCHANT_PERSON_ID,
                'position': P787L33_MERCHANT_POSITION,
                'inventory_reference': P787L33_INVENTORY_REFERENCE,
                'seller_owner_key': P787L33_SELLER_OWNER_KEY,
                'chunk': 'L3_3', 'level': 'l3_3'},
    'p231l42': {'person_id': P231L42_MERCHANT_PERSON_ID,
                'position': P231L42_MERCHANT_POSITION,
                'inventory_reference': P231L42_INVENTORY_REFERENCE,
                'seller_owner_key': P231L42_SELLER_OWNER_KEY,
                'chunk': 'L42', 'level': 'l42'},
    'p654l33': {'person_id': P654L33_MERCHANT_PERSON_ID,
                'position': P654L33_MERCHANT_POSITION,
                'inventory_reference': P654L33_INVENTORY_REFERENCE,
                'seller_owner_key': P654L33_SELLER_OWNER_KEY,
                'chunk': 'L3_3', 'level': 'l3_3'},
    'p787l72': {'person_id': P787L72_MERCHANT_PERSON_ID,
                'position': P787L72_MERCHANT_POSITION,
                'inventory_reference': P787L72_INVENTORY_REFERENCE,
                'seller_owner_key': P787L72_SELLER_OWNER_KEY,
                'chunk': 'L7_2', 'level': 'l7_2'},
    'p729l422': {'person_id': P729L422_MERCHANT_PERSON_ID,
                 'position': P729L422_MERCHANT_POSITION,
                 'inventory_reference': P729L422_INVENTORY_REFERENCE,
                 'seller_owner_key': P729L422_SELLER_OWNER_KEY,
                 'chunk': 'L4_2_2', 'level': 'l4_2_2'},
    'p570l42': {'person_id': P570L42_MERCHANT_PERSON_ID,
                'position': P570L42_MERCHANT_POSITION,
                'inventory_reference': P570L42_INVENTORY_REFERENCE,
                'seller_owner_key': P570L42_SELLER_OWNER_KEY,
                'chunk': 'L42', 'level': 'l42'},
    'p348l421': {'person_id': P348L421_MERCHANT_PERSON_ID,
                 'position': P348L421_MERCHANT_POSITION,
                 'inventory_reference': P348L421_INVENTORY_REFERENCE,
                 'seller_owner_key': P348L421_SELLER_OWNER_KEY,
                 'chunk': 'L42_1', 'level': 'l42_1'},
    'p677l52': {'person_id': P677L52_MERCHANT_PERSON_ID,
                'position': P677L52_MERCHANT_POSITION,
                'inventory_reference': P677L52_INVENTORY_REFERENCE,
                'seller_owner_key': P677L52_SELLER_OWNER_KEY,
                'chunk': 'L5_2', 'level': 'l5_2'},
    'p675l62': {'person_id': P675L62_MERCHANT_PERSON_ID,
                'position': P675L62_MERCHANT_POSITION,
                'inventory_reference': P675L62_INVENTORY_REFERENCE,
                'seller_owner_key': P675L62_SELLER_OWNER_KEY,
                'chunk': 'L6_2', 'level': 'l6_2'},
    'p648l62': {'person_id': P648L62_MERCHANT_PERSON_ID,
                'position': P648L62_MERCHANT_POSITION,
                'inventory_reference': P648L62_INVENTORY_REFERENCE,
                'seller_owner_key': P648L62_SELLER_OWNER_KEY,
                'chunk': 'L6_2', 'level': 'l6_2'},
    'p708l72': {'person_id': P708L72_MERCHANT_PERSON_ID,
                'position': P708L72_MERCHANT_POSITION,
                'inventory_reference': P708L72_INVENTORY_REFERENCE,
                'seller_owner_key': P708L72_SELLER_OWNER_KEY,
                'chunk': 'L7_2', 'level': 'l7_2'},
    'p648l91': {'person_id': P648L91_MERCHANT_PERSON_ID,
                'position': P648L91_MERCHANT_POSITION,
                'inventory_reference': P648L91_INVENTORY_REFERENCE,
                'seller_owner_key': P648L91_SELLER_OWNER_KEY,
                'chunk': 'L9_1', 'level': 'l9_1'},
    'p671l92': {'person_id': P671L92_MERCHANT_PERSON_ID,
                'position': P671L92_MERCHANT_POSITION,
                'inventory_reference': P671L92_INVENTORY_REFERENCE,
                'seller_owner_key': P671L92_SELLER_OWNER_KEY,
                'chunk': 'L9_2', 'level': 'l9_2'},
    'p174l921': {'person_id': P174L921_MERCHANT_PERSON_ID,
                 'position': P174L921_MERCHANT_POSITION,
                 'inventory_reference': P174L921_INVENTORY_REFERENCE,
                 'seller_owner_key': P174L921_SELLER_OWNER_KEY,
                 'chunk': 'L9_2_1', 'level': 'l9_2_1'},
    'p589l21': {'person_id': P589L21_MERCHANT_PERSON_ID,
                'position': P589L21_MERCHANT_POSITION,
                'inventory_reference': P589L21_INVENTORY_REFERENCE,
                'seller_owner_key': P589L21_SELLER_OWNER_KEY,
                'chunk': 'L2_1', 'level': 'l2_1'},
    'p324l19': {'person_id': P324L19_MERCHANT_PERSON_ID,
                'position': P324L19_MERCHANT_POSITION,
                'inventory_reference': P324L19_INVENTORY_REFERENCE,
                'seller_owner_key': P324L19_SELLER_OWNER_KEY,
                'chunk': 'L19', 'level': 'l19'},
    'p167l53': {'person_id': P167L53_MERCHANT_PERSON_ID,
                'position': P167L53_MERCHANT_POSITION,
                'inventory_reference': P167L53_INVENTORY_REFERENCE,
                'seller_owner_key': P167L53_SELLER_OWNER_KEY,
                'chunk': 'L53', 'level': 'l53'},
    'p418l122': {'person_id': P418L122_MERCHANT_PERSON_ID,
                 'position': P418L122_MERCHANT_POSITION,
                 'inventory_reference': P418L122_INVENTORY_REFERENCE,
                 'seller_owner_key': P418L122_SELLER_OWNER_KEY,
                 'chunk': 'L12_2_2', 'level': 'l12_2_2'},
    'p114l192': {'person_id': P114L192_MERCHANT_PERSON_ID,
                 'position': P114L192_MERCHANT_POSITION,
                 'inventory_reference': P114L192_INVENTORY_REFERENCE,
                 'seller_owner_key': P114L192_SELLER_OWNER_KEY,
                 'chunk': 'L19_2', 'level': 'l19_2'},
    'p570l122': {'person_id': P570L122_MERCHANT_PERSON_ID,
                 'position': P570L122_MERCHANT_POSITION,
                 'inventory_reference': P570L122_INVENTORY_REFERENCE,
                 'seller_owner_key': P570L122_SELLER_OWNER_KEY,
                 'chunk': 'L1_2_2', 'level': 'l1_2_2'},
    'p74l221': {'person_id': P74L221_MERCHANT_PERSON_ID,
                'position': P74L221_MERCHANT_POSITION,
                'inventory_reference': P74L221_INVENTORY_REFERENCE,
                'seller_owner_key': P74L221_SELLER_OWNER_KEY,
                'chunk': 'L2_2_1', 'level': 'l2_2_1'},
    'p88l312': {'person_id': P88L312_MERCHANT_PERSON_ID,
                'position': P88L312_MERCHANT_POSITION,
                'inventory_reference': P88L312_INVENTORY_REFERENCE,
                'seller_owner_key': P88L312_SELLER_OWNER_KEY,
                'chunk': 'L3_1_2', 'level': 'l3_1_2'},
    'p231l421': {'person_id': P231L421_MERCHANT_PERSON_ID,
                 'position': P231L421_MERCHANT_POSITION,
                 'inventory_reference': P231L421_INVENTORY_REFERENCE,
                 'seller_owner_key': P231L421_SELLER_OWNER_KEY,
                 'chunk': 'L42_1', 'level': 'l42_1'},
    'p567l721': {'person_id': P567L721_MERCHANT_PERSON_ID,
                 'position': P567L721_MERCHANT_POSITION,
                 'inventory_reference': P567L721_INVENTORY_REFERENCE,
                 'seller_owner_key': P567L721_SELLER_OWNER_KEY,
                 'chunk': 'L7_2_1', 'level': 'l7_2_1'},
    'p567l92': {'person_id': P567L92_MERCHANT_PERSON_ID,
                'position': P567L92_MERCHANT_POSITION,
                'inventory_reference': P567L92_INVENTORY_REFERENCE,
                'seller_owner_key': P567L92_SELLER_OWNER_KEY,
                'chunk': 'L9_2', 'level': 'l9_2'},
}
# Save chunk and session level per merchant (defaults: the L1_2 traders).
for _entry in MERCHANT_REGISTRY.values():
    _entry.setdefault('chunk', 'L1_2')
    _entry.setdefault('level', 'l1_2')


def _party_from_dict(document, label):
    data = _object(document.get(label), label)
    wallet = _object(data.get('wallet'), '%s wallet' % label)
    ids = data.get('inventory_instance_ids')
    if not isinstance(ids, list):
        raise TradeSnapshotError('%s inventory ids must be a list' % label)
    inventory_ids = tuple(_uint(value, '%s inventory id' % label)
                          for value in ids)
    if (not inventory_ids or len(set(inventory_ids)) != len(inventory_ids)
            or any(value == 0 for value in inventory_ids)):
        raise TradeSnapshotError('%s inventory ids must be non-zero and unique'
                                 % label)
    capacity = _uint(data.get('capacity'), '%s capacity' % label, 65535)
    if capacity == 0 or len(inventory_ids) > capacity:
        raise TradeSnapshotError('%s occupancy exceeds its capacity' % label)
    wallet_id = _uint(wallet.get('instance_id'), '%s wallet id' % label)
    wallet_reference = _uint(wallet.get('reference'),
                             '%s wallet reference' % label)
    money = _uint(wallet.get('amount'), '%s wallet amount' % label)
    if wallet_id not in inventory_ids or wallet_reference != 812:
        raise TradeSnapshotError('%s wallet does not bind currency UID 812'
                                 % label)
    raw_rows = data.get('known_items')
    if not isinstance(raw_rows, list):
        raise TradeSnapshotError('%s known items must be a list' % label)
    rows = []
    for index, raw in enumerate(raw_rows):
        raw = _object(raw, '%s known item %d' % (label, index))
        row = TradeOwnedRecord(
            _uint(raw.get('instance_id'), '%s item id' % label),
            _uint(raw.get('reference'), '%s item reference' % label),
            _uint(raw.get('amount'), '%s item amount' % label))
        if row.instance_id == 0 or row.amount == 0:
            raise TradeSnapshotError('%s known item id/amount must be non-zero'
                                     % label)
        if row.instance_id not in inventory_ids:
            raise TradeSnapshotError('%s known item is outside its inventory'
                                     % label)
        rows.append(row)
    if len({row.instance_id for row in rows}) != len(rows):
        raise TradeSnapshotError('%s known item ids must be unique' % label)
    wallet_rows = [row for row in rows if row.instance_id == wallet_id]
    if (len(wallet_rows) != 1 or wallet_rows[0].reference != wallet_reference
            or wallet_rows[0].amount != money):
        raise TradeSnapshotError('%s wallet row disagrees with its balance'
                                 % label)
    complete = data.get('complete_inventory')
    if not isinstance(complete, bool):
        raise TradeSnapshotError('%s complete_inventory must be boolean'
                                 % label)
    if complete and set(row.instance_id for row in rows) != set(inventory_ids):
        raise TradeSnapshotError('%s complete inventory has unknown rows'
                                 % label)
    return TradeParty(
        _uint(data.get('owner_key'), '%s owner key' % label), capacity,
        inventory_ids, wallet_id, wallet_reference, money,
        tuple(rows), complete)


def _current_instances_from_dict(raw_list, buyer, seller, seller_exclusive):
    raw_instances = raw_list
    if not isinstance(raw_instances, list) or not raw_instances:
        raise TradeSnapshotError('current_instances must contain a captured instance')
    instances = []
    for index, raw in enumerate(raw_instances):
        raw = _object(raw, 'current instance %d' % index)
        effects = raw.get('effects')
        if not isinstance(effects, list):
            raise TradeSnapshotError('current instance effects must be a list')
        item = TradeItemInstance(
            _uint(raw.get('instance_id'), 'current instance id'),
            _uint(raw.get('reference'), 'current item reference'),
            _uint(raw.get('kind'), 'current item kind'),
            _uint(raw.get('base_price'), 'current item base price'),
            _uint(raw.get('raw_flags'), 'current item raw flags'),
            _uint(raw.get('amount'), 'current item amount'),
            _uint(raw.get('durability'), 'current item durability', 100),
            _uint(raw.get('modifier_count'), 'current item modifier count', 64),
            tuple(json.dumps(effect, sort_keys=True, ensure_ascii=False)
                  for effect in effects),
            _text(raw.get('technical_name'), 'current item technical name'))
        if item.instance_id == 0 or item.amount != 1:
            raise TradeSnapshotError(
                'only a captured singleton instance is supported')
        if seller_exclusive:
            if (item.instance_id not in seller.inventory_ids
                    or item.instance_id in buyer.inventory_ids):
                raise TradeSnapshotError(
                    'current item instance is not exclusively seller-owned')
        elif ((item.instance_id in seller.inventory_ids)
                == (item.instance_id in buyer.inventory_ids)):
            raise TradeSnapshotError(
                'captured item instance is not owned by exactly one party')
        instances.append(item)
    for item in instances:
        if seller_exclusive:
            rows = seller.known_records
            context = 'seller'
        elif item.instance_id in buyer.inventory_ids:
            rows = buyer.known_records
            context = 'buyer'
        else:
            rows = seller.known_records
            context = 'seller'
        matches = [row for row in rows if row.instance_id == item.instance_id]
        if (len(matches) != 1
                or (matches[0].reference, matches[0].amount)
                != (item.reference, item.amount)):
            raise TradeSnapshotError(
                'captured item disagrees with the %s instance record' % context)
    if len({item.instance_id for item in instances}) != len(instances):
        raise TradeSnapshotError('current instance ids must be unique')
    return tuple(instances)


def _trade_receipt_from_dict(receipt):
    receipt = _object(receipt, 'trade receipt')
    fields = ('revision', 'instance_id', 'reference', 'quantity', 'unit_price',
              'total', 'buyer_before', 'buyer_after', 'seller_before',
              'seller_after')
    direction = receipt.get('direction', 'buy')
    if direction not in ('buy', 'sell'):
        raise TradeSnapshotError('trade receipt direction is unsupported')
    if set(receipt) != set(fields) | ({'direction'} if 'direction' in receipt else set()):
        raise TradeSnapshotError('trade receipt has an unsupported field set')
    clean = {name: _uint(receipt.get(name), 'trade receipt %s' % name)
             for name in fields}
    if direction == 'sell':
        clean['direction'] = 'sell'
    return clean

@dataclass(frozen=True)
class TradeSnapshot:
    merchant_person_id: str
    merchant_position: tuple[int, int]
    inventory_reference: str
    buyer: TradeParty
    seller: TradeParty
    instances: tuple[TradeItemInstance, ...]
    price_skill: int
    addon_mode: bool
    special_perks: int
    provenance: tuple[tuple[str, str], ...]
    revision: int = 0

    @classmethod
    def from_path(cls, path):
        path = Path(path)
        with path.open('rb') as stream:
            payload = stream.read(MAX_SNAPSHOT_BYTES + 1)
        if len(payload) > MAX_SNAPSHOT_BYTES:
            raise TradeSnapshotError('trade snapshot exceeds its bounded size')
        try:
            document = json.loads(payload.decode('utf-8'),
                                   object_pairs_hook=_unique_pairs)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise TradeSnapshotError('trade snapshot is not strict UTF-8 JSON') from exc
        return cls.from_dict(document)

    @classmethod
    def from_dict(cls, document):
        document = _object(document, 'trade snapshot')
        if _uint(document.get('schema'), 'trade snapshot schema', 1) != 1:
            raise TradeSnapshotError('trade snapshot schema must be 1')

        merchant = _object(document.get('merchant'), 'merchant')
        position = merchant.get('position')
        if (not isinstance(position, list) or len(position) != 2):
            raise TradeSnapshotError('merchant position must contain two coordinates')
        position = tuple(_uint(value, 'merchant position coordinate')
                         for value in position)

        buyer = _party_from_dict(document, 'buyer')
        seller = _party_from_dict(document, 'seller')
        if set(buyer.inventory_ids) & set(seller.inventory_ids):
            raise TradeSnapshotError('buyer and seller instance ids overlap')

        instances = _current_instances_from_dict(
            document.get('current_instances'), buyer, seller,
            seller_exclusive=True)

        price = _object(document.get('price_inputs'), 'price inputs')
        skill = _uint(price.get('price_skill'), 'price skill', 100)
        addon = price.get('addon_mode')
        if not isinstance(addon, bool):
            raise TradeSnapshotError('addon mode must be boolean')
        perks = _uint(price.get('special_perks'), 'special perks')
        source = _object(document.get('source_artifacts'), 'source artifacts')
        provenance = tuple(sorted(
            (_text(key, 'source artifact name'), _text(value, 'source artifact path'))
            for key, value in source.items()))
        if not provenance:
            raise TradeSnapshotError('source artifact provenance is required')
        return cls(
            _text(merchant.get('person_id'), 'merchant person id'), position,
            _text(merchant.get('inventory_reference'), 'inventory reference'),
            buyer, seller, tuple(instances), skill, addon, perks, provenance)

    @classmethod
    def from_post_purchase_dict(cls, document, receipt):
        """Rebuild a purchased market from a checkpoint document and its receipt."""
        document = _object(document, 'trade purchase market')
        if _uint(document.get('schema'), 'trade snapshot schema', 1) != 1:
            raise TradeSnapshotError('trade snapshot schema must be 1')
        merchant = _object(document.get('merchant'), 'merchant')
        position = merchant.get('position')
        if (not isinstance(position, list) or len(position) != 2):
            raise TradeSnapshotError('merchant position must contain two coordinates')
        position = tuple(_uint(value, 'merchant position coordinate')
                         for value in position)
        person_id = _text(merchant.get('person_id'), 'merchant person id')
        inventory_ref = _text(merchant.get('inventory_reference'),
                              'inventory reference')
        source = _object(document.get('source_artifacts'),
                         'source artifacts')
        buyer = _party_from_dict(document, 'buyer')
        seller = _party_from_dict(document, 'seller')
        gryn_id = (person_id == TRADE_MERCHANT_PERSON_ID
                   and position == TRADE_MERCHANT_POSITION
                   and inventory_ref == TRADE_INVENTORY_REFERENCE
                   and seller.owner_key == TRADE_SELLER_OWNER_KEY)
        registry_id = any(
            key != 'gryn'
            and person_id == entry['person_id']
            and position == entry['position']
            and inventory_ref == entry['inventory_reference']
            and seller.owner_key == entry['seller_owner_key']
            and ('generated_first_entry' in source
                 or 'save_person_inventory' in source)
            for key, entry in MERCHANT_REGISTRY.items())
        if buyer.owner_key != TRADE_BUYER_OWNER_KEY \
                or not (gryn_id or registry_id):
            raise TradeSnapshotError(
                'trade market is not a bounded purchase capture market')
        if set(buyer.inventory_ids) & set(seller.inventory_ids):
            raise TradeSnapshotError('buyer and seller instance ids overlap')
        instances = _current_instances_from_dict(
            document.get('current_instances'), buyer, seller,
            seller_exclusive=False)
        price = _object(document.get('price_inputs'), 'price inputs')
        skill = _uint(price.get('price_skill'), 'price skill', 100)
        addon = price.get('addon_mode')
        if not isinstance(addon, bool):
            raise TradeSnapshotError('addon mode must be boolean')
        perks = _uint(price.get('special_perks'), 'special perks')
        source = _object(document.get('source_artifacts'), 'source artifacts')
        provenance = tuple(sorted(
            (_text(key, 'source artifact name'), _text(value, 'source artifact path'))
            for key, value in source.items()))
        if not provenance:
            raise TradeSnapshotError('source artifact provenance is required')
        revision = _uint(document.get('revision'), 'trade market revision')
        if revision == 0:
            raise TradeSnapshotError('trade market revision is not a recorded purchase')
        clean_receipt = _trade_receipt_from_dict(receipt)
        purchased = [candidate for candidate in instances
                     if candidate.instance_id
                     == clean_receipt['instance_id']]
        if len(purchased) != 1:
            raise TradeSnapshotError(
                'trade receipt instance is not in the captured market')
        item = purchased[0]
        if (clean_receipt['revision'] != revision
                or clean_receipt['reference'] != item.reference
                or clean_receipt['quantity'] != item.amount):
            raise TradeSnapshotError(
                'trade receipt does not match the purchased instance')
        if clean_receipt.get('direction', 'buy') == 'sell':
            if clean_receipt['instance_id'] not in seller.inventory_ids:
                raise TradeSnapshotError(
                    'trade market seller ownership does not match the receipt')
            if clean_receipt['instance_id'] in buyer.inventory_ids:
                raise TradeSnapshotError('trade receipt instance is buyer-owned')
        else:
            buyer_owned = [candidate.instance_id for candidate in instances
                           if candidate.instance_id in buyer.inventory_ids]
            if buyer_owned != [item.instance_id]:
                raise TradeSnapshotError(
                    'trade market buyer ownership does not match the receipt')
        if clean_receipt['total'] != clean_receipt['unit_price'] * clean_receipt['quantity']:
            raise TradeSnapshotError('trade receipt total disagrees with its unit price')
        wallet_delta = (-clean_receipt['total']
                        if clean_receipt.get('direction', 'buy') == 'buy'
                        else clean_receipt['total'])
        if (clean_receipt['buyer_after']
                != clean_receipt['buyer_before'] + wallet_delta
                or clean_receipt['seller_after']
                != clean_receipt['seller_before'] - wallet_delta):
            raise TradeSnapshotError('trade receipt wallets disagree with its total')
        if (clean_receipt.get('direction', 'buy') == 'buy'
                and clean_receipt['instance_id'] not in buyer.inventory_ids):
            raise TradeSnapshotError('trade receipt instance is not buyer-owned')
        return (cls(_text(merchant.get('person_id'), 'merchant person id'),
                    position,
                    _text(merchant.get('inventory_reference'),
                          'inventory reference'),
                    buyer, seller, instances, skill, addon, perks, provenance,
                    revision=revision),
                clean_receipt)

    def require_preview(self, preview, instance_id):
        if not isinstance(preview, dict):
            raise TradeSnapshotError('a current P388 trade preview is required')
        if (preview.get('person_id') != self.merchant_person_id
                or preview.get('inventory_reference') != self.inventory_reference
                or tuple(preview.get('position') or ()) != self.merchant_position):
            raise TradeSnapshotError(
                'current trade preview does not match the captured merchant')
        item = self.instance(instance_id)
        rows = preview.get('rows')
        if (not isinstance(rows, list)
                or not any(isinstance(row, dict)
                           and row.get('item_reference') == item.reference
                           for row in rows)):
            raise TradeSnapshotError(
                'captured instance reference is absent from the current resource preview')
        return item

    def instance(self, instance_id):
        for item in self.instances:
            if item.instance_id == instance_id:
                return item
        raise TradeSnapshotError(
            'instance %s has no captured current-item valuation' % instance_id)

    def quote(self, preview, instance_id, direction='buy'):
        if direction not in ('buy', 'sell'):
            raise TradeSnapshotError('trade direction must be buy or sell')
        item = self.require_preview(preview, instance_id)
        if direction == 'buy' and instance_id not in self.seller.inventory_ids:
            raise TradeSnapshotError('captured instance is no longer seller-owned')
        if direction == 'sell' and instance_id not in self.buyer.inventory_ids:
            raise TradeSnapshotError('captured instance is not buyer-owned')
        if item.modifier_count != len(item.effects):
            raise TradeSnapshotError(
                'captured instance modifiers are not fully recorded')
        from replay.trade_price import (TradePriceError,
                                        load_special_price_table,
                                        native_trade_price_multiplier,
                                        native_trade_unit_price,
                                        special_price_contribution)
        contributions = ()
        if item.effects:
            try:
                table = load_special_price_table()
                contributions = tuple(
                    special_price_contribution(json.loads(effect), table)
                    for effect in item.effects)
            except (TradePriceError, KeyError, TypeError, ValueError) as exc:
                raise TradeSnapshotError(
                    'captured instance price contribution is unsupported'
                ) from exc
        multiplier = native_trade_price_multiplier(
            self.price_skill, self.addon_mode, self.special_perks)
        unit = native_trade_unit_price(
            item.base_price, contributions, direction, multiplier,
            item.durability, currency=(item.reference == 812))
        total = unit * item.amount
        if total > 0xffffffff:
            raise TradeSnapshotError('offer total exceeds the wallet field')
        return TradeQuote(instance_id, item.reference, unit, item.amount,
                          total, self.buyer.money)

    def buy(self, preview, instance_id):
        quote = self.quote(preview, instance_id)
        item = self.instance(instance_id)
        if quote.total > self.buyer.money:
            raise TradeSnapshotError('buyer wallet is insufficient')
        if len(self.buyer.inventory_ids) >= self.buyer.capacity:
            raise TradeSnapshotError('buyer inventory capacity is full')
        if instance_id in self.buyer.inventory_ids:
            raise TradeSnapshotError('buyer already owns this instance id')
        if instance_id not in self.seller.inventory_ids:
            raise TradeSnapshotError('seller no longer owns this instance id')
        seller_after = self.seller.money + quote.total
        if seller_after > 0xffffffff:
            raise TradeSnapshotError('seller wallet would overflow')

        buyer_wallet = self.buyer.with_money(
            self.buyer.money - quote.total)
        buyer = replace(
            buyer_wallet,
            inventory_ids=buyer_wallet.inventory_ids + (instance_id,),
            known_records=buyer_wallet.known_records + (
                TradeOwnedRecord(item.instance_id, item.reference, item.amount),))
        seller_wallet = self.seller.with_money(seller_after)
        seller = replace(
            seller_wallet,
            inventory_ids=tuple(value for value in self.seller.inventory_ids
                                if value != instance_id),
            known_records=tuple(row for row in seller_wallet.known_records
                                if row.instance_id != instance_id))
        updated = replace(self, buyer=buyer, seller=seller,
                          revision=self.revision + 1)
        receipt = {
            'revision': updated.revision,
            'instance_id': item.instance_id,
            'reference': item.reference,
            'quantity': item.amount,
            'unit_price': quote.unit_price,
            'total': quote.total,
            'buyer_before': self.buyer.money,
            'buyer_after': buyer.money,
            'seller_before': self.seller.money,
            'seller_after': seller.money,
        }
        return updated, receipt

    def sell_quote(self, preview, instance_id):
        return self.quote(preview, instance_id, direction='sell')

    def sell(self, preview, instance_id):
        quote = self.sell_quote(preview, instance_id)
        item = self.instance(instance_id)
        if item.reference == self.buyer.wallet_reference:
            raise TradeSnapshotError('the wallet currency cannot be sold')
        if quote.total > self.seller.money:
            raise TradeSnapshotError('seller wallet is insufficient')
        if len(self.seller.inventory_ids) >= self.seller.capacity:
            raise TradeSnapshotError('seller inventory capacity is full')
        if instance_id in self.seller.inventory_ids:
            raise TradeSnapshotError('seller already owns this instance id')
        if instance_id not in self.buyer.inventory_ids:
            raise TradeSnapshotError('buyer no longer owns this instance id')
        buyer_after = self.buyer.money + quote.total
        if buyer_after > 0xffffffff:
            raise TradeSnapshotError('buyer wallet would overflow')

        buyer_wallet = self.buyer.with_money(buyer_after)
        buyer = replace(
            buyer_wallet,
            inventory_ids=tuple(value for value in self.buyer.inventory_ids
                                if value != instance_id),
            known_records=tuple(row for row in buyer_wallet.known_records
                                if row.instance_id != instance_id))
        seller_wallet = self.seller.with_money(
            self.seller.money - quote.total)
        seller = replace(
            seller_wallet,
            inventory_ids=seller_wallet.inventory_ids + (instance_id,),
            known_records=seller_wallet.known_records + (
                TradeOwnedRecord(item.instance_id, item.reference, item.amount),))
        updated = replace(self, buyer=buyer, seller=seller,
                          revision=self.revision + 1)
        receipt = {
            'direction': 'sell',
            'revision': updated.revision,
            'instance_id': item.instance_id,
            'reference': item.reference,
            'quantity': item.amount,
            'unit_price': quote.unit_price,
            'total': quote.total,
            'buyer_before': self.buyer.money,
            'buyer_after': buyer.money,
            'seller_before': self.seller.money,
            'seller_after': seller.money,
        }
        return updated, receipt

    @staticmethod
    def _party_state(party):
        return {
            'owner_key': party.owner_key,
            'capacity': party.capacity,
            'occupied': len(party.inventory_ids),
            'wallet_instance_id': party.wallet_id,
            'wallet_reference': party.wallet_reference,
            'money': party.money,
            'inventory_instance_ids': list(party.inventory_ids),
            'known_items': [
                {'instance_id': row.instance_id,
                 'reference': row.reference, 'amount': row.amount}
                for row in party.known_records],
        }

    def state(self):
        return {
            'scope': ('PORT_ONLY session ledger loaded from one captured Gryn '
                      'purchase; not a native live inventory or checkpoint'),
            'merchant_person_id': self.merchant_person_id,
            'position': list(self.merchant_position),
            'inventory_reference': self.inventory_reference,
            'revision': self.revision,
            'buyer': self._party_state(self.buyer),
            'seller': self._party_state(self.seller),
            'current_instances': [
                {'instance_id': item.instance_id, 'reference': item.reference,
                 'kind': item.kind, 'base_price': item.base_price,
                 'raw_flags': item.raw_flags, 'amount': item.amount,
                 'durability': item.durability,
                 'modifier_count': item.modifier_count,
                 'technical_name': item.technical_name}
                for item in self.instances],
            'price_inputs': {'price_skill': self.price_skill,
                             'addon_mode': self.addon_mode,
                             'special_perks': self.special_perks},
            'source_artifacts': dict(self.provenance),
        }
