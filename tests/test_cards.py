#!/usr/bin/env python3
"""Spielt für jede Karte kleine Duelle in der echten Engine. Aufruf siehe README."""
import sys
import traceback

from engine import *

(FINGER, YUJI, VOW, BURIAL, MEGUMI, NOBARA, SHIKI, MAHITO, JOGO, DAGON, HANAMI, INUMAKI, SUKUNA, SUGURU, OKKOTSU,
 RIKA, NANAMI, TODO, GOJO, ENERGY, REVERSE, TOOL, SEALING, WORLD, DOMAIN, PUNISH, REBIRTH, VENGEANCE) = range(
    J + 1, J + 29)


def eq(a, b):
    assert a == b, f"{a} != {b}"


def duel(*cards, **kw):
    """duel((spieler, code, ort[, position]), ...)"""
    d, seq = Duel(**kw), {}
    for p, code, loc, *pos in cards:
        s = seq[p, loc] = seq.get((p, loc), -1) + 1
        d.add(p, code, loc, *pos, seq=s)
    return d.start()


def next_turn(d):
    return d.end().end()


def mats(d, code):
    return int(d.stat(0, code, "GetOverlayCount()"))


def make_suguru(*cards, n=2, **kw):
    d = duel(*[(0, MAHITO, MZONE)] * n, (0, SUGURU, EXTRA), *cards, **kw)
    d.pick = [MAHITO] * n
    d.spsummon(SUGURU)
    eq(d.codes(0, MZONE), [SUGURU])
    eq(mats(d, SUGURU), n)
    return d


def make_okkotsu(*cards):
    d = duel((0, YUJI, MZONE), (0, NOBARA, MZONE), (0, OKKOTSU, EXTRA), (0, RIKA, EXTRA), *cards)
    d.pick = [YUJI, NOBARA]
    return d.spsummon(OKKOTSU)


def test_all_scripts_load():
    for code in CARDS:
        if code > J:
            duel((0, code, EXTRA if CARDS[code][4] & 0x4800040 else HAND))


# ---------------------------------------------------------------- Curse Counter
def test_finger_places_counter():
    d = duel((0, FINGER, MZONE), (0, MAHITO, MZONE))
    d.activate(FINGER)
    eq(d.codes(0, MZONE), [MAHITO])
    eq((d.stat(0, MAHITO, "GetAttack()"), d.stat(0, MAHITO, "GetDefense()")), (2600, 2400))


def test_finger_needs_other_monster():
    assert not duel((0, FINGER, MZONE)).can(FINGER)


def test_too_many_counters_destroy():
    d = duel(*[(0, FINGER, MZONE)] * 3, (0, DAGON, MZONE))  # DEF 1200: zerbricht beim 3. Counter
    for n in (1, 2):
        d.pick = [DAGON]
        d.activate(FINGER)
        eq(d.stat(0, DAGON, "GetAttack()"), 1600 + 500 * n)
    d.activate(FINGER)
    eq(d.codes(0, MZONE), [])
    eq(d.codes(0, GRAVE), [DAGON])


def test_yuji_survives_counters():
    d = duel(*[(0, FINGER, MZONE)] * 4, (0, YUJI, MZONE))
    for _ in range(4):
        d.pick = [YUJI]
        d.activate(FINGER)
    eq(d.stat(0, YUJI, "GetAttack()"), 1800 + 2000)


def test_shikigami_and_link_counters():
    d = duel((0, FINGER, MZONE), (0, SHIKI, MZONE))
    d.pick = [SHIKI]
    d.activate(FINGER)
    eq(d.codes(0, GRAVE), [SHIKI])  # DEF 0: zerbricht sofort
    d = duel((0, FINGER, MZONE), (0, TODO, MZONE))
    d.activate(FINGER)
    eq(d.stat(0, TODO, "GetAttack()"), 2300)


# ---------------------------------------------------------------- Monster
def test_yuji():
    d = duel((0, YUJI, HAND), (0, SHIKI, MZONE), (0, JOGO, DECK), (0, SHIKI, DECK))
    d.pick = [JOGO]
    d.summon(YUJI)
    eq(d.codes(0, GRAVE), [JOGO])
    d.activate(YUJI, 1)
    eq(d.codes(0, MZONE), [FINGER, FINGER, YUJI, SHIKI])
    eq(d.lp(0), 7500)
    assert not d.can(YUJI)


