# Jujutsu Kaisen Custom Cards für EDOPro

28 eigene Karten rund um das Thema "Cursed", inklusive Scripts, Bildern und Startdeck.

## Automatisch aktualisieren (empfohlen)

EDOPro holt sich die Karten damit bei jedem Start selbst von hier. Das macht ihr **beide** einmal:

1. EDOPro schliessen.
2. Im EDOPro-Ordner (`C:\ProjectIgnis`) die Datei `config\user_configs.json` öffnen oder neu anlegen. Achtung: Sie darf
   nicht `user_configs.json.txt` heissen. Inhalt:

   ```json
   {
     "repos": [
       {
         "url": "https://github.com/eliasderzocker/Yugioh-Edopro-Custom-cards",
         "repo_name": "JJK Custom Cards",
         "repo_path": "./repositories/jjk-cards",
         "data_path": "expansions",
         "script_path": "expansions/script",
         "pics_path": "expansions/pics",
         "should_update": true,
         "should_read": true
       }
     ]
   }
   ```

   Gibt es die Datei schon mit eigenen `repos`, nur den inneren Block in die Liste einfügen.
3. EDOPro starten und warten, bis das Repo geladen ist. Der erste Download ist gross, danach kommen nur noch Änderungen.
4. Nach einem Update vor dem Duell beide EDOPro neu starten, damit ihr dieselbe Version habt.

Falls ihr vorher das ZIP installiert habt: `expansions\jjk_cards.cdb`, `expansions\script\jjk_utility.lua` und
`c1000000001.lua` bis `c1000000028.lua` im selben Ordner löschen, damit keine alten Kopien herumliegen.

Zwei Dinge kommen nicht automatisch mit, sie müssen einmal von Hand kopiert werden:

- das Startdeck: `repositories\jjk-cards\deck\JJK.ydk` nach `deck\`
- die Hintergründe der Feldzauber (nur Optik): `repositories\jjk-cards\expansions\pics\field\` nach `expansions\pics\field\`

## Von Hand installieren

Ihr müsst **beide** dieselbe Version installieren.

1. [`jjk_cards.zip`](jjk_cards.zip) herunterladen.
2. In den EDOPro-Ordner entpacken (bei dir `C:\ProjectIgnis`) und Überschreiben bestätigen.
   Falls dort schon eine eigene `expansions\strings.conf` von anderen Custom Karten liegt: nicht überschreiben, sondern
   die zwei Zeilen aus unserer Datei unten anhängen.
3. EDOPro neu starten. Im Deck-Editor nach `Cursed` suchen oder das Deck `JJK` laden.

## Zusammen spielen

Die öffentlichen Server kennen eure Karten nicht. Einer von euch muss das Duell selbst hosten:

1. **LAN + AI** öffnen und ein Duell hosten. Bei den erlaubten Karten **Anything Goes** wählen und keine Banlist.
2. Der andere tritt über die IP-Adresse des Hosts bei. Wenn ihr nicht im selben WLAN seid, hilft ein VPN-Programm wie
   Radmin VPN oder Tailscale, sonst muss am Router der Port freigegeben werden, der beim Hosten angezeigt wird.

## Was liegt wo?

| Ordner | Inhalt |
|---|---|
| `src/jjk.toml` | Alle Kartendaten und Texte. **Nur hier ändern**, nicht in der `.cdb`. |
| `expansions/` | Fertige Dateien für EDOPro: Datenbank, Scripts, Bilder |
| `deck/` | Startdeck (40 + 15 Karten) |
| `design/` | Kartendesigns (JSON und PNG) und Artworks |
| `docs/balance.md` | Feedback zur Balance |
| `tools/build.py` | Baut Datenbank und ZIP neu |
| `tests/` | Automatische Tests in der echten EDOPro-Engine |

Alte Designversionen und die Programme (DataEditorX, Datacorn, YGOFabrica) liegen weiterhin auf dem Branch `master`.

## Karte ändern

1. Text oder Werte in `src/jjk.toml` ändern, den Effekt in `expansions/script/c<ID>.lua`.
2. `python3 tools/build.py` ausführen (Python 3.11 oder neuer).
3. Auf `main` pushen. Mit dem automatischen Update kommt es beim nächsten Start an, sonst `jjk_cards.zip` neu verteilen.
   Unfertiges gehört auf `develop`, das lädt EDOPro nicht.

Gemeinsame Funktionen, zum Beispiel für die Curse Counter, stehen in `expansions/script/jjk_utility.lua`.

## Tests (optional, Linux)

Braucht [ygopro-core](https://github.com/edo9300/ygopro-core) als `libocgcore.so` und einen Klon von
[CardScripts](https://github.com/ProjectIgnis/CardScripts):

```bash
export OCGCORE=/pfad/libocgcore.so CARDSCRIPTS=/pfad/CardScripts
python3 tests/test_cards.py
python3 tests/fuzz.py 100
```

## Wie unklare Stellen umgesetzt sind

- **"Cursed" Karte** heisst: alle Monster sowie Zauber und Fallen mit "Cursed" im Namen. Domain Expansion und Vengeance
  of the Spirits zählen darum nicht dazu.
- **Typ "Cursed"** gibt es in EDOPro nicht. Die Monster sind dort Hexer, wie in deinen ersten Karten.
- **Linkmaterial** fehlte auf den aktuellen Designs. Übernommen aus den alten Versionen: Nanami 2, Gojo 3+ Cursed
  Monster. Todo ist neu Link-2, darum 2.
- **Curse Counter** gehen auf jedes Cursed Monster. Linkmonster haben keine DEF, bei ihnen zählt nur die ATK.
- **Suguru** aktiviert normale Fallen direkt nach seiner Kette, Cursed Punishment sofort als Antwort.
- **Beschwörungseffekte** verpassen nie ihr Timing.
