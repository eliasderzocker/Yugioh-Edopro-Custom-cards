#!/usr/bin/env python3
"""Lässt zwei Zufallsspieler mit dem Startdeck gegeneinander antreten und meldet jeden Script-Fehler.

Aufruf:  python3 tests/fuzz.py [Anzahl Duelle] [Startwert]
"""
import random
import sys
from collections import Counter

from engine import *


class RandomDuel(Duel):
    def __init__(self, seed):
        self.rng, self.used, self.turn, self.over = random.Random(seed), Counter(), 0, False
        super().__init__(draw=1)

    def message(self, r):
        kind = r.d[0]
        if kind == 5:
            self.over = True
        elif kind == 40:
            self.turn += 1
        elif kind == 70:
            self.used[struct.unpack_from("<I", r.d, 1)[0]] += 1
        elif kind == 16:
            r.get("BBBBII")
            n = r.get("I")
            if n:
                forced = r.d[3]
                self.reply("i", self.rng.randrange(n) if forced or self.rng.random() < .7 else -1)
                return
            r.i = 0
        elif kind == 14:
            self.reply("i", self.rng.randrange(r.d[2]))
            return
        super().message(r)

    def choose(self, cards, lo, hi):
        lo = max(lo, 1)
        return self.rng.sample(range(len(cards)), self.rng.randint(lo, max(lo, min(hi, len(cards)))))

    def move(self):
        s, moves = self.state, []
        if s["phase"] == "main":
            for kind, key in enumerate(("summon", "spsummon", "repos", "mset", "sset", "activate")):
                weight = {"spsummon": 4, "activate": 4, "summon": 3, "sset": 2}.get(key, .2)
                moves += [(i << 16 | kind, weight) for i in range(len(s[key]))]
            moves += [(6, 1)] * s["bp"] + [(7, .3)] * s["ep"]
        else:
            moves += [(i << 16, 2) for i in range(len(s["activate"]))]
            moves += [(i << 16 | 1, 4) for i in range(len(s["attack"]))] + [(3, .5)]
        self.reply("i", self.rng.choices([m[0] for m in moves], [m[1] for m in moves])[0])
        self.run()


def deck():
    part, out = None, {"#main": [], "#extra": [], "!side": []}
    for line in (ROOT / "deck/JJK.ydk").read_text().split():
        if line in out:
            part = out[line]
        else:
            part.append(int(line))
    return out["#main"], out["#extra"]


def main(count=60, first=0):
    main_deck, extra = deck()
    used, broken, turns = Counter(), 0, []
    for seed in range(first, first + count):
        d = RandomDuel(seed)
        try:
            for p in (0, 1):
                cards = d.rng.sample(main_deck, len(main_deck))
                for i, code in enumerate(cards):
                    d.add(p, code, HAND if i < 5 else DECK)
                for code in extra:
                    d.add(p, code, EXTRA)
            d.start()
            for _ in range(600):
                if d.over or not d.state or d.turn > 40:
                    break
                d.move()
        except Exception as e:
            broken += 1
            print(f"Duell {seed}, Zug {d.turn}: {str(e)[:400]}")
        used += d.used
        turns.append(d.turn)
    print(f"{count} Duelle, im Schnitt {sum(turns) / count:.1f} Züge, {broken} mit Fehlern")
    for code in sorted(set(main_deck + extra)):
        print(f"  {used[code]:5}x {NAMES.get(code, 'Polymerization')}")
    return bool(broken)


if __name__ == "__main__":
    sys.exit(main(*map(int, sys.argv[1:])))