def test_megumi():
    d = duel((0, MEGUMI, HAND), (0, SHIKI, HAND), (0, SHIKI, DECK), (0, SEALING, DECK))
    d.pick = [SEALING]
    d.summon(MEGUMI)
    eq(d.codes(0, GRAVE), [SEALING])
    d.activate(MEGUMI, 1)
    d.activate(MEGUMI, 1)
    eq(d.codes(0, MZONE), [MEGUMI, SHIKI, SHIKI])


def test_nobara():
    d = duel((0, NOBARA, HAND), (0, TOOL, HAND), (0, JOGO, DECK), (1, WEAK, HAND), (1, STRONG, HAND))
    d.summon(NOBARA)
    d.pick = [TOOL, STRONG]
    d.activate(NOBARA, 1)
    eq(d.codes(0, GRAVE), [JOGO, TOOL])
    eq((d.codes(1, HAND), d.codes(1, GRAVE)), ([WEAK], [STRONG]))
    assert not duel((0, NOBARA, MZONE), (0, WEAK, HAND), (1, WEAK, HAND)).can(NOBARA)


def test_mahito():
    for option, atk, df in ((0, 2500, 3500), (1, 3500, 2500)):
        d = duel((0, DAGON, GRAVE), (0, MAHITO, HAND), (1, STRONG, MZONE))
        d.pick, d.options = [MAHITO, STRONG], [option]
        d.activate(DAGON)
        eq((d.stat(1, STRONG, "GetAttack()"), d.stat(1, STRONG, "GetDefense()")), (atk, df))
        eq(d.stat(1, STRONG, "GetPosition()"), DEF)
    d = duel((0, MAHITO, GRAVE), (0, JOGO, DECK))
    d.activate(MAHITO)
    eq((d.codes(0, REMOVED), d.codes(0, GRAVE)), ([MAHITO], [JOGO]))


def test_jogo():
    d = duel((0, DAGON, GRAVE), (0, JOGO, HAND), (1, STRONG, MZONE))
    d.pick = [JOGO, STRONG]
    d.activate(DAGON)
    eq((d.codes(1, GRAVE), d.lp(1)), ([STRONG], 7500))
    d = duel((0, JOGO, GRAVE), (0, YUJI, DECK), (0, TOOL, DECK))
    d.activate(JOGO)
    eq((d.codes(0, HAND), d.codes(0, REMOVED)), ([YUJI], [JOGO]))


def test_dagon():
    for place in (GRAVE, REMOVED):
        d = duel((0, YUJI, MZONE), (0, DAGON, GRAVE), (0, NOBARA, place), (0, REVERSE, HAND))
        d.pick = [DAGON, NOBARA]
        d.activate(REVERSE)
        eq(d.codes(0, HAND), [NOBARA])


def test_hanami():
    for place in (GRAVE, REMOVED):
        d = duel((0, DAGON, GRAVE), (0, HANAMI, HAND), (0, NOBARA, place), (0, JOGO, DECK))
        d.pick = [HANAMI, NOBARA]
        d.activate(DAGON)
        eq(d.codes(0, MZONE), [NOBARA, HANAMI])
        eq(d.stat(0, NOBARA, "GetPosition()"), DEF)
    d = duel((0, HANAMI, GRAVE), (0, YUJI, DECK), (0, DOMAIN, DECK), (0, PUNISH, DECK))
    d.activate(HANAMI)
    eq(d.codes(0, HAND), [PUNISH])


def test_inumaki():
    d = duel((0, INUMAKI, MZONE), (1, WEAK, MZONE), (1, STRONG, MZONE))
    d.pick = [STRONG]
    d.activate(INUMAKI, 0)
    eq((d.codes(1, MZONE), d.lp(0)), ([WEAK], 4500))
    d.pick = [WEAK, INUMAKI]
    d.activate(INUMAKI, 1)
    eq((d.stat(1, WEAK, "GetPosition()"), d.stat(0, INUMAKI, "GetPosition()")), (DEF, DEF))


