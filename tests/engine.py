"""Steuert die echte EDOPro-Engine (ygopro-core) aus Python, um Karten automatisch zu testen."""
import ctypes as C
import os
import sqlite3
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CARDSCRIPTS = Path(os.environ["CARDSCRIPTS"])  # Klon von github.com/ProjectIgnis/CardScripts
LIB = C.CDLL(os.environ["OCGCORE"])  # gebaute libocgcore.so

DECK, HAND, MZONE, SZONE, GRAVE, REMOVED, EXTRA, FZONE = 1, 2, 4, 8, 16, 32, 64, 256
ATK, DEF, SET = 1, 4, 8
MR5 = 0x800 | 0x2000 | 0x4000 | 0x8000 | 0x20000
J = 1000000000


class CardData(C.Structure):
    _fields_ = [("code", C.c_uint32), ("alias", C.c_uint32), ("setcodes", C.POINTER(C.c_uint16)),
                ("type", C.c_uint32), ("level", C.c_uint32), ("attribute", C.c_uint32), ("race", C.c_uint64),
                ("attack", C.c_int32), ("defense", C.c_int32), ("lscale", C.c_uint32), ("rscale", C.c_uint32),
                ("link_marker", C.c_uint32)]


class Player(C.Structure):
    _fields_ = [("lp", C.c_uint32), ("start", C.c_uint32), ("draw", C.c_uint32)]


READER = C.CFUNCTYPE(None, C.c_void_p, C.c_uint32, C.POINTER(CardData))
SCRIPT = C.CFUNCTYPE(C.c_int, C.c_void_p, C.c_void_p, C.c_char_p)
LOG = C.CFUNCTYPE(None, C.c_void_p, C.c_char_p, C.c_int)
DONE = C.CFUNCTYPE(None, C.c_void_p, C.POINTER(CardData))


class Options(C.Structure):
    _fields_ = [("seed", C.c_uint64 * 4), ("flags", C.c_uint64), ("team1", Player), ("team2", Player),
                ("cardReader", READER), ("p1", C.c_void_p), ("scriptReader", SCRIPT), ("p2", C.c_void_p),
                ("logHandler", LOG), ("p3", C.c_void_p), ("done", DONE), ("p4", C.c_void_p),
                ("unsafe", C.c_uint8)]


class NewCard(C.Structure):
    _fields_ = [("team", C.c_uint8), ("duelist", C.c_uint8), ("code", C.c_uint32), ("con", C.c_uint8),
                ("loc", C.c_uint32), ("seq", C.c_uint32), ("pos", C.c_uint32)]


LIB.OCG_CreateDuel.argtypes = [C.POINTER(C.c_void_p), C.POINTER(Options)]
LIB.OCG_DestroyDuel.argtypes = LIB.OCG_StartDuel.argtypes = LIB.OCG_DuelProcess.argtypes = [C.c_void_p]
LIB.OCG_DuelNewCard.argtypes = [C.c_void_p, C.POINTER(NewCard)]
LIB.OCG_DuelGetMessage.argtypes = [C.c_void_p, C.POINTER(C.c_uint32)]
LIB.OCG_DuelGetMessage.restype = C.c_void_p
LIB.OCG_DuelSetResponse.argtypes = [C.c_void_p, C.c_char_p, C.c_uint32]
LIB.OCG_LoadScript.argtypes = [C.c_void_p, C.c_char_p, C.c_uint32, C.c_char_p]

CARDS = {r[0]: r for r in sqlite3.connect(ROOT / "expansions/jjk_cards.cdb").execute("SELECT * FROM datas")}
NAMES = dict(sqlite3.connect(ROOT / "expansions/jjk_cards.cdb").execute("SELECT id, name FROM texts"))
# Testkarten: schlichte Monster und ein paar offizielle Karten mit ihrem echten Script
WEAK, STRONG, POLY, RAIGEKI, MST, TRAPHOLE = 101, 102, 24094653, 12580477, 5318639, 4206964
CARDS |= {
    WEAK: (WEAK, 3, 0, 0, 0x11, 500, 500, 4, 1, 1, 0),
    STRONG: (STRONG, 3, 0, 0, 0x11, 3500, 3500, 4, 1, 1, 0),
    POLY: (POLY, 3, 0, 0x46, 0x2, 0, 0, 0, 0, 0, 0),
    RAIGEKI: (RAIGEKI, 3, 0, 0, 0x2, 0, 0, 0, 0, 0, 0),
    MST: (MST, 3, 0, 0, 0x10002, 0, 0, 0, 0, 0, 0),
    TRAPHOLE: (TRAPHOLE, 3, 0, 0, 0x4, 0, 0, 0, 0, 0, 0),
}


class Reader:
    def __init__(self, data):
        self.d, self.i = data, 0

    def get(self, fmt):
        values = struct.unpack_from("<" + fmt, self.d, self.i)
        self.i += struct.calcsize("<" + fmt)
        return values[0] if len(values) == 1 else values