# ---------------------------------------------------------------- Extra Deck
def test_sukuna():
    d = duel((0, YUJI, MZONE), (0, FINGER, MZONE), (0, FINGER, MZONE), (0, SUKUNA, EXTRA), (0, POLY, HAND),
             (0, MAHITO, HAND), (0, HANAMI, GRAVE))
    d.pick = [SUKUNA, YUJI, FINGER, FINGER, YUJI]
    d.no = {MAHITO}
    d.activate(POLY)
    eq(d.codes(0, MZONE), [YUJI, SUKUNA])
    d.activate(SUKUNA, 1)
    eq(d.stat(0, SUKUNA, "GetAttack()"), 2800 + 2100)
    assert not d.can(SUKUNA)
    d.end()
    eq(d.stat(0, SUKUNA, "GetAttack()"), 2800)


def test_sukuna_needs_two_fingers():
    d = duel((0, YUJI, MZONE), (0, FINGER, MZONE), (0, SUKUNA, EXTRA), (0, POLY, HAND))
    assert not d.can(POLY)


def test_okkotsu_and_rika():
    d = make_okkotsu((0, DOMAIN, HAND), (0, RAIGEKI, HAND), (1, RAIGEKI, HAND), (1, STRONG, MZONE))
    d.activate(OKKOTSU, 0)
    eq(d.codes(0, MZONE), [OKKOTSU, RIKA])
    d.end()
    d.no = {OKKOTSU}
    d.activate(RAIGEKI)
    eq(d.codes(0, MZONE), [RIKA])  # Rika ist durch Effekte unzerstörbar, Okkotsu nicht


def test_okkotsu_battle_and_float():
    d = make_okkotsu((1, STRONG, MZONE), (1, RAIGEKI, HAND))
    d.activate(OKKOTSU, 0)
    d.end().battle().attack(STRONG, OKKOTSU)
    eq(d.codes(0, MZONE), [OKKOTSU, RIKA])
    d = make_okkotsu((1, RAIGEKI, HAND))
    d.end()
    d.pick = [YUJI]
    d.activate(RAIGEKI)
    eq(d.codes(0, MZONE), [YUJI])


def test_rika_battle_and_summon_limit():
    d = make_okkotsu((1, STRONG, MZONE))
    d.activate(OKKOTSU, 0)
    d.end().battle()
    d.pick = [RIKA, NOBARA]
    d.attack(STRONG)
    eq((d.codes(0, MZONE), d.codes(0, HAND)), ([OKKOTSU], [NOBARA]))
    assert not duel((0, YUJI, MZONE), (0, RIKA, GRAVE), (0, REVERSE, HAND)).can(REVERSE)


def test_suguru_rebirth_from_deck():
    d = make_suguru((0, REBIRTH, DECK))
    d.activate(SUGURU)
    eq(d.codes(0, MZONE), [SUGURU, REBIRTH])
    eq(mats(d, SUGURU), 1)
    assert not d.can(SUGURU)


def test_suguru_vow_from_deck_on_opponents_turn():
    d = make_suguru((0, VOW, DECK), (1, MEGUMI, MZONE), (1, SHIKI, DECK), (1, MST, HAND))
    d.pick, d.chain = [VOW, (MEGUMI, 1)], [(0, SUGURU, 0)]
    d.end()
    eq(d.codes(0, SZONE), [VOW])
    eq(d.stat(1, MEGUMI, "IsDisabled()"), "true")


def test_suguru_punishment_from_deck():
    d = make_suguru((0, PUNISH, DECK), (1, MEGUMI, MZONE), (1, SHIKI, DECK))
    d.end()
    d.chain = [(0, SUGURU, 1)]
    d.activate(MEGUMI, 1)
    eq((d.codes(1, MZONE), d.codes(1, GRAVE)), ([], [MEGUMI]))
    assert PUNISH in d.codes(0, GRAVE) and mats(d, SUGURU) == 1


def test_suguru_replacement():
    d = make_suguru((1, RAIGEKI, HAND), (1, RAIGEKI, HAND), (1, RAIGEKI, HAND))
    d.end()
    for left in (1, 0):
        d.activate(RAIGEKI)
        eq(mats(d, SUGURU), left)
    d.activate(RAIGEKI)
    eq(d.codes(0, MZONE), [])


def test_suguru_replaces_banish():
    d = make_suguru((1, GOJO, MZONE), (1, TOOL, HAND))
    d.end()
    d.chain, d.pick = [(1, GOJO)], [GOJO, SUGURU]
    d.activate(TOOL)
    eq((d.codes(0, MZONE), mats(d, SUGURU)), ([SUGURU], 1))


def test_nanami():
    d = duel((0, YUJI, MZONE), (0, SHIKI, MZONE), (0, NANAMI, EXTRA), (0, JOGO, DECK), (1, MST, SZONE, SET))
    d.pick = [YUJI, SHIKI]
    d.spsummon(NANAMI)
    eq((d.codes(1, GRAVE), d.codes(0, GRAVE)), ([MST], [YUJI, SHIKI, JOGO]))


def test_nanami_protects_from_grave():
    d = duel((0, YUJI, MZONE), (0, NOBARA, MZONE), (0, NANAMI, GRAVE), (1, RAIGEKI, HAND), (1, RAIGEKI, HAND))
    d.end()
    d.activate(RAIGEKI)
    eq((d.codes(0, MZONE), d.codes(0, REMOVED)), ([YUJI, NOBARA], [NANAMI]))
    d.activate(RAIGEKI)
    eq(d.codes(0, MZONE), [])


def test_todo():
    d = duel((0, YUJI, MZONE), (0, SHIKI, MZONE), (0, TODO, EXTRA), (0, NOBARA, HAND), (0, JOGO, DECK))
    d.pick = [YUJI, SHIKI]
    d.spsummon(TODO)
    d.pick = [NOBARA, JOGO]
    d.activate(TODO, 1)
    eq((d.codes(0, HAND), d.codes(0, DECK)), ([JOGO], [NOBARA]))
    assert not d.can(TODO)
    d = duel((0, TODO, MZONE), (0, YUJI, MZONE), (0, JOGO, DECK), (1, WEAK, MZONE))
    d.pick = [YUJI, JOGO, WEAK]
    d.activate(TODO, 0)
    eq((d.codes(0, MZONE), d.codes(0, DECK), d.codes(1, GRAVE)), ([JOGO, TODO], [YUJI], [WEAK]))


def test_gojo():
    d = duel((0, NANAMI, MZONE), (0, YUJI, MZONE), (0, SHIKI, MZONE), (0, GOJO, EXTRA), (0, TOOL, HAND),
             (0, DOMAIN, HAND), (1, STRONG, MZONE))
    d.pick = [NANAMI, YUJI, SHIKI]
    d.spsummon(GOJO)
    d.chain, d.pick = [(0, GOJO)], [GOJO, STRONG]
    d.activate(TOOL)
    eq((d.codes(1, REMOVED), d.stat(0, GOJO, "GetAttack()")), ([STRONG], 3600))
    next_turn(d).battle()
    d.pick = [YUJI]
    d.attack(GOJO)
    eq((d.codes(0, MZONE), d.lp(1)), ([YUJI, GOJO], 4400))


def test_gojo_immune():
    d = duel((0, GOJO, MZONE), (1, INUMAKI, MZONE), (0, MAHITO, MZONE))
    d.end()
    d.pick = [GOJO]
    d.activate(INUMAKI, 0)
    eq((d.codes(0, MZONE), d.lp(1)), ([MAHITO, GOJO], 8000))


# ---------------------------------------------------------------- Zauber
def test_burial():
    d = duel((0, BURIAL, HAND), (0, YUJI, MZONE), (0, FINGER, MZONE), (0, FINGER, MZONE), (0, SHIKI, DECK))
    d.pick = [SHIKI, YUJI]
    d.activate(BURIAL)
    eq((d.codes(0, GRAVE), d.stat(0, YUJI, "GetAttack()")), ([BURIAL, SHIKI], 2300))
    assert not d.can(BURIAL)  # 1 Counter = 500 reicht nicht für 1000 ATK
    d.pick = [YUJI]
    d.activate(FINGER)
    d.activate(BURIAL)  # funktioniert auch mit leerem Deck
    eq((d.codes(0, MZONE), d.codes(0, REMOVED)), ([FINGER, YUJI, SHIKI], [BURIAL]))
    eq(d.stat(0, YUJI, "GetAttack()"), 1800)