class Duel:
    def __init__(self, lp=8000, draw=0):
        self.errors, self.out, self.log, self.handle = [], [], [], C.c_void_p()
        self.pick = []       # Codes (oder (Code, Spieler)), die bei Auswahlen bevorzugt werden, der Reihe nach
        self.options = []    # Antworten auf Optionsauswahlen
        self.no = set()      # Codes, deren freiwillige Effekte abgelehnt werden
        self.chain = []      # [(Spieler, Code[, Textnummer])]: Karten, die angekettet werden sollen
        self.seen_chain = []  # alle angebotenen Ketten-Möglichkeiten
        self.state = None
        self._keep = []
        o = Options(flags=MR5, team1=Player(lp, 0, draw), team2=Player(lp, 0, draw))
        o.seed[:] = [1, 2, 3, 4]
        o.cardReader, o.scriptReader = READER(self._card), SCRIPT(self._script)
        o.logHandler, o.done = LOG(self._log), DONE(lambda p, d: None)
        self.o = o
        assert LIB.OCG_CreateDuel(C.byref(self.handle), C.byref(o)) == 0
        for f in ("constant.lua", "utility.lua"):
            self._script(None, self.handle, f.encode())

    def _card(self, _, code, out):
        r = CARDS.get(code)
        if not r:
            return
        _, _, alias, setcode, typ, atk, df, level, race, attr, _ = r
        codes = [c for i in range(4) if (c := setcode >> 16 * i & 0xffff)]
        arr = (C.c_uint16 * (len(codes) + 1))(*codes, 0)
        self._keep.append(arr)
        link = typ & 0x4000000
        out[0] = CardData(code, alias, arr, typ, level, attr, race, atk, 0 if link else df, 0, 0, df if link else 0)

    def _script(self, _, duel, name):
        name = name.decode()
        for folder in (ROOT / "expansions/script", CARDSCRIPTS, CARDSCRIPTS / "official"):
            if (folder / name).exists():
                text = (folder / name).read_bytes()
                return LIB.OCG_LoadScript(duel, text, len(text), name.encode())
        return 0

    def _log(self, _, text, kind):
        text = text.decode()
        (self.out if kind == 1 else self.errors).append(text)

    # ---- Aufbau
    def add(self, player, code, loc, pos=None, seq=0):
        if pos is None:
            pos = ATK if loc in (MZONE, GRAVE, REMOVED) else SET
        LIB.OCG_DuelNewCard(self.handle, C.byref(NewCard(player, 0, code, player, loc, seq, pos)))
        return self

    def start(self):
        LIB.OCG_StartDuel(self.handle)
        return self.run()

    def lua(self, expr):
        """Wertet einen Lua-Ausdruck im laufenden Duell aus."""
        self.out.clear()
        code = f"Debug.Message(tostring({expr}))".encode()
        assert LIB.OCG_LoadScript(self.handle, code, len(code), b"test") and self.out, (expr, self.errors)
        return self.out[-1]

    def codes(self, player, loc):
        s = self.lua(f"(function() local t={{}} for c in Duel.GetFieldGroup({player},{loc},0):Iter() do "
                     "t[#t+1]=c:GetOriginalCode() end return table.concat(t,',') end)()")
        return sorted(int(x) for x in s.split(",") if x)

    def stat(self, player, code, method, loc=MZONE):
        v = self.lua(f"Duel.GetMatchingGroup(Card.IsOriginalCode,{player},{loc},0,nil,{code}):GetFirst():{method}")
        return int(v) if v.lstrip("-").isdigit() else v

    def lp(self, player):
        return int(self.lua(f"Duel.GetLP({player})"))

    # ---- Ablauf
    def reply(self, fmt, *values):
        data = struct.pack("<" + fmt, *values)
        LIB.OCG_DuelSetResponse(self.handle, data, len(data))

    def run(self):
        """Lässt das Duell laufen, bis ein Spieler in der Main Phase oder Battle Phase am Zug ist."""
        self.state = None
        for _ in range(5000):
            status = LIB.OCG_DuelProcess(self.handle)
            n = C.c_uint32()
            ptr = LIB.OCG_DuelGetMessage(self.handle, C.byref(n))
            raw = C.string_at(ptr, n.value) if n.value else b""
            i = 0
            while i < len(raw):
                size = struct.unpack_from("<I", raw, i)[0]
                self.message(Reader(raw[i + 4:i + 4 + size]))
                i += 4 + size
            assert not self.errors, self.errors
            if self.state or status == 0:
                return self
        raise AssertionError("Endlosschleife")

    def message(self, r):
        kind = r.get("B")
        self.log.append(kind)
        if kind == 1:
            raise AssertionError("Engine lehnt die Antwort ab")
        if kind == 11:
            p = r.get("B")
            s = {"player": p, "phase": "main"}
            for key in ("summon", "spsummon"):
                s[key] = [r.get("IBBI")[0] for _ in range(r.get("I"))]
            s["repos"] = [r.get("IBBB")[0] for _ in range(r.get("I"))]
            for key in ("mset", "sset"):
                s[key] = [r.get("IBBI")[0] for _ in range(r.get("I"))]
            s["activate"] = [r.get("IBBIQB") for _ in range(r.get("I"))]
            s["bp"], s["ep"] = r.get("BB")
            self.state = s
        elif kind == 10:
            p = r.get("B")
            s = {"player": p, "phase": "battle", "activate": [r.get("IBBIQB") for _ in range(r.get("I"))]}
            s["attack"] = [r.get("IBBBB")[0] for _ in range(r.get("I"))]
            self.state = s
        elif kind == 12:
            _, code = r.get("BI")
            self.reply("i", 0 if code in self.no else 1)
        elif kind == 13:
            self.reply("i", 1)
        elif kind == 14:
            self.reply("i", self.options.pop(0) if self.options else 0)
        elif kind in (15, 20):
            _, _, lo, hi = r.get("BBII")
            cards = [r.get("IBBII" if kind == 15 else "IBBIB") for _ in range(r.get("I"))]
            chosen = self.choose(cards, max(lo, 1), hi)
            self.reply(f"iI{len(chosen)}I", 0, len(chosen), *chosen)
        elif kind == 26:
            _, finish, _, lo, hi = r.get("BBBII")
            cards = [r.get("IBBII") for _ in range(r.get("I"))]
            wanted = self.choose(cards, 0, 1) if cards else []
            if wanted or (cards and not finish):
                self.reply("ii", 1, wanted[0] if wanted else 0)
            else:
                self.reply("i", -1)
        elif kind == 16:
            p, _, forced, _, _ = r.get("BBBII")
            cards = [r.get("IBBIIQB") for _ in range(r.get("I"))]
            self.seen_chain += [(p, c[0], c[5] & 0xfffff) for c in cards]
            for want in self.chain:
                for i, c in enumerate(cards):
                    if (p, c[0]) == want[:2] and (len(want) == 2 or c[5] & 0xfffff == want[2]):
                        self.chain.remove(want)
                        self.reply("i", i)
                        return
            # Auslöseeffekte (SINGLE-Trigger) erscheinen ebenfalls hier und werden über self.chain gewählt
            self.reply("i", 0 if forced else -1)
        elif kind in (18, 24):
            p, count, flag = r.get("BBI")
            places, free = [], ~flag
            for who in (p, 1 - p):
                for loc, shift, size in ((MZONE, 0, 7), (SZONE, 8, 8)):
                    places += [(who, loc, s) for s in range(size) if free >> (shift + s + 16 * (who != p)) & 1]
            self.reply("BBB" * count, *[x for q in places[:count] for x in q])
        elif kind == 19:
            _, _, positions = r.get("BIB")
            self.reply("i", 1 if positions & 1 else 4)
        elif kind in (21, 25):
            self.reply("b", -1)
        elif kind in (22, 23, 140, 141, 142, 143):
            raise AssertionError(f"Unerwartete Auswahl {kind}")

    def choose(self, cards, lo, hi):
        """Wählt bevorzugt die in self.pick genannten Karten, sonst die ersten möglichen."""
        chosen = []
        while self.pick and len(chosen) < hi:
            want = self.pick[0] if isinstance(self.pick[0], tuple) else (self.pick[0], None)
            i = next((i for i, c in enumerate(cards)
                      if i not in chosen and c[0] == want[0] and want[1] in (None, c[1])), None)
            if i is None:
                break
            chosen.append(i)
            self.pick.pop(0)
        for i in range(len(cards)):
            if len(chosen) >= lo:
                break
            if i not in chosen:
                chosen.append(i)
        return chosen

    # ---- Züge
    def _command(self, key, kind, code):
        assert code in self.state[key], f"{NAMES.get(code, code)} nicht möglich ({key}): {self.state}"
        self.reply("i", self.state[key].index(code) << 16 | kind)
        return self.run()

    def summon(self, code):
        return self._command("summon", 0, code)

    def spsummon(self, code):
        return self._command("spsummon", 1, code)

    def set(self, code):
        return self._command("sset", 4, code)

    def can(self, code, text=None):
        return any(a[0] == code and (text is None or a[4] & 0xfffff == text) for a in self.state["activate"])

    def activate(self, code, text=None):
        for i, a in enumerate(self.state["activate"]):
            if a[0] == code and (text is None or a[4] & 0xfffff == text):
                self.reply("i", i << 16 | (5 if self.state["phase"] == "main" else 0))
                return self.run()
        raise AssertionError(f"{NAMES.get(code, code)} [{text}] nicht aktivierbar: {self.state}")

    def battle(self):
        self.reply("i", 6)
        return self.run()

    def attack(self, code, target=None):
        if target:
            self.pick.insert(0, target)
        self.reply("i", self.state["attack"].index(code) << 16 | 1)
        return self.run()

    def end(self):
        if self.state["phase"] == "battle":
            self.reply("i", 3)
        else:
            self.reply("i", 7)
        return self.run()