def test_energy():
    for discard, destroyed in ((TOOL, 2), (WEAK, 1)):
        d = duel((0, ENERGY, HAND), (0, discard, HAND), (1, MST, SZONE, SET), (1, TRAPHOLE, SZONE, SET))
        d.pick = [discard, MST, TRAPHOLE]
        d.activate(ENERGY)
        eq(len(d.codes(1, GRAVE)), destroyed)


def test_reverse():
    d = duel((0, REVERSE, HAND), (0, REVERSE, HAND), (0, YUJI, MZONE), (0, STRONG, GRAVE), (0, WEAK, GRAVE))
    d.pick = [STRONG]
    d.activate(REVERSE)
    eq(d.codes(0, MZONE), [STRONG, YUJI])
    assert not d.can(REVERSE)
    assert not duel((0, REVERSE, HAND), (0, WEAK, MZONE), (0, STRONG, GRAVE)).can(REVERSE)


def test_tool():
    d = duel((0, TOOL, HAND), (0, YUJI, MZONE), (0, WEAK, DECK), (1, WEAK, MZONE))
    d.activate(TOOL)
    eq(d.stat(0, YUJI, "GetAttack()"), 2400)
    next_turn(d).battle().attack(YUJI)
    eq((d.lp(1), d.codes(0, HAND)), (6100, [WEAK]))
    assert not duel((0, TOOL, HAND), (0, WEAK, MZONE)).can(TOOL)


def test_sealing():
    d = duel((0, SEALING, HAND), (0, YUJI, GRAVE), (0, TOOL, REMOVED), (0, WEAK, GRAVE), (0, WEAK, DECK),
             (0, JOGO, GRAVE), (0, MAHITO, DECK), (1, MST, HAND))
    d.activate(SEALING)
    assert d.can(JOGO)  # eigener Effekt darf weiterhin verbannen
    d.pick = [YUJI, TOOL, JOGO]
    d.activate(SEALING, 0)
    eq((len(d.codes(0, HAND)), d.codes(0, GRAVE), d.codes(0, REMOVED)), (1, [WEAK], []))
    d.end()
    d.activate(MST)
    assert len(d.codes(0, HAND)) == 2


def test_sealing_blocks_banish():
    d = duel((0, SEALING, HAND), (0, YUJI, MZONE), (1, GOJO, MZONE), (1, TOOL, HAND))
    d.activate(SEALING).end()
    d.chain, d.pick = [(1, GOJO)], [GOJO, YUJI]
    d.activate(TOOL)
    eq(d.codes(0, MZONE), [YUJI])


def test_sealing_allows_nanamis_own_banish():
    d = duel((0, SEALING, HAND), (0, YUJI, MZONE), (0, NANAMI, GRAVE), (1, RAIGEKI, HAND))
    d.activate(SEALING).end().activate(RAIGEKI)
    eq((d.codes(0, MZONE), d.codes(0, REMOVED)), ([YUJI], [NANAMI]))


def test_world():
    d = duel((0, WORLD, HAND), (0, NOBARA, HAND), (0, YUJI, MZONE), (0, TOOL, REMOVED), (1, JOGO, REMOVED),
             (1, WEAK, REMOVED), (1, NOBARA, MZONE))
    d.activate(WORLD)
    eq((d.stat(0, YUJI, "GetAttack()"), d.stat(1, NOBARA, "GetAttack()")), (2000, 1800))
    d.activate(WORLD)  # die abgeworfene Nobara wird selbst beschworen
    eq(d.codes(0, MZONE), [YUJI, NOBARA])
    d = duel((0, WORLD, HAND), (0, WEAK, HAND), (0, JOGO, GRAVE))
    d.activate(WORLD)
    assert not d.can(WORLD)  # Jogo ist Stufe 5


def test_domain():
    d = duel((0, DOMAIN, HAND), (0, YUJI, MZONE), (1, WEAK, MZONE), (1, NOBARA, MZONE))
    d.activate(DOMAIN)
    eq((d.stat(0, YUJI, "GetAttack()"), d.stat(1, NOBARA, "GetAttack()")), (2300, 2300))
    next_turn(d).battle().attack(YUJI, WEAK)
    eq(d.lp(1), 8000 - 1800 - 500)


# ---------------------------------------------------------------- Fallen
def test_vow():
    d = duel((0, VOW, HAND), (0, YUJI, MZONE), (1, MEGUMI, MZONE), (1, SHIKI, DECK))
    d.set(VOW)
    d.pick = [MEGUMI]
    d.activate(VOW)  # im selben Zug, weil ein Cursed Monster liegt
    d.end()
    eq(d.stat(1, MEGUMI, "IsDisabled()"), "true")
    d = duel((0, VOW, HAND), (0, WEAK, MZONE))
    d.set(VOW)
    assert not d.can(VOW)


def test_punishment():
    for own, destroyed in ((YUJI, [MEGUMI]), (WEAK, [])):
        d = duel((0, PUNISH, SZONE, SET), (0, own, MZONE), (1, MEGUMI, MZONE), (1, SHIKI, DECK))
        d.end()
        d.chain = [(0, PUNISH)]
        d.activate(MEGUMI, 1)
        eq((d.codes(1, GRAVE), d.codes(1, DECK), d.chain), (destroyed, [SHIKI], []))


def test_punishment_not_against_spells():
    d = duel((0, PUNISH, SZONE, SET), (0, YUJI, MZONE), (1, RAIGEKI, HAND))
    d.end().activate(RAIGEKI)
    assert (0, PUNISH, 0) not in d.seen_chain and d.codes(0, MZONE) == []


def test_punishment_not_against_own_effects():
    d = duel((0, PUNISH, SZONE, SET), (0, MEGUMI, MZONE), (0, SHIKI, DECK))
    next_turn(d).activate(MEGUMI, 1)
    assert not [c for c in d.seen_chain if c[1] == PUNISH]


def test_rebirth():
    d = duel((0, REBIRTH, SZONE, SET), (0, JOGO, GRAVE), (1, RAIGEKI, HAND))
    d.activate(REBIRTH)
    eq((d.codes(0, MZONE), d.stat(0, REBIRTH, "GetAttack()"), d.stat(0, REBIRTH, "GetLevel()")), ([REBIRTH], 1000, 4))
    d.end().activate(RAIGEKI)
    eq((d.codes(0, HAND), d.codes(0, GRAVE)), ([JOGO], [REBIRTH]))


def test_vengeance():
    d = duel((0, VENGEANCE, SZONE, SET), (0, YUJI, HAND), (1, JOGO, GRAVE), (1, MAHITO, DECK), (1, RAIGEKI, HAND),
             (0, WEAK, MZONE))
    d.end()
    assert d.can(RAIGEKI)
    d.chain = [(0, VENGEANCE)]
    d.activate(JOGO)
    eq(d.chain, [])
    assert not d.can(RAIGEKI) and MAHITO in d.codes(1, HAND)
    assert next_turn(d).can(RAIGEKI)


def test_vengeance_needs_search():
    d = duel((0, VENGEANCE, SZONE, SET), (0, YUJI, HAND), (1, MEGUMI, MZONE), (1, SHIKI, DECK))
    d.end().activate(MEGUMI, 1)
    assert not [c for c in d.seen_chain if c[1] == VENGEANCE]


if __name__ == "__main__":
    wanted = sys.argv[1:]
    tests = {k: v for k, v in list(globals().items()) if k.startswith("test_") and (not wanted or k in wanted)}
    failed = 0
    for name, test in tests.items():
        try:
            test()
            print("ok    ", name)
        except Exception:
            failed += 1
            print("FEHLER", name)
            print("       " + traceback.format_exc(limit=-2).strip().replace("\n", "\n       ")[-900:])
    print(f"\n{len(tests) - failed} von {len(tests)} Tests bestanden")
    sys.exit(bool(failed))
