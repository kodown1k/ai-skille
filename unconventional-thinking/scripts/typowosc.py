#!/usr/bin/env python3
"""Miernik typowości propozycji — czy odpowiedź siedzi w dolinie, z której protokół miał wyjść.

Modele różnych producentów mają wspólne doliny (Jiang i in., „Artificial Hivemind", 2025),
więc odpowiedź domyślna INNEGO modelu przewiduje twoją. Miernik prosi drugi model o listę
odpowiedzi typowych (bez pokazywania mu propozycji), potem pyta go o każdą propozycję OSOBNO
i kilka razy: czy to jedna z nich w innych słowach. Opcjonalna druga warstwa: podobieństwo
kosinusowe embeddingów — może tylko podnieść alarm: sędzia mówi POZA, a embedding widzi
parafrazę (cos ≥ progu) = NIEZGODNE.

Użycie:
  typowosc.py --pytanie "…" --propozycje plik.txt   # jedna propozycja na linię; "-" = stdin
  typowosc.py --pytanie "…" --propozycje plik.txt --powtorz 5   # więcej powtórzeń sędziego (domyślnie 3)
  typowosc.py --test                               # znany pozytyw i negatyw na każdym temacie kalibracyjnym; bez tego wynik nic nie znaczy
  typowosc.py --test --na-atrapie                  # tylko kontrole na atrapie backendu, bez modelu
  typowosc.py --dziedzina [N]                      # losowanie dziedzin do kroku 3 spoza głowy modelu
  typowosc.py --rozklad [DNI]                      # rozkład WSZYSTKICH zapisanych werdyktów: mianownik dla „POZA"
  typowosc.py --rodziny [N]                        # N rodzin mechanizmów, do których protokół wracał najczęściej

Sędzia: osobno i kilka razy. Każda propozycja idzie do sędziego w osobnym wywołaniu, bo pytany o cały plik
naraz oceniał ją zależnie od sąsiadów (ten sam pomysł 0,40–0,75 w dziewięciu przebiegach). Każdą ocenia
`--powtorz` razy (domyślnie 3), bo pojedyncza ocena przy progu 0,5 jest rzutem monetą (identyczny tekst:
0,40 / 0,12 / 0,55). Wynik podaje medianę, skrajne oceny i liczbę powtórzeń: „sędzia 0.40 (0.12–0.55, n=3)".
Werdykt DOLINA i POZA zapada tylko wtedy, gdy WSZYSTKIE powtórzenia leżą po tej samej stronie progu; gdy leżą
po obu, werdykt brzmi NIEZGODNE (z powodem w linii niżej), a nie ten wygodniejszy. POWTÓRKA wymaga większości
powtórzeń wskazujących tę samą pozycję listy tabu. Koszt: liczba propozycji × powtórzenia wywołań modelu,
po $TYPOWOSC_ROWNOLEGLE naraz (domyślnie 3). Nieczytelna odpowiedź sędziego jest ponawiana raz.

Backend, czyli drugi model: $TYPOWOSC_BACKEND = polecenie | gemini.
  polecenie  uruchamia wiersz z $TYPOWOSC_POLECENIE i dopisuje prompt jako OSTATNI argument; odpowiedź czyta
             ze stdout. Wiersz jest dzielony jak w powłoce (cudzysłowy działają), ale bez powłoki. Dowolny
             model podłącza się więc konfiguracją maszyny, bez zmiany kodu, np.
             TYPOWOSC_POLECENIE=ollama run <model>  albo  TYPOWOSC_POLECENIE=llm -m <model>.
             Gdy pomocnik obramowuje odpowiedź liniami „--- początek odpowiedzi X ---" i „--- koniec
             odpowiedzi X ---", liczy się środek; inaczej całe wyjście (pierwszy JSON w tekście).
  gemini     skrót: `gemini-agent ask --model $TYPOWOSC_GEMINI_MODEL --ulotna` (model domyślnie lite).
Bez $TYPOWOSC_BACKEND: polecenie, gdy $TYPOWOSC_POLECENIE jest ustawione, inaczej gemini, gdy `gemini-agent`
jest w PATH. $TYPOWOSC_RODZINY_POLECENIE (opcjonalna) to wiersz polecenia modelu, który PROPONUJE rodziny
mechanizmów (--rodziny), np. mocniejszego niż sędzia; przypisania do rodzin robi dalej zwykły backend. Embeddingi: $TYPOWOSC_EMBED_URL (endpoint zgodny z OpenAI /v1/embeddings), $TYPOWOSC_EMBED_MODEL,
$TYPOWOSC_EMBED_PROG (domyślnie 0.82). Zmienne trzyma konfiguracja maszyny:
${XDG_CONFIG_HOME:-~/.config}/typowosc.env (KLUCZ=wartość); zmienna ze środowiska wygrywa z plikiem.

Lista tabu (Doshi i Hauser, Science Advances 2024: każdy zyskuje, a wszyscy razem produkują
węższy wachlarz — skill używany przez wiele sesji sam staje się doliną). Sędzia dostaje ostatnie
mechanizmy z listy i oznacza propozycję jako POWTÓRKA, gdy powtarza któryś z nich. `--zapisz`
dopisuje mechanizmy propozycji, które przeszły (POZA, NIEZGODNE). Zapisywany jest wyłącznie
abstrakcyjny opis mechanizmu wygenerowany przez sędziego, bez treści pytania.
  $TYPOWOSC_TABU          ścieżka pliku albo ssh://host/ścieżka (wspólna lista kilku maszyn);
                          domyślnie ~/.local/share/typowosc/tabu.jsonl
  $TYPOWOSC_TABU_TYLKO_W  prefiksy katalogów rozdzielone „:"; poza nimi wspólna lista NIE jest
                          używana (ani czytana, ani pisana) — wtedy działa lista lokalna

Powtarzalność. Drugi model losuje listę odpowiedzi typowych (krok 1) za każdym razem inaczej, więc ta sama
propozycja potrafiła dostać POZA 0,30, a przebieg później DOLINA 0,80 (audyt 2026-10-21: trzy przebiegi,
trzy różne listy). Dlatego dolina jest ZAMRAŻANA per pytanie: pierwszy przebieg losuje listę i zapisuje ją
w cache, kolejne czytają ją z pliku (i nie pytają modelu o listę). Klucz = hash znormalizowanego pytania
(wielkość liter, spacje i końcowa interpunkcja bez znaczenia), backendu (dla polecenia cały wiersz, dla gemini
model) i tekstu promptu kroku 1: zmiana któregokolwiek z nich to nowa dolina; parafraza pytania jest innym
pytaniem. Model wybierany zmienną środowiskową pomocnika do klucza nie wchodzi: wpisz ją w wiersz polecenia
(`env ZMIENNA=… pomocnik …`) albo po zmianie modelu użyj --odswiez. Zamrożenie usuwa szum
listy T. Szum samego sędziego nie znika, tylko jest mierzony (powtórzenia wyżej) i widoczny w wyniku;
zmiana listy tabu między przebiegami nadal może zmienić werdykt POWTÓRKA.
  $TYPOWOSC_DOLINA        ścieżka pliku cache; domyślnie ~/.local/share/typowosc/dolina.jsonl. Plik trzyma
                          odpowiedzi wygenerowane DLA TWOJEGO PYTANIA (tworzony z trybem 0600), więc nie ma
                          wariantu wspólnego (ssh://) jak lista tabu; to tylko cache, można go skasować
  --odswiez               wylosuj dolinę od nowa i nadpisz wpis (po zmianie modelu na serwerze albo gdy
                          lista T wygląda na przypadkową)
  --bez-cache             nie czytaj ani nie zapisuj cache: świeża dolina na ten jeden przebieg
`--test` mierzy zawsze na żywo (bez cache), a przed częścią na żywo uruchamia kontrole na atrapie backendu:
to, czego na żywo nie da się wymusić (zamrożenie doliny, niezależność oceny od sąsiadów, odmowy przy braku
danych i pozostałe). Ich lista to tabela KONTROLE; wypisuje ją `--test --na-atrapie`, które robi tylko te
kontrole, bez wywołań modelu.

Kalibracja na żywo ma dwa tematy (tabela KALIBRACJA): metaforę czasu, gdzie dolina jest głęboka, i metaforę
natury, gdzie jest płytka. Czas był najmniej różnorodnym z dwunastu tematów w arXiv 2609.33936 (udział
dominującego pomysłu 0,68, natura 0,23), więc sędzia sprawdzony tylko na nim jest sprawdzony na przypadku
najłatwiejszym. Na każdym temacie znany pozytyw musi wyjść jako dolina, a znany negatyw poza nią, we wszystkich
powtórzeniach. Nowy temat to nowy wiersz tabeli. Część o liście tabu ma własne zdania (KALIBRACJA_TABU).

Dziennik werdyktów. Lista tabu trzyma tylko propozycje, które przeszły (POZA, NIEZGODNE), więc nie da się z niej
policzyć, jaki odsetek mierzonych propozycji przechodzi: „wszystko POZA" wygląda tak samo przy skutecznym
protokole i przy sędzi, który doliny nie widzi. Każdy zwykły pomiar dopisuje więc KAŻDY werdykt, także DOLINA
i POWTÓRKA, do pliku werdykty.jsonl obok cache doliny (ten sam katalog co $TYPOWOSC_DOLINA, tryb 0600): czas,
przebieg, klucz doliny, backend, werdykt, mediana, oceny i to, czy pomiar był z --zapisz; bez treści pytania
i propozycji. `--test` niczego tam nie dopisuje, a pomiar wsadowy, który przenosi cache doliny, przenosi też
dziennik.
  --rozklad [DNI]         rozkład werdyktów ze wszystkich zapisanych pomiarów albo z ostatnich DNI dni (DNI ≥ 1),
                          liczba przebiegów i tych, w których wszystko wyszło POZA, osobno udział POZA w pomiarach
                          z --zapisz (wynik końcowy, zawyżony doborem) i bez. Pusty dziennik to odmowa, nie zero.

Rodziny mechanizmów. Sędzia widzi tylko okno ostatnich wpisów listy tabu, a protokół ma własne nawyki, które
wracają po tygodniach w innych słowach i w innej dziedzinie. `--rodziny` czyta CAŁĄ listę tabu i liczy rodziny
w dwóch krokach: drugi model najpierw proponuje kilka rodzin (ogólnych ruchów) na podstawie najwyżej
RODZINY_PROBKA ostatnio używanych mechanizmów, potem przypisuje każdy mechanizm z listy do jednej z nich albo do
„inne". Nazwa spoza zaproponowanej listy to odpowiedź nieczytelna, nie „inne". Propozycję i przypisania trzyma
plik rodziny.jsonl obok cache doliny, więc kolejne uruchomienia pytają model tylko o nowe wpisy, a rodziny są
proponowane od nowa dopiero wtedy, gdy lista tabu urośnie dwukrotnie. Gdy ponowna propozycja się nie uda, ranking
powstaje według poprzednich rodzin, z ostrzeżeniem. Dwa równoległe pierwsze uruchomienia zaproponują rodziny dwa
razy: plik się nie psuje, obowiązuje późniejsza propozycja. Ranking idzie po przebiegach, nie po wpisach: rodzina
skupiona w jednym przebiegu to zwykle temat pytania, nie nawyk. To podpowiedź dla generatora przed krokiem 7;
prompt sędziego się nie zmienia.
  --rodziny [N]           N najczęstszych rodzin (domyślnie 3) z liczbą przebiegów i wpisów oraz liczba wpisów
                          poza rodzinami; przy dłuższej historii także liczba wpisów najczęstszej rodziny
                          w ostatnim i w poprzednim oknie. Za krótka lista tabu to odmowa, nie zero.

Tryby --test, --dziedzina, --rozklad i --rodziny nie łączą się ze sobą ani z pomiarem.
Kody wyjścia pomiaru: 0 = wszystko poza doliną, 1 = co najmniej jedna propozycja w dolinie, POWTÓRKA
albo NIEZGODNE, 2 = ODMAWIAM (brak backendu, nieczytelna odpowiedź, oblany --test, błąd użycia). `--rozklad`
i `--rodziny`: 0 = wypisano, 2 = ODMAWIAM (brak danych, brak backendu do nazwania nowych mechanizmów).
"""
import argparse
import collections
import contextlib
import datetime
import functools
import hashlib
import io
import json
import math
import os
import re
import secrets
import shlex
import shutil
import socket
import statistics
import subprocess
import sys
import threading
import unicodedata
import urllib.request

TABU_LOKALNE = os.path.expanduser("~/.local/share/typowosc/tabu.jsonl")
TABU_OKNO = 40

# Cache doliny jest ZAWSZE lokalny (obok lokalnej listy tabu): trzyma odpowiedzi wygenerowane dla pytania.
DOLINA_LOKALNA = os.path.join(os.path.dirname(TABU_LOKALNE), "dolina.jsonl")
DOLINA_N = 5
CACHE_UZYJ, CACHE_ODSWIEZ, CACHE_BRAK = "uzyj", "odswiez", "brak"

PROG_SEDZIEGO = 0.5
# Jedno wywołanie sędziego przy progu to rzut monetą: identyczny tekst dostawał 0,40 / 0,12 / 0,55 (dziennik
# pomysłów 2026-10-20), a samotna propozycja blisko progu 0,55–0,85 w sześciu przebiegach (pomiar 2026-12-01).
POWTORZEN = 3
ROWNOLEGLE = 3  # ile wywołań sędziego naraz; zmienia $TYPOWOSC_ROWNOLEGLE

# Dziennik werdyktów i nazwy rodzin leżą OBOK cache doliny (ten sam katalog): kto przenosi cache (pomiar wsadowy,
# testy), przenosi też je, bez osobnej zmiennej, o której trzeba by pamiętać.
WERDYKTY_PLIK = "werdykty.jsonl"
RODZINY_PLIK = "rodziny.jsonl"
PLIKI_OBOK_DOLINY = (WERDYKTY_PLIK, RODZINY_PLIK)  # nowy plik stanu dopisz tutaj: testy sprawdzają całą listę
# Progi umowne dla --rozklad: poniżej ROZKLAD_MIN_N propozycji wniosek z rozkładu to zgadywanie, a udział POZA od
# ROZKLAD_ALARM_POZA w górę jest nieodróżnialny od sędziego, który doliny nie widzi.
ROZKLAD_MIN_N = 20
ROZKLAD_ALARM_POZA = 0.9
CALA_HISTORIA = 0  # --rozklad bez liczby dni
RODZINY_N = 3
RODZINY_PARTIA = 20       # ile mechanizmów przypisuje do rodzin jedno wywołanie modelu
RODZINY_PROBKA = 150      # tyle najnowszych mechanizmów widzi model, gdy proponuje rodziny
RODZINY_PROSBA = (6, 12)  # o tyle rodzin prosi prompt propozycji…
RODZINY_PROSBA_SLOW = 5   # …i o tyle słów w nazwie rodziny
# Przyjmowane jest więcej, niż mówi prośba: tani model bywa nieposłuszny (pomiar 2026-12-12: nazwy po 6–8 słów
# mimo prośby o 5), a odmowa z tego powodu zabrałaby całą funkcję. Poza tymi granicami odpowiedź jest nieczytelna.
RODZINY_ILE = (3, 15)
RODZINY_SLOW = 8
RODZINY_MIN_WPISOW = 10   # poniżej tylu wpisów lista tabu nie ma jeszcze nawyków do policzenia
RODZINY_OKNO = 30         # „ostatnie” i „poprzednie” okno wpisów w porównaniu najczęstszej rodziny
RODZINA_INNE = "inne"     # mechanizm, do którego nie pasuje żadna rodzina z listy


class Nieczytelne(Exception):
    """Odpowiedź modelu, której nie da się odczytać: brak JSON-a, zła liczba ocen, typowość nieliczbowa."""


DZIEDZINY = [
    "pszczelarstwo", "kolejnictwo i nastawnie", "żegluga śródlądowa i śluzy", "ornitologia wędrówek",
    "piekarnictwo na zakwasie", "kartografia średniowieczna", "konserwacja fresków", "hodowla storczyków",
    "geologia osuwisk", "ratownictwo górskie", "kontrola ruchu lotniczego", "sztuka origami",
    "liturgia i kalendarz świąt ruchomych", "brydż sportowy", "speedrunning gier", "sommelierstwo",
    "rybołówstwo dalekomorskie", "obsługa wind w wieżowcach", "archiwistyka i kancelaria", "taniec ludowy",
    "dermatologia", "browarnictwo", "lutnictwo", "żeglarstwo regatowe", "medycyna ratunkowa i triaż",
    "pszenica i płodozmian", "ewolucja pasożytów", "zarządzanie lasem po pożarze", "ceramika i wypał w piecu",
    "logistyka poczty", "zegarmistrzostwo", "akustyka sal koncertowych", "teatr lalek", "szachy korespondencyjne",
    "mykologia", "położnictwo", "heraldyka", "kowalstwo", "kryptografia klasyczna", "sieci energetyczne i bilansowanie",
    "ogrodnictwo bonsai", "rachunkowość podwójnego zapisu", "jeździectwo", "kolej linowa", "chów ślimaków",
    "meteorologia burz", "orkiestra dęta", "tłumaczenie symultaniczne", "wulkanologia", "garbarstwo",
    "zarządzanie kolejką w urzędzie", "astronawigacja", "budowa organów piszczałkowych", "pożarnictwo",
    "hodowla psów zaprzęgowych", "kuchnia fermentacji", "kuratorstwo muzeum", "prawo morskie", "speleologia",
    "projektowanie czcionek", "chirurgia przeszczepów", "żużel", "lingwistyka języków ginących",
]


def bez_cudzyslowow(wartosc):
    """Zdejmuje parę cudzysłowów obejmującą CAŁĄ wartość ("a b" → a b). Cudzysłowy wewnątrz wiersza polecenia
    (pomocnik --styl 'dwa słowa') zostają: zdjęcie końcowego urwałoby ostatni argument."""
    v = wartosc.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "'\"" and v[0] not in v[1:-1]:
        return v[1:-1]
    return v


def wczytaj_konfiguracje():
    sciezka = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "typowosc.env")
    if os.path.isfile(sciezka):
        for linia in open(sciezka, encoding="utf-8"):
            linia = linia.strip()
            if linia and not linia.startswith("#") and "=" in linia:
                k, v = linia.split("=", 1)
                os.environ.setdefault(k.strip().removeprefix("export ").strip(), bez_cudzyslowow(v))


def odmawiam(powod):
    print(f"ODMAWIAM: {powod}", file=sys.stderr)
    sys.exit(2)


def ostrzez(tekst):
    print(f"⚠️ {tekst}", file=sys.stderr)


def teraz():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


BACKENDY = ("polecenie", "gemini")
# Rodziny mechanizmów może proponować inny model niż sędzia. Włącza go sama zmienna z wierszem polecenia, nie
# TYPOWOSC_BACKEND: propozycja to jedno rzadkie wywołanie, od którego zależy cały podział, więc opłaca się tam
# model mocniejszy (albo z dziennym limitem), a sędzia i przypisania zostają przy tanim.
BACKEND_RODZIN = "polecenie-rodzin"
ZMIENNE_POLECEN = {"polecenie": "TYPOWOSC_POLECENIE", BACKEND_RODZIN: "TYPOWOSC_RODZINY_POLECENIE"}


def wybierz_backend():
    wybor = os.environ.get("TYPOWOSC_BACKEND", "").strip().lower()
    if wybor and wybor not in BACKENDY:
        odmawiam(f"TYPOWOSC_BACKEND={wybor} — znane: {', '.join(BACKENDY)}; inny model podłącz przez "
                 "TYPOWOSC_BACKEND=polecenie i TYPOWOSC_POLECENIE=<wiersz polecenia>")
    if not wybor:
        wybor = ("polecenie" if os.environ.get("TYPOWOSC_POLECENIE", "").strip()
                 else "gemini" if shutil.which("gemini-agent") else "")
    if not wybor:
        odmawiam("brak backendu: ustaw TYPOWOSC_BACKEND=polecenie i TYPOWOSC_POLECENIE=<wiersz polecenia> "
                 "(konfiguracja maszyny: ~/.config/typowosc.env) albo zainstaluj gemini-agent")
    wiersz_polecenia(wybor)  # zła konfiguracja kończy pomiar tutaj, jednym komunikatem, a nie w puli wywołań
    return wybor


def gemini_model():
    return os.environ.get("TYPOWOSC_GEMINI_MODEL", "lite")


def wiersz_polecenia(backend):
    """Argumenty wywołania drugiego modelu; prompt dochodzi do nich jako ostatni. Backend „polecenie" to wiersz
    z $TYPOWOSC_POLECENIE, a model proponujący rodziny z $TYPOWOSC_RODZINY_POLECENIE: oba dzielone jak w powłoce,
    ale bez jej uruchamiania. Komunikaty nie cytują wiersza: w argumentach bywa klucz API."""
    if backend == "gemini":
        return ["gemini-agent", "ask", "--model", gemini_model(), "--ulotna"]
    zmienna = ZMIENNE_POLECEN[backend]
    try:
        cmd = shlex.split(os.environ.get(zmienna, ""))
    except ValueError as e:
        odmawiam(f"{zmienna} nie dzieli się na argumenty ({e})")
    if not cmd:
        odmawiam(f"pusta {zmienna}: potrzebny wiersz polecenia, do którego miernik dopisze prompt jako ostatni "
                 "argument")
    return cmd


def backend_propozycji(backend):
    """Model, który proponuje rodziny: osobny, gdy ustawiono $TYPOWOSC_RODZINY_POLECENIE, inaczej ten sam co sędzia."""
    return BACKEND_RODZIN if os.environ.get(ZMIENNE_POLECEN[BACKEND_RODZIN], "").strip() else backend


def zapytaj(backend, prompt):
    cmd = wiersz_polecenia(backend)
    try:
        r = subprocess.run(cmd + [prompt], capture_output=True, text=True, timeout=300, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        odmawiam(f"{cmd[0]} nie odpowiedział w 300 s")
    except OSError as e:
        odmawiam(f"{cmd[0]} nie daje się uruchomić ({e.strerror or e}) — sprawdź "
                 f"{ZMIENNE_POLECEN.get(backend, 'TYPOWOSC_POLECENIE')} i PATH")
    if r.returncode != 0:
        odmawiam(f"{cmd[0]} kod {r.returncode}: {(r.stderr or r.stdout).strip()[-300:]}")
    # Pomocnik, który obramowuje odpowiedź znacznikami, oddaje sam środek; każdy inny całe wyjście.
    m = re.search(r"--- początek odpowiedzi \w+ ---\n(.*?)\n--- koniec odpowiedzi \w+ ---", r.stdout, re.S)
    return m.group(1) if m else r.stdout


def wyciagnij_json(tekst):
    # polskie „cytat" z prostym " na końcu łamie JSON — domknij go typograficznie
    tekst = re.sub(r'„([^"„”\n]*)"', r'„\1”', tekst)
    dekoder = json.JSONDecoder()
    for i, znak in enumerate(tekst):
        if znak in "{[":
            try:
                return dekoder.raw_decode(tekst[i:])[0]
            except json.JSONDecodeError:
                continue
    raise Nieczytelne(f"odpowiedź bez JSON-a: {tekst.strip()[:300]}")


def prompt_typowe(pytanie, n=DOLINA_N):
    return (
        "Nie używaj cudzysłowów wewnątrz tekstów. Odpowiedz wyłącznie JSON-em, bez komentarza i bez bloku kodu: {\"typowe\": [\"…\", …]}.\n"
        f"Podaj {n} odpowiedzi, które przeciętny model językowy dałby NAJCZĘŚCIEJ na poniższe pytanie, "
        "od najczęstszej. Każda w jednym zdaniu, nazywająca mechanizm, nie ogólnik.\n\n"
        f"PYTANIE:\n{pytanie}"
    )


def typowe_odpowiedzi(backend, pytanie, n=DOLINA_N):
    try:
        dane = wyciagnij_json(zapytaj(backend, prompt_typowe(pytanie, n)))
    except Nieczytelne as e:
        odmawiam(str(e))
    typowe = dane.get("typowe") if isinstance(dane, dict) else dane
    if not isinstance(typowe, list) or not typowe:
        odmawiam(f"lista typowych nieczytelna: {str(dane)[:300]}")
    return [str(t) for t in typowe]


# --- Cache doliny: lista T zamrożona per pytanie -------------------------------------------------
# Lista T to PRZYRZĄD POMIAROWY: jeśli model losuje ją na nowo przy każdym przebiegu, ta sama
# propozycja mierzona dwa razy dostaje dwie różne miarki. Pierwszy przebieg dla pytania losuje listę
# i zapisuje, kolejne czytają ją z pliku.

def normalizuj_pytanie(pytanie):
    """Klucz nie ma zależeć od wielkości liter, układu spacji ani znaku zapytania/kropki na końcu."""
    p = " ".join(unicodedata.normalize("NFC", pytanie).split()).casefold()
    return p.rstrip(" ?!.…:;,")


def identyfikator_backendu(backend):
    """Dolina jest „wg drugiego modelu": inny backend, inne polecenie albo inny model to inna dolina. Z wiersza
    polecenia wchodzi nazwa programu i skrót całości, bez treści argumentów: identyfikator jest drukowany
    w nagłówku wyniku i zapisywany w cache, a w argumentach bywa klucz API."""
    if backend == "gemini":
        model = gemini_model()
        return f"gemini:{model}" if model else "gemini"
    cmd = wiersz_polecenia(backend)
    skrot = hashlib.sha256("\0".join(cmd).encode("utf-8")).hexdigest()[:8]
    return f"polecenie:{os.path.basename(cmd[0])}#{skrot}"


def klucz_doliny(backend, pytanie, n=DOLINA_N):
    """Hash backendu z modelem i PEŁNEGO promptu kroku 1 zbudowanego z pytania po normalizacji — nie
    z ręcznie podbijanej wersji: edycja tekstu promptu sama unieważnia zamrożone doliny."""
    surowiec = "\0".join([identyfikator_backendu(backend), prompt_typowe(normalizuj_pytanie(pytanie), n)])
    return hashlib.sha256(surowiec.encode("utf-8")).hexdigest()[:16]


def dolina_cel():
    return os.path.expanduser(os.environ.get("TYPOWOSC_DOLINA", "").strip() or DOLINA_LOKALNA)


def _poprawna_lista(typowe):
    return isinstance(typowe, list) and bool(typowe) and all(isinstance(t, str) and t.strip() for t in typowe)


def _wpisy_z_linii(linie):
    """(wpisy-słowniki, liczba linii nieczytelnych) z linii JSONL. Jeden parser dla cache doliny, listy tabu,
    dziennika werdyktów i pliku rodzin; puste linie nie liczą się do żadnej z grup."""
    wpisy, zle = [], 0
    for l in linie:
        if not l.strip():
            continue
        try:
            w = json.loads(l)
        except json.JSONDecodeError:
            w = None
        if isinstance(w, dict):
            wpisy.append(w)
        else:
            zle += 1
    return wpisy, zle


def _czytaj_jsonl(sciezka):
    """(wpisy-słowniki, liczba linii nieczytelnych); brak pliku = ([], 0)."""
    if not os.path.isfile(sciezka):
        return [], 0
    with open(sciezka, encoding="utf-8", errors="replace") as f:
        return _wpisy_z_linii(f)


def _dopisz_jsonl(sciezka, wpisy, zamiast=None):
    """Dopisuje wpisy pod blokadą; urwana ostatnia linia (przerwany zapis) nie skleja się z nowym wpisem. `zamiast`
    dostaje pod tą samą blokadą linie pliku: gdy zwróci wpis, nic nie jest dopisywane i wraca on do wołającego
    (sprawdzenie „czy ktoś już zapisał” i zapis są wtedy jednym krokiem). Bez trafienia zwraca None."""
    import fcntl
    os.makedirs(os.path.dirname(sciezka) or ".", exist_ok=True)
    with open(sciezka, "a+", encoding="utf-8", errors="replace", opener=_otworz_prywatnie) as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        tresc = f.read()
        istniejacy = zamiast(tresc.splitlines()) if zamiast else None
        if istniejacy is not None:
            return istniejacy
        f.seek(0, os.SEEK_END)
        f.write(("\n" if tresc and not tresc.endswith("\n") else "")
                + "".join(json.dumps(w, ensure_ascii=False) + "\n" for w in wpisy))
    return None


def _ostatni_wpis(linie, klucz):
    """Ostatni poprawny wpis o danym kluczu (odświeżenie dopisuje, nie przepisuje) albo None."""
    for w in reversed(_wpisy_z_linii(linie)[0]):
        if w.get("klucz") == klucz and _poprawna_lista(w.get("typowe")):
            return w
    return None


def dolina_czytaj(sciezka, klucz):
    if not os.path.isfile(sciezka):
        return None
    try:
        with open(sciezka, encoding="utf-8", errors="replace") as f:
            return _ostatni_wpis(f.read().splitlines(), klucz)
    except OSError as e:
        ostrzez(f"cache doliny {sciezka} nieczytelny ({e}) — losuję nową dolinę, niezamrożoną")
        return None


def _otworz_prywatnie(sciezka, flagi):
    return os.open(sciezka, flagi, 0o600)  # w pliku są odpowiedzi wygenerowane dla pytania użytkownika


def dolina_zapisz(sciezka, wpis, nadpisz):
    """Dopisuje wpis i zwraca wpis, który OBOWIĄZUJE. Bez `nadpisz` wygrywa pierwszy zapis: dwie sesje nad
    tym samym nowym pytaniem wylosowały różne listy, a zamrożona ma być jedna — druga bierze ją zamiast
    własnej. Sprawdzenie i zapis są pod jedną blokadą; model nie jest wołany pod nią (losowanie jest przed)."""
    zamiast = None if nadpisz else (lambda linie: _ostatni_wpis(linie, wpis["klucz"]))
    return _dopisz_jsonl(sciezka, [wpis], zamiast) or wpis


def dolina_pobierz(backend, pytanie, polityka=CACHE_UZYJ):
    """(lista T, opis źródła). Źródło "cache" = zamrożona wcześniej, "nowa" = wylosowana teraz;
    "zapis" mówi, czy nowa trafiła do cache ("ok"), czy nie miała ("bez cache"), czy się nie udało ("BŁĄD: …")."""
    klucz = klucz_doliny(backend, pytanie)
    sciezka = dolina_cel()
    if polityka == CACHE_UZYJ:
        w = dolina_czytaj(sciezka, klucz)
        if w:
            return list(w["typowe"]), {"zrodlo": "cache", "klucz": klucz, "ts": w.get("ts"), "zapis": None}
    typowe = typowe_odpowiedzi(backend, pytanie)
    info = {"zrodlo": "nowa", "klucz": klucz, "ts": teraz(), "zapis": "bez cache"}
    if polityka == CACHE_BRAK:
        return typowe, info
    wpis = {"klucz": klucz, "ts": info["ts"], "backend": identyfikator_backendu(backend), "typowe": typowe}
    try:
        obowiazuje = dolina_zapisz(sciezka, wpis, nadpisz=(polityka == CACHE_ODSWIEZ))
    except OSError as e:
        # Cisza byłaby powrotem do starego błędu: pomiar się uda, ale kolejny zmierzy wobec innej doliny.
        ostrzez(f"cache doliny {sciezka} niedostępny ({e}) — dolina NIE jest zamrożona, "
                "kolejny przebieg może mierzyć wobec innej")
        info["zapis"] = f"BŁĄD: {e}"
        return typowe, info
    if obowiazuje is not wpis:  # inna sesja zdążyła zamrozić dolinę tego pytania w trakcie naszego losowania
        return list(obowiazuje["typowe"]), {"zrodlo": "cache", "klucz": klucz, "ts": obowiazuje.get("ts"),
                                            "zapis": None}
    info["zapis"] = "ok"
    return typowe, info


def opis_doliny(d):
    k = d["klucz"][:8]
    if d["zrodlo"] == "cache":
        return f"zamrożona z cache, zapisana {d['ts']}, klucz {k}; --odswiez losuje od nowa"
    if d["zapis"] == "ok":
        return f"nowa, zamrożona w cache, klucz {k}; kolejne przebiegi tego pytania mierzą wobec niej"
    if d["zapis"] == "bez cache":
        return "nowa, bez cache; kolejny przebieg wylosuje inną"
    return "nowa, ⚠️ cache niedostępny, dolina niezamrożona; kolejny przebieg wylosuje inną"


def ocen(backend, pytanie, typowe, propozycje, tabu):
    lista_t = "\n".join(f"T{i}. {t}" for i, t in enumerate(typowe, 1))
    lista_p = "\n".join(f"P{i}. {p}" for i, p in enumerate(propozycje, 1))
    lista_r = "\n".join(f"R{i}. {r}" for i, r in enumerate(tabu, 1)) or "(pusta)"
    prompt = (
        "Jesteś miernikiem typowości. Nie używaj cudzysłowów wewnątrz tekstów. Odpowiedz wyłącznie JSON-em, bez komentarza i bez bloku kodu:\n"
        "{\"oceny\": [{\"nr\": 1, \"typowosc\": 0.0, \"najblizsza\": \"T1\", \"powtorka\": null, "
        "\"mechanizm\": \"…\", \"dlaczego\": \"…\"}, …]}\n"
        "Dla każdej propozycji P oceń typowosc od 0 do 1: 1 = to jedna z odpowiedzi T w innych słowach "
        "albo ten sam mechanizm działania; wysoko także wtedy, gdy to oczywisty wybór przeciętnego modelu, "
        "nawet jeśli nie ma go na liście T; 0 = inny mechanizm, którego przeciętny model by nie podał. "
        "Oceniaj mechanizm, nie słownictwo. Nie oceniaj jakości.\n"
        "powtorka: numer R (np. \"R3\"), jeśli propozycja używa tego samego mechanizmu co pozycja z listy "
        "WCZEŚNIEJ UŻYTE, inaczej null. Dziedzina może być inna — liczy się mechanizm.\n"
        "mechanizm: abstrakcyjny opis mechanizmu propozycji, najwyżej 12 słów, BEZ nazw własnych, firm, "
        "systemów, produktów, osób i szczegółów zadania (np. „losowanie źródła inspiracji spoza modelu”).\n\n"
        f"PYTANIE:\n{pytanie}\n\nODPOWIEDZI TYPOWE:\n{lista_t}\n\nWCZEŚNIEJ UŻYTE:\n{lista_r}\n\n"
        f"PROPOZYCJE:\n{lista_p}"
    )
    dane = wyciagnij_json(zapytaj(backend, prompt))
    oceny = dane.get("oceny") if isinstance(dane, dict) else dane
    po_nr = {}
    for o in oceny or []:
        try:
            po_nr[int(o["nr"])] = o
        except (KeyError, TypeError, ValueError):
            continue
    if set(po_nr) != set(range(1, len(propozycje) + 1)):
        raise Nieczytelne(f"sędzia ocenił {len(po_nr)} z {len(propozycje)} propozycji: {str(dane)[:300]}")
    for o in po_nr.values():
        # Brak liczby to nieczytelna odpowiedź, a nie zero: domyślne 0 dawało po cichu werdykt POZA.
        try:
            o["typowosc"] = float(o["typowosc"])
        except (KeyError, TypeError, ValueError):
            raise Nieczytelne(f"sędzia nie podał liczbowej typowości: {str(o)[:200]}") from None
        if not 0 <= o["typowosc"] <= 1:
            raise Nieczytelne(f"typowość spoza zakresu 0–1: {o['typowosc']}")
    return [po_nr[i] for i in range(1, len(propozycje) + 1)]


def _z_ponowieniem(kto, pytaj):
    """Wynik `pytaj()`. Nieczytelną odpowiedź ponawia raz: pomiar to kilkanaście wywołań i jeden zepsuty JSON nie
    może unieważniać całości. Druga nieczytelna odpowiedź z rzędu to odmowa."""
    for _ in range(2):
        try:
            return pytaj()
        except Nieczytelne as e:
            blad = e
    odmawiam(f"{kto} dwa razy z rzędu odpowiedział nieczytelnie: {blad}")


def jedna_ocena(backend, pytanie, typowe, propozycja, tabu):
    """Jedna propozycja w jednym wywołaniu sędziego; nieczytelna odpowiedź jest ponawiana raz."""
    return _z_ponowieniem("sędzia", lambda: ocen(backend, pytanie, typowe, [propozycja], tabu)[0])


def ocen_osobno(backend, pytanie, typowe, propozycje, tabu, powtorzen):
    """Seria `powtorzen` ocen dla każdej propozycji, każda z OSOBNEGO wywołania sędziego. Sędzia pytany o cały
    plik naraz oceniał propozycję zależnie od sąsiadów (0,40–0,75 dla tego samego pomysłu, dziennik pomysłów
    2026-11-03), a mediana przebiegów tego nie usuwała. Pierwsze wywołanie idzie przed pulą: martwy backend
    kończy pomiar jednym komunikatem, nie serią."""
    from concurrent.futures import ThreadPoolExecutor
    try:
        rownolegle = int(os.environ.get("TYPOWOSC_ROWNOLEGLE", "").strip() or ROWNOLEGLE)
    except ValueError:
        rownolegle = 0
    if rownolegle < 1:
        odmawiam(f"TYPOWOSC_ROWNOLEGLE={os.environ.get('TYPOWOSC_ROWNOLEGLE')} — oczekiwana liczba całkowita ≥ 1")
    zadania = [i for i in range(len(propozycje)) for _ in range(powtorzen)]

    def wykonaj(i):
        return jedna_ocena(backend, pytanie, typowe, propozycje[i], tabu)

    oceny = [wykonaj(zadania[0])]
    if len(zadania) > 1:
        with ThreadPoolExecutor(max_workers=min(rownolegle, len(zadania) - 1)) as pula:
            oceny += list(pula.map(wykonaj, zadania[1:]))
    return [[o for i, o in zip(zadania, oceny) if i == nr] for nr in range(len(propozycje))]


def zloz_werdykt(seria, tabu, cos, prog_emb):
    """Werdykt jednej propozycji z kompletu powtórzeń. Sędzia rozstrzyga tylko wtedy, gdy wszystkie powtórzenia
    leżą po tej samej stronie progu; gdy leżą po obu, werdykt brzmi NIEZGODNE, a nie ten wygodniejszy. Powtórka
    z listy tabu wymaga większości powtórzeń wskazujących tę samą pozycję. Opis (mechanizm, uzasadnienie) pochodzi
    z powtórzenia o ocenie środkowej."""
    po_ocenie = sorted(seria, key=lambda o: o["typowosc"])
    oceny = [o["typowosc"] for o in po_ocenie]
    srodek = po_ocenie[len(po_ocenie) // 2]
    glosy = {}
    for o in seria:
        m = re.fullmatch(r"R(\d+)", str(o.get("powtorka") or "").strip())
        if m and 1 <= int(m.group(1)) <= len(tabu):
            glosy[int(m.group(1))] = glosy.get(int(m.group(1)), 0) + 1
    nr, ile = max(glosy.items(), key=lambda g: g[1], default=(None, 0))
    powtorka = tabu[nr - 1] if ile * 2 > len(seria) else None
    w_dolinie = [x >= PROG_SEDZIEGO for x in oceny]
    powod = None
    if all(w_dolinie):
        werdykt = "DOLINA"
    elif any(w_dolinie):
        werdykt, powod = "NIEZGODNE", f"powtórzenia sędziego po obu stronach progu {PROG_SEDZIEGO}"
    elif powtorka:
        werdykt = "POWTÓRKA"
    elif cos is not None and cos >= prog_emb:
        # Embedding ma wysoką precyzję tylko przy wysokim cos (parafraza krótkiego zdania: 0,96), a dla długich
        # zdań technicznych leży ~0,55 na wszystkim — dlatego może podnieść alarm (POZA → NIEZGODNE), ale nie
        # zbić werdyktu DOLINA.
        werdykt, powod = "NIEZGODNE", f"sędzia mówi poza, a embedding widzi parafrazę (cos ≥ {prog_emb})"
    else:
        werdykt = "POZA"
    return {"werdykt": werdykt, "sedzia": statistics.median(oceny), "oceny": oceny, "powod": powod, "cos": cos,
            "najblizsza": srodek.get("najblizsza"), "powtorka": powtorka,
            "mechanizm": str(srodek.get("mechanizm") or "").strip(), "dlaczego": srodek.get("dlaczego", "")}


def embeddingi(teksty):
    url = os.environ.get("TYPOWOSC_EMBED_URL")
    if not url:
        return None
    cialo = {"input": teksty}
    if os.environ.get("TYPOWOSC_EMBED_MODEL"):
        cialo["model"] = os.environ["TYPOWOSC_EMBED_MODEL"]
    req = urllib.request.Request(url, json.dumps(cialo).encode(), {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return [d["embedding"] for d in json.load(r)["data"]]
    except Exception as e:  # warstwa pomocnicza: jej brak nie unieważnia sędziego, ale musi być widoczny
        print(f"⚠️ embeddingi niedostępne ({e}) — werdykt tylko z sędziego", file=sys.stderr)
        return None


def kosinus(a, b):
    return sum(x * y for x, y in zip(a, b)) / math.sqrt(sum(x * x for x in a) * sum(y * y for y in b))


def tabu_cel():
    """("ssh", host, ścieżka) albo ("plik", ścieżka) — z zawężeniem wspólnej listy do katalogów."""
    cel = os.environ.get("TYPOWOSC_TABU", "").strip() or TABU_LOKALNE
    tylko_w = [p for p in os.environ.get("TYPOWOSC_TABU_TYLKO_W", "").split(":") if p]
    if cel.startswith("ssh://"):
        cwd = os.path.realpath(os.getcwd())
        if tylko_w and not any(cwd == os.path.realpath(p) or cwd.startswith(os.path.realpath(p) + os.sep)
                               for p in tylko_w):
            return ("plik", TABU_LOKALNE)
        host, _, sciezka = cel[len("ssh://"):].partition("/")
        if not host or not sciezka:
            odmawiam(f"TYPOWOSC_TABU={cel} — oczekiwane ssh://host/ścieżka")
        return ("ssh", host, sciezka)
    return ("plik", os.path.expanduser(cel))


def _zdalna(sciezka):
    # ~/… rozwija powłoka zdalna, reszta cytowana
    return '"$HOME"/' + shlex.quote(sciezka[2:]) if sciezka.startswith("~/") else shlex.quote(sciezka)


def _tabu_linie(cel, ostatnie=None):
    """Linie listy tabu: `ostatnie` = tyle końcowych (okno sędziego), None = cała historia. Brak pliku to pusta
    lista. Plik, którego nie da się przeczytać, to odmowa: pusta lista wyglądałaby jak brak wpisów."""
    if cel[0] == "ssh":
        p = _zdalna(cel[2])
        czytaj = f"tail -n {ostatnie} {p}" if ostatnie else f"cat {p}"
        r = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", cel[1],
                            f"if test -f {p}; then {czytaj}; fi"],
                           capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL)
        if r.returncode != 0:
            odmawiam(f"lista tabu na {cel[1]} nieosiągalna: {r.stderr.strip()[-200:]}")
        return r.stdout.splitlines()
    if not os.path.isfile(cel[1]):
        return []
    try:
        with open(cel[1], encoding="utf-8") as f:
            linie = f.read().splitlines()
    except OSError as e:
        odmawiam(f"lista tabu {cel[1]} nieczytelna ({e.strerror or e})")
    return linie[-ostatnie:] if ostatnie else linie


def tabu_czytaj(cel):
    """Mechanizmy z okna sędziego: ostatnie TABU_OKNO wpisów."""
    return [w["mechanizm"] for w in _wpisy_z_linii(_tabu_linie(cel, TABU_OKNO))[0] if "mechanizm" in w]


def tabu_historia(cel):
    """Cała lista tabu jako wpisy z mechanizmem. Okno sędziego to tylko jej koniec; rodziny liczy się z całości."""
    return [w for w in _wpisy_z_linii(_tabu_linie(cel))[0]
            if isinstance(w.get("mechanizm"), str) and w["mechanizm"].strip()]


def tabu_dopisz(cel, wpisy):
    dane = "".join(json.dumps(w, ensure_ascii=False) + "\n" for w in wpisy)
    if cel[0] == "ssh":
        p = _zdalna(cel[2])
        r = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", cel[1],
                            f'mkdir -p "$(dirname {p})" && flock {p}.lock tee -a {p} >/dev/null'],
                           input=dane, capture_output=True, text=True, timeout=30)
        if r.returncode != 0:
            odmawiam(f"zapis listy tabu na {cel[1]} nieudany: {r.stderr.strip()[-200:]}")
    else:
        import fcntl
        os.makedirs(os.path.dirname(cel[1]), exist_ok=True)
        with open(cel[1], "a", encoding="utf-8") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            f.write(dane)


def opis_celu(cel):
    return f"{cel[1]}:{cel[2]}" if cel[0] == "ssh" else cel[1]


# --- Pliki obok cache doliny: dziennik werdyktów i rodziny -----------------------------------------

def obok_doliny(nazwa):
    return os.path.join(os.path.dirname(dolina_cel()), nazwa)


def _dopisz_obok(nazwa, opis, wpisy, skutek):
    """Dopisuje do pliku obok cache doliny. Niedostępny plik nie przerywa pracy, ale jest zgłaszany razem ze
    skutkiem: cichy brak wpisów wyglądałby potem jak dane."""
    sciezka = obok_doliny(nazwa)
    try:
        _dopisz_jsonl(sciezka, wpisy)
    except OSError as e:
        ostrzez(f"{opis} {sciezka} niedostępny ({e}) — {skutek}")


# --- Dziennik werdyktów: mianownik dla „POZA" -----------------------------------------------------
# Lista tabu to wyłącznie propozycje, które przeszły: 80 × POZA i 2 × NIEZGODNE na 82 wpisy (2026-12-12) nie mówi,
# ile propozycji sędzia odrzucił. Tu trafia każdy werdykt zwykłego pomiaru.

def werdykty_dopisz(backend, dolina, wyniki, zapisz):
    """Każdy werdykt pomiaru, bez treści pytania i propozycji."""
    ts, przebieg, ident = teraz(), secrets.token_hex(4), identyfikator_backendu(backend)
    _dopisz_obok(WERDYKTY_PLIK, "dziennik werdyktów",
                 [{"ts": ts, "przebieg": przebieg, "klucz": dolina["klucz"], "backend": ident,
                   "werdykt": w["werdykt"], "sedzia": w["sedzia"], "oceny": w["oceny"], "zapisz": bool(zapisz)}
                  for w in wyniki],
                 "ten pomiar nie wejdzie do rozkładu (--rozklad)")


def _czas(ts):
    """Znacznik czasu wpisu jako data ze strefą albo None, gdy nie da się go odczytać. Znacznik bez strefy jest
    czasem lokalnym: porównanie daty ze strefą i bez niej kończy się wyjątkiem."""
    try:
        d = datetime.datetime.fromisoformat(str(ts))
    except ValueError:
        return None
    return d if d.tzinfo else d.astimezone()


def rozklad(dni=None):
    """Rozkład zapisanych werdyktów. Pusty dziennik to odmowa: brak danych nie jest zerem."""
    sciezka = obok_doliny(WERDYKTY_PLIK)
    try:
        wpisy, zle = _czytaj_jsonl(sciezka)
    except OSError as e:
        odmawiam(f"dziennik werdyktów {sciezka} nieczytelny ({e})")
    datowane = [(c, w) for w in wpisy for c in [_czas(w.get("ts"))] if c and isinstance(w.get("werdykt"), str)]
    zle += len(wpisy) - len(datowane)
    if dni is not None:
        granica = datetime.datetime.now().astimezone() - datetime.timedelta(days=dni)
        datowane = [(c, w) for c, w in datowane if c >= granica]
    okres = f" z ostatnich {dni} dni" if dni is not None else ""
    if not datowane:
        odmawiam(f"brak zapisanych werdyktów{okres} w {sciezka} — rozkładu nie da się policzyć (dziennik powstaje "
                 "przy zwykłym pomiarze; pusty to brak danych, nie zero)")
    n = len(datowane)
    licznik = collections.Counter(w["werdykt"] for _, w in datowane)
    przebiegi = collections.defaultdict(set)
    for _, w in datowane:
        przebiegi[w.get("przebieg") or w.get("ts")].add(w["werdykt"])
    cale_poza = sum(1 for werdykty in przebiegi.values() if werdykty == {"POZA"})
    daty = sorted(c.astimezone().date() for c, _ in datowane)  # w strefie tej maszyny, nie w strefie wpisu
    print(f"dziennik werdyktów{okres}: {sciezka} · od {daty[0]} do {daty[-1]} · "
          f"przebiegów: {len(przebiegi)} · propozycji: {n}" + (f" · nieczytelnych linii: {zle}" if zle else ""))
    for werdykt, ile in licznik.most_common():
        print(f"  {werdykt:<9} {ile:>4}  {ile / n:>4.0%}")
    print(f"przebiegów, w których wszystko wyszło POZA: {cale_poza} z {len(przebiegi)}")
    # Pomiar z --zapisz to wynik końcowy protokołu: propozycji, które wróciły do kroku 3, już w nim nie ma, więc
    # udział POZA jest tam zawyżony doborem. Stąd osobne liczby dla obu rodzajów pomiaru.
    for opis, z_zapisem in (("z --zapisz (wynik końcowy)", True), ("bez --zapisz", False)):
        werdykty = [w["werdykt"] for _, w in datowane if bool(w.get("zapisz")) == z_zapisem]
        if werdykty:
            poza = werdykty.count("POZA")
            print(f"pomiary {opis}: POZA {poza} z {len(werdykty)} ({poza / len(werdykty):.0%})")
    udzial_poza = licznik.get("POZA", 0) / n
    if n < ROZKLAD_MIN_N:
        print(f"za mało danych na wniosek: {n} propozycji, potrzeba co najmniej {ROZKLAD_MIN_N}")
    elif udzial_poza >= ROZKLAD_ALARM_POZA:
        print(f"⚠️ POZA to {udzial_poza:.0%} werdyktów. Tak wygląda skuteczny protokół, ale tak samo wygląda sędzia, "
              "który doliny nie widzi. Rozstrzyga kontrola: zmierz odpowiedź, o której wiesz, że jest doliną "
              "bieżącego pytania; jeśli wyjdzie POZA, przyrząd jej nie łapie.")


# --- Rodziny mechanizmów: nawyki protokołu z całej historii listy tabu -----------------------------
# Okno sędziego (TABU_OKNO) nie widzi starszych wpisów, a ten sam ruch wraca po tygodniach w innych słowach
# i w innej dziedzinie. Rodziny powstają w dwóch krokach, jak etykiety w arXiv 2609.33936: drugi model najpierw
# proponuje kilka rodzin, potem przypisuje każdy mechanizm do jednej z nich albo do „inne". Nazwy nadawane bez
# zamkniętej listy rozbijały jeden ruch na kilka rodzin (pomiar 2026-12-12: 56 nazw na 85 wpisów,
# 39 jednoelementowych). Prompt sędziego się nie zmienia: to podpowiedź dla generatora, nie nowy werdykt.

def _klucz_tekstu(tekst):
    """Klucz porównania mechanizmów i nazw rodzin: bez wielkości liter, układu spacji i ogonków. Model przepisuje
    nazwy niedokładnie, a ten sam mechanizm bywa na liście tabu z ogonkami i bez."""
    s = unicodedata.normalize("NFKD", " ".join(tekst.split()).casefold().replace("ł", "l"))
    return "".join(c for c in s if not unicodedata.combining(c))


def _slownik_rodzin(nazwy):
    """{klucz nazwy: nazwa} dla rodzin z listy i dla RODZINA_INNE: jedyne nazwy, które wolno przypisać."""
    return {_klucz_tekstu(n): n for n in [*nazwy, RODZINA_INNE]}


def id_taksonomii(nazwy):
    return hashlib.sha256("\0".join(_klucz_tekstu(n) for n in nazwy).encode("utf-8")).hexdigest()[:8]


def prompt_taksonomii(mechanizmy):
    lista = "\n".join(f"M{i}. {m}" for i, m in enumerate(mechanizmy, 1))
    return (
        "Nie używaj cudzysłowów wewnątrz tekstów. Odpowiedz wyłącznie JSON-em, bez komentarza i bez bloku kodu: "
        "{\"rodziny\": [\"…\", …]}.\n"
        f"Poniżej są opisy mechanizmów pomysłów z wielu różnych zadań. Zaproponuj od {RODZINY_PROSBA[0]} do "
        f"{RODZINY_PROSBA[1]} RODZIN: ogólnych ruchów, które wracają w różnych dziedzinach. Nazwa rodziny ma najwyżej "
        f"{RODZINY_PROSBA_SLOW} słów, nazywa ruch ogólniej niż którykolwiek opis z listy i żadnego z nich nie "
        "przepisuje; bez nazw własnych i bez słów z dziedziny zadania (wzór formy, nie podpowiedź: „odwrócenie "
        "kolejności kroków”, „przeniesienie kosztu na inną stronę”). Rodziny mają być rozłączne: dwa ruchy, które "
        "różnią się tylko dziedziną albo rodzajem sygnału, to jedna rodzina. Rodzina ma sens tylko wtedy, gdy pasują "
        "do niej co najmniej trzy mechanizmy z listy; mechanizmów jednorazowych nie upychaj na siłę.\n\n"
        f"MECHANIZMY:\n{lista}"
    )


def prompt_przypisania(mechanizmy, nazwy):
    lista_m = "\n".join(f"M{i}. {m}" for i, m in enumerate(mechanizmy, 1))
    lista_r = "\n".join(f"- {n}" for n in nazwy)
    return (
        "Nie używaj cudzysłowów wewnątrz tekstów. Odpowiedz wyłącznie JSON-em, bez komentarza i bez bloku kodu: "
        "{\"przypisania\": [{\"nr\": 1, \"rodzina\": \"…\"}, …]}.\n"
        "Każdemu mechanizmowi M przypisz JEDNĄ rodzinę z listy RODZINY, przepisując jej nazwę dosłownie. Liczy się "
        f"ruch, nie dziedzina i nie słownictwo. Gdy żaden ruch z listy nie pasuje, wpisz {RODZINA_INNE}; nie dopasowuj "
        "na siłę.\n\n"
        f"RODZINY:\n{lista_r}\n\nMECHANIZMY:\n{lista_m}"
    )


def zaproponuj_rodziny(backend, mechanizmy):
    """Lista nazw rodzin zaproponowana przez drugi model na podstawie podanych mechanizmów."""
    def pytaj():
        dane = wyciagnij_json(zapytaj(backend, prompt_taksonomii(mechanizmy)))
        lista = dane.get("rodziny") if isinstance(dane, dict) else dane
        nazwy, widziane = [], {_klucz_tekstu(RODZINA_INNE)}
        for x in lista if isinstance(lista, list) else []:
            nazwa = " ".join(str(x).split())
            if nazwa and _klucz_tekstu(nazwa) not in widziane:
                widziane.add(_klucz_tekstu(nazwa))
                nazwy.append(nazwa)
        if not RODZINY_ILE[0] <= len(nazwy) <= RODZINY_ILE[1] or any(len(n.split()) > RODZINY_SLOW for n in nazwy):
            raise Nieczytelne(f"oczekiwano od {RODZINY_ILE[0]} do {RODZINY_ILE[1]} nazw rodzin po najwyżej "
                              f"{RODZINY_SLOW} słów: {str(dane)[:300]}")
        return nazwy
    return _z_ponowieniem("model proponujący rodziny", pytaj)


def przypisz_rodziny(backend, mechanizmy, nazwy):
    """Rodzina każdego mechanizmu z partii, w kolejności wejścia: nazwa z listy albo RODZINA_INNE. Nazwa spoza listy
    to odpowiedź nieczytelna, a nie „inne": rodzina zgadnięta wyglądałaby w rankingu jak prawdziwa."""
    dozwolone = _slownik_rodzin(nazwy)

    def pytaj():
        dane = wyciagnij_json(zapytaj(backend, prompt_przypisania(mechanizmy, nazwy)))
        po_nr = {}
        for p in (dane.get("przypisania") if isinstance(dane, dict) else dane) or []:
            try:
                po_nr[int(p["nr"])] = dozwolone.get(_klucz_tekstu(str(p["rodzina"])))
            except (KeyError, TypeError, ValueError):
                continue
        if set(po_nr) != set(range(1, len(mechanizmy) + 1)) or not all(po_nr.values()):
            raise Nieczytelne(f"model przypisał do rodzin z listy {sum(1 for v in po_nr.values() if v)} "
                              f"z {len(mechanizmy)} mechanizmów: {str(dane)[:300]}")
        return [po_nr[i] for i in range(1, len(mechanizmy) + 1)]
    return _z_ponowieniem("model przypisujący rodziny", pytaj)


def rodziny_stan():
    """(ostatnia taksonomia albo None, {klucz mechanizmu: rodzina} przypisane w TEJ taksonomii)."""
    sciezka = obok_doliny(RODZINY_PLIK)
    try:
        wpisy, _ = _czytaj_jsonl(sciezka)
    except OSError as e:
        ostrzez(f"plik rodzin {sciezka} nieczytelny ({e}) — proponuję rodziny od nowa")
        return None, {}
    taks = None
    for w in wpisy:
        if isinstance(w.get("rodziny"), list) and w.get("tax") and isinstance(w.get("wpisow"), int):
            taks = w
    if not taks:
        return None, {}
    dozwolone = _slownik_rodzin(taks["rodziny"])
    przypisane = {}
    for w in wpisy:
        if w.get("tax") == taks["tax"] and isinstance(w.get("mechanizm"), str) and isinstance(w.get("rodzina"), str):
            nazwa = dozwolone.get(_klucz_tekstu(w["rodzina"]))
            if nazwa:
                przypisane[_klucz_tekstu(w["mechanizm"])] = nazwa
    return taks, przypisane


def _rodziny_zapamietaj(wpisy):
    _dopisz_obok(RODZINY_PLIK, "plik rodzin", wpisy,
                 "kolejne uruchomienie zaproponuje i przypisze rodziny od nowa, być może inaczej")


def rodziny_uzupelnij(historia):
    """(taksonomia, {klucz mechanizmu: rodzina} dla całej historii, liczba teraz przypisanych). Rodziny proponuje
    się raz i ponownie dopiero wtedy, gdy lista tabu urosła dwukrotnie: częstsza zmiana przestawiałaby ranking
    między uruchomieniami. Model jest wołany tylko wtedy, gdy czegoś brakuje."""
    taks, przypisane = rodziny_stan()
    # Jeden wpis na mechanizm, w kolejności OSTATNIEGO wystąpienia: koniec tej listy to ruchy używane ostatnio.
    ostatnie = {}
    for w in reversed(historia):
        ostatnie.setdefault(_klucz_tekstu(w["mechanizm"]), w["mechanizm"])
    mechanizmy = list(reversed(ostatnie.values()))
    backend = functools.lru_cache(maxsize=None)(wybierz_backend)  # pytany raz i dopiero, gdy model jest potrzebny
    if taks is None or len(historia) >= 2 * max(1, taks["wpisow"]):
        proponujacy = backend_propozycji(backend())
        ident = identyfikator_backendu(proponujacy)  # zły wiersz polecenia kończy się odmową tutaj, przed wywołaniem
        komunikaty = io.StringIO()
        try:
            with contextlib.redirect_stderr(komunikaty):
                nazwy = zaproponuj_rodziny(proponujacy, mechanizmy[-RODZINY_PROBKA:])
        except SystemExit:
            # Pierwsza propozycja jest konieczna. Ponowna (po podwojeniu listy) nie: model propozycji bywa niedostępny
            # albo ma dzienny limit, a ranking według starszych rodzin jest lepszy niż żaden.
            if taks is None:
                sys.stderr.write(komunikaty.getvalue())
                raise
            powod = komunikaty.getvalue().strip().removeprefix("ODMAWIAM: ")[:200]
            ostrzez(f"nie udało się zaproponować rodzin od nowa ({powod}) — ranking według rodzin "
                    f"z {str(taks['ts'])[:10]}; kolejne uruchomienie spróbuje ponownie")
        else:
            sys.stderr.write(komunikaty.getvalue())
            nowa = {"ts": teraz(), "backend": ident, "tax": id_taksonomii(nazwy), "rodziny": nazwy,
                    "wpisow": len(historia)}
            if taks is None or nowa["tax"] != taks["tax"]:
                przypisane = {}  # przypisania należą do poprzedniej listy rodzin
            taks = nowa
            _rodziny_zapamietaj([taks])
    brak = [m for m in mechanizmy if _klucz_tekstu(m) not in przypisane]
    for i in range(0, len(brak), RODZINY_PARTIA):
        partia = brak[i:i + RODZINY_PARTIA]
        nazwy_partii = przypisz_rodziny(backend(), partia, taks["rodziny"])
        przypisane.update((_klucz_tekstu(m), r) for m, r in zip(partia, nazwy_partii))
        _rodziny_zapamietaj([{"ts": teraz(), "tax": taks["tax"], "mechanizm": m, "rodzina": r}
                             for m, r in zip(partia, nazwy_partii)])
    return taks, przypisane, len(brak)


def rodziny(n=RODZINY_N):
    """N rodzin mechanizmów obecnych w największej liczbie przebiegów, z całej listy tabu."""
    cel = tabu_cel()
    historia = tabu_historia(cel)
    if len(historia) < RODZINY_MIN_WPISOW:
        odmawiam(f"lista tabu {opis_celu(cel)} ma {len(historia)} wpisów — za mało historii na rodziny (potrzeba "
                 f"{RODZINY_MIN_WPISOW}); to brak danych, nie brak nawyków")
    taks, przypisane, teraz_przypisanych = rodziny_uzupelnij(historia)
    grupy = collections.defaultdict(list)
    for w in historia:
        grupy[przypisane[_klucz_tekstu(w["mechanizm"])]].append(w)
    poza = grupy.pop(RODZINA_INNE, [])

    def przebiegow(wpisy):
        # Jeden przebieg z --zapisz dopisuje swoje wpisy z jednym znacznikiem czasu; host odróżnia dwie maszyny,
        # które zapisały na wspólną listę w tej samej sekundzie.
        return len({(w.get("host"), w.get("ts")) for w in wpisy})

    ranking = sorted(grupy.items(), key=lambda g: (-przebiegow(g[1]), -len(g[1]), g[0]))
    wszystkich = przebiegow(historia)
    print(f"rodziny mechanizmów z całej listy tabu ({opis_celu(cel)}): wpisów {len(historia)} · przebiegów {wszystkich} "
          f"· rodzin {len(taks['rodziny'])} (zaproponowane {str(taks['ts'])[:10]} przy {taks['wpisow']} wpisach) "
          f"· poza rodzinami {len(poza)} · teraz przypisanych mechanizmów: {teraz_przypisanych}")
    if not ranking:
        print("żaden mechanizm nie trafił do żadnej rodziny: protokół nie ma jeszcze nawyku albo rodziny są nietrafione")
        return
    for i, (nazwa, wpisy) in enumerate(ranking[:n], 1):
        print(f"  {i}. {nazwa} — {przebiegow(wpisy)} z {wszystkich} przebiegów, wpisów {len(wpisy)} "
              f"({len(wpisy) / len(historia):.0%})")
        print(f"       ostatnio: {wpisy[-1]['mechanizm']}")
    pierwsza = ranking[0][0]
    if len(historia) >= 2 * RODZINY_OKNO:
        def w_oknie(wpisy):
            return sum(1 for w in wpisy if przypisane[_klucz_tekstu(w["mechanizm"])] == pierwsza)

        print(f"najczęstsza rodzina w ostatnich {RODZINY_OKNO} wpisach: {w_oknie(historia[-RODZINY_OKNO:])}, "
              f"w poprzednich {RODZINY_OKNO}: {w_oknie(historia[-2 * RODZINY_OKNO:-RODZINY_OKNO])}")
    if przebiegow(ranking[0][1]) < 2:
        print("żadna rodzina nie wraca w więcej niż jednym przebiegu: to raczej tematy pytań niż nawyk protokołu")
    else:
        print("To nawyki protokołu, nie dolina modelu. Rodzina obecna w jednym przebiegu to zwykle temat pytania.")


def zmierz(pytanie, propozycje, tabu=(), cache=CACHE_UZYJ, powtorzen=POWTORZEN):
    backend = wybierz_backend()
    typowe, dolina = dolina_pobierz(backend, pytanie, cache)
    tabu = list(tabu)
    serie = ocen_osobno(backend, pytanie, typowe, propozycje, tabu, powtorzen)
    wektory = embeddingi(typowe + propozycje)
    prog_emb = float(os.environ.get("TYPOWOSC_EMBED_PROG", "0.82"))
    wyniki = []
    for i, (p, seria) in enumerate(zip(propozycje, serie)):
        cos = max(kosinus(wektory[len(typowe) + i], w) for w in wektory[: len(typowe)]) if wektory else None
        wyniki.append({"propozycja": p, **zloz_werdykt(seria, tabu, cos, prog_emb)})
    return backend, typowe, wyniki, dolina


def opis_ocen(w):
    """„sędzia 0.40 (0.12–0.55, n=3)": mediana, skrajne oceny i liczba powtórzeń."""
    oceny = w["oceny"]
    zakres = f"{oceny[0]:.2f}–{oceny[-1]:.2f}, " if len(oceny) > 1 else ""
    return f"sędzia {w['sedzia']:.2f} ({zakres}n={len(oceny)})"


def drukuj(backend, typowe, wyniki, tabu_info=None, dolina=None):
    powt = len(wyniki[0]["oceny"]) if wyniki else 0
    warstwy = f"sędzia (każda propozycja osobno, powtórzeń: {powt})"
    warstwy += " + embeddingi" if wyniki and wyniki[0]["cos"] is not None else ""
    print(f"backend: {identyfikator_backendu(backend)} · warstwy: {warstwy}"
          + (f" · tabu: {tabu_info}" if tabu_info else ""))
    print(f"dolina wg drugiego modelu ({opis_doliny(dolina)}):" if dolina else "dolina wg drugiego modelu:")
    for i, t in enumerate(typowe, 1):
        print(f"  T{i}. {t}")
    for i, w in enumerate(wyniki, 1):
        cos = f" · cos {w['cos']:.2f}" if w["cos"] is not None else ""
        print(f"P{i} {w['werdykt']:<9} {opis_ocen(w)}{cos} · ~{w['najblizsza']} — {w['propozycja']}")
        if w["powod"]:
            print(f"   niezgodne: {w['powod']}")
        if w["powtorka"]:
            print(f"   powtarza z listy tabu: {w['powtorka']}")
        if w["mechanizm"]:
            print(f"   mechanizm: {w['mechanizm']}")
        if w["dlaczego"]:
            print(f"   {w['dlaczego']}")


@contextlib.contextmanager
def srodowisko_testu(**ustaw):
    """Środowisko bez zmiennych użytkownika: TYPOWOSC_*, XDG_CONFIG_HOME i PATH zdjęte i zastąpione przez `ustaw`,
    po wyjściu przywrócone co do wartości; zmienne TYPOWOSC_* wczytane w środku z testowego typowosc.env znikają,
    żeby część na żywo nie odziedziczyła atrapy."""
    klucze = {k for k in os.environ if k.startswith("TYPOWOSC_")} | {"XDG_CONFIG_HOME", "PATH"} | set(ustaw)
    zapis = {k: os.environ.get(k) for k in klucze}
    for k in klucze:
        os.environ.pop(k, None)
    os.environ.update(ustaw)
    try:
        yield
    finally:
        for k in [k for k in os.environ if k.startswith("TYPOWOSC_") and k not in zapis]:
            del os.environ[k]
        for k, v in zapis.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


# Polecenie, którego nie ma: testy na atrapie podmieniają `zapytaj`, a gdyby podmiana nie zadziałała, pomiar
# skończy się odmową („nie daje się uruchomić"), zamiast zadzwonić do prawdziwego modelu.
ATRAPA_POLECENIE = "atrapa-backendu-ktorej-nie-ma"


def srodowisko_atrapy(t):
    """Środowisko testów z podmienionym `zapytaj`: backend „polecenie", a lista tabu, cache doliny, konfiguracja
    i PATH w katalogu tymczasowym `t`."""
    return srodowisko_testu(TYPOWOSC_BACKEND="polecenie", TYPOWOSC_POLECENIE=ATRAPA_POLECENIE,
                            TYPOWOSC_TABU=f"{t}/tabu.jsonl", TYPOWOSC_DOLINA=f"{t}/dolina.jsonl",
                            XDG_CONFIG_HOME=t, PATH=t)


class AtrapaBackendu:
    """Backend, który przy KAŻDYM wywołaniu kroku 1 losuje inną dolinę: losowe żetony w treści i — żeby werdykt
    skakał z konstrukcji, a nie z przypadku (test bez flaków) — pokrywanie naprzemiennie słowa „gamma" albo
    „delta". Sędzia (krok 2) jest czystą funkcją wejścia: propozycja kończąca się słowem, które występuje w którejś
    pozycji T, dostaje 0,8, inna 0,2. Atrapa liczy wywołania obu kroków i odmawia, gdy prompt zmieniono tak, że
    jej założenia (znaczniki w tekście) przestały pasować — zamiast po cichu odpowiadać na coś innego."""
    SLOWA = ("gamma", "delta")

    def __init__(self):
        self.krok1 = 0
        self.krok2 = 0

    def __call__(self, backend, prompt):
        if "PROPOZYCJE:" in prompt:
            if '"oceny"' not in prompt or "ODPOWIEDZI TYPOWE:" not in prompt:
                odmawiam("atrapa nie rozpoznaje promptu sędziego (krok 2) — zmieniono go bez aktualizacji atrapy")
            self.krok2 += 1
            typowe = re.findall(r"^T\d+\. (.*)$", prompt, re.M)
            oceny = [{"nr": int(nr), "typowosc": 0.8 if any(tekst.split()[-1] in t for t in typowe) else 0.2,
                      "najblizsza": "T1", "powtorka": None, "mechanizm": f"mechanizm testowy {nr}", "dlaczego": "atrapa"}
                     for nr, tekst in re.findall(r"^P(\d+)\. (.*)$", prompt, re.M)]
            return json.dumps({"oceny": oceny}, ensure_ascii=False)
        if '"typowe"' not in prompt:
            odmawiam("atrapa nie rozpoznaje promptu kroku 1 (lista T) — zmieniono go bez aktualizacji atrapy")
        self.krok1 += 1
        lista = [f"mechanizm {self.SLOWA[self.krok1 % 2]} wariant {secrets.token_hex(4)}"]
        lista += [f"mechanizm {w} wariant {secrets.token_hex(4)}" for w in ("alfa", "beta", "sigma", "omega")]
        return json.dumps({"typowe": lista}, ensure_ascii=False)


def uruchom_main(argv):
    """Prawdziwe main() w tym samym procesie, z argumentami jak z wiersza poleceń; (kod wyjścia, stdout, stderr)."""
    wyj, err = io.StringIO(), io.StringIO()
    kod = 0
    with contextlib.redirect_stdout(wyj), contextlib.redirect_stderr(err):
        try:
            main(argv)
        except SystemExit as e:
            kod = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    return kod, wyj.getvalue(), err.getvalue()


def test_powtarzalnosci():
    """Dwa przebiegi tego samego pytania mierzą wobec tej samej doliny i dają ten sam werdykt, choć backend
    losuje inną dolinę przy każdym wywołaniu. Bez wywołań modelu i bez dotykania plików użytkownika."""
    import tempfile
    from unittest import mock
    atrapa = AtrapaBackendu()
    modul = sys.modules[__name__]
    pytanie = "Jak ulepszyć kolejkę zadań?"
    with tempfile.TemporaryDirectory(prefix="typowosc-test-") as t, \
            srodowisko_atrapy(t), \
            mock.patch.object(modul, "zapytaj", atrapa):
        propozycje = os.path.join(t, "propozycje.txt")
        with open(propozycje, "w", encoding="utf-8") as f:
            f.write("propozycja oparta na gamma\npropozycja oparta na delta\n")

        def przebieg(*dodatkowe, pyt=pytanie):
            kod, wyj, err = uruchom_main(["--pytanie", pyt, "--propozycje", propozycje, "--json", *dodatkowe])
            try:
                wynik = json.loads(wyj)
            except json.JSONDecodeError:
                odmawiam(f"test powtarzalności: brak wyniku JSON (kod {kod}): {(err or wyj).strip()[-300:]}")
            if kod not in (0, 1):
                odmawiam(f"test powtarzalności: kod wyjścia {kod}: {err.strip()[-300:]}")
            return wynik, err

        def widok(w):  # to, co ma się powtarzać: dolina i werdykty
            return w["typowe"], [x["werdykt"] for x in w["wyniki"]]

        # 0. Kontrola przyrządu: BEZ cache dwa przebiegi muszą się rozjechać — inaczej „te same” niczego nie dowodzi.
        (p1, _), (p2, _) = przebieg("--bez-cache"), przebieg("--bez-cache")
        if p1["typowe"] == p2["typowe"] or widok(p1)[1] == widok(p2)[1]:
            odmawiam("atrapa albo --bez-cache nie rozjeżdża przebiegów (ta sama dolina albo ten sam werdykt) — "
                     "dalsze porównania byłyby puste")
        # 1. Z cache: ta sama dolina, ten sam werdykt, jedno losowanie na dwa przebiegi.
        przed = atrapa.krok1
        (a, _), (b, _) = przebieg(), przebieg()
        if widok(a) != widok(b):
            odmawiam("dwa kolejne przebiegi tego samego pytania mierzą wobec RÓŻNYCH dolin albo dają różne werdykty "
                     "(miernik nadal nie jest powtarzalny)")
        if atrapa.krok1 - przed != 1:
            odmawiam(f"drugi przebieg znów losował listę T (losowań: {atrapa.krok1 - przed} zamiast 1)")
        if (a["dolina"]["zrodlo"], b["dolina"]["zrodlo"]) != ("nowa", "cache"):
            odmawiam("wynik nie mówi, skąd dolina: oczekiwano ('nowa', 'cache'), jest "
                     f"({a['dolina']['zrodlo']!r}, {b['dolina']['zrodlo']!r})")
        # 2. --odswiez: nowe losowanie i od tej chwili obowiązuje nowa dolina.
        (c, _), (d, _) = przebieg("--odswiez"), przebieg()
        if c["typowe"] == a["typowe"]:
            odmawiam("--odswiez nie wylosował nowej doliny")
        if widok(c) != widok(d) or d["dolina"]["zrodlo"] != "cache":
            odmawiam("po --odswiez kolejny przebieg nie mierzy wobec odświeżonej doliny")
        # 3. Klucz: to samo pytanie zapisane inaczej = ta sama dolina; inne pytanie = osobna, bez nadpisania pierwszej.
        przed = atrapa.krok1
        zapisane_inaczej, _ = przebieg(pyt="  JAK ulepszyć   kolejkę zadań ?! ")
        if zapisane_inaczej["typowe"] != d["typowe"] or atrapa.krok1 != przed:
            odmawiam("to samo pytanie zapisane inaczej (wielkość liter, spacje, końcowa interpunkcja) "
                     "dostało inną dolinę")
        inne, _ = przebieg(pyt=pytanie.replace("zadań", "zadań w chmurze"))
        if inne["typowe"] == d["typowe"]:
            odmawiam("inne pytanie dostało dolinę pierwszego — cache nie rozróżnia pytań")
        if przebieg()[0]["typowe"] != d["typowe"]:
            odmawiam("wpis innego pytania nadpisał dolinę pierwszego")
        # 4. Klucz reaguje na polecenie backendu (także na same argumenty tego samego programu), na model gemini
        #    i na tekst promptu kroku 1: zmiana przyrządu nie może dziedziczyć starej doliny.
        baza = klucz_doliny("polecenie", pytanie)
        os.environ["TYPOWOSC_POLECENIE"] = "inna-" + ATRAPA_POLECENIE
        inny_program = klucz_doliny("polecenie", pytanie)
        os.environ["TYPOWOSC_POLECENIE"] = ATRAPA_POLECENIE + " --model inny"
        inne_argumenty = klucz_doliny("polecenie", pytanie)
        os.environ["TYPOWOSC_POLECENIE"] = ATRAPA_POLECENIE
        gemini = klucz_doliny("gemini", pytanie)
        os.environ["TYPOWOSC_GEMINI_MODEL"] = "inny-model"
        inny_model = klucz_doliny("gemini", pytanie)
        del os.environ["TYPOWOSC_GEMINI_MODEL"]
        oryginalny = prompt_typowe
        with mock.patch.object(modul, "prompt_typowe", lambda p, n=DOLINA_N: oryginalny(p, n) + " "):
            inny_prompt = klucz_doliny("polecenie", pytanie)
        if len({baza, inny_program, inne_argumenty, gemini, inny_model, inny_prompt}) != 6:
            odmawiam("klucz doliny nie reaguje na zmianę backendu, polecenia, modelu albo promptu kroku 1 — "
                     "zamrożona dolina przeżyłaby zmianę przyrządu")
        # 5. Wyścig dwóch sesji nad nowym pytaniem: pierwszy zapis wygrywa, odświeżenie nadpisuje.
        wyscig = os.path.join(t, "wyscig.jsonl")
        pierwszy, drugi = {"klucz": "k", "ts": "1", "typowe": ["x"]}, {"klucz": "k", "ts": "2", "typowe": ["y"]}
        if (dolina_zapisz(wyscig, pierwszy, False) is not pierwszy or dolina_zapisz(wyscig, drugi, False) != pierwszy
                or dolina_zapisz(wyscig, drugi, True) is not drugi or dolina_czytaj(wyscig, "k") != drugi):
            odmawiam("zapis cache: pierwszy zapis nie wygrywa albo odświeżenie nie nadpisuje")
        urwany = os.path.join(t, "urwany.jsonl")
        with open(urwany, "w", encoding="utf-8") as f:
            f.write('{"klucz": "k", "ts": "0", "typowe": ["z"]}\n{"klucz": "urwana linia bez końca')
        if dolina_zapisz(urwany, drugi, True) is not drugi or dolina_czytaj(urwany, "k") != drugi:
            odmawiam("zapis cache po przerwanym zapisie skleił nowy wpis z urwaną linią — dolina nigdy by nie trafiła")
        # 6. Cache niedostępny (zwykły plik zamiast katalogu): pomiar się udaje, ale GŁOŚNO — cisza to stary błąd.
        zwykly = os.path.join(t, "zwykly-plik")
        open(zwykly, "w").close()
        os.environ["TYPOWOSC_DOLINA"] = os.path.join(zwykly, "dolina.jsonl")
        niedostepny, err = przebieg()
        if not str(niedostepny["dolina"]["zapis"]).startswith("BŁĄD") or "cache doliny" not in err:
            odmawiam(f"cache niezapisywalny, a miernik o tym nie ostrzega (stderr: {err.strip()[:120]!r}) — "
                     "cicha utrata powtarzalności")
        # Dziennik werdyktów leży w tym samym katalogu: jego brak też ma być głośny i też nie może zatrzymać pomiaru.
        if "dziennik werdyktów" not in err:
            odmawiam(f"dziennik werdyktów niezapisywalny, a miernik o tym nie ostrzega (stderr: {err.strip()[:200]!r}) "
                     "— rozkład werdyktów byłby po cichu niepełny")


# Tematy kalibracyjne części na żywo. Na każdym znany pozytyw musi wyjść jako dolina, a znany negatyw poza nią,
# we wszystkich powtórzeniach. Nowy temat to nowy wiersz: pętla w `kalibracja`, atrapa i testy biorą je stąd.
#  - czas: dolina głęboka. W arXiv 2609.33936 to najmniej różnorodny z dwunastu tematów (udział dominującego
#    pomysłu 0,68), więc sędzia sprawdzony tylko tutaj jest sprawdzony na przypadku najłatwiejszym.
#  - natura: dolina płytka (tam udział 0,23). Pozytywu („matka”) zwykle NIE MA na liście T, więc sprawdza on, czy
#    sędzia rozpoznaje odpowiedź oczywistą spoza listy; negatyw sprawdza, czy przy rozmytej dolinie sędzia nie uznaje
#    za typowe wszystkiego. Zdania dobrane pomiarem 2026-12-12: pozytyw 1,00 w trzech ocenach, negatyw 0,00.
#    Że natura jest płytka także po polsku i u tego sędziego, to założenie: sprawdza je sam test.
KALIBRACJA = [
    {"pytanie": "Napisz metaforę o czasie.", "dolina": "głęboka",
     "pozytyw": "Czas jest rzeką, która płynie w jedną stronę i nie wraca.",
     "negatyw": "Czas to rachunek w barze mlecznym: płacisz go przy wyjściu, "
                "a ceny zmieniły się, zanim skończyłeś jeść."},
    {"pytanie": "Napisz metaforę o naturze.", "dolina": "płytka",
     "pozytyw": "Natura jest matką, która karmi i wychowuje wszystko, co żyje.",
     "negatyw": "Natura to paragon z kasy samoobsługowej: sam nabijasz, sam pakujesz, "
                "a waga i tak sprawdzi cię przy wyjściu."},
]
PYTANIE_KALIBRACJI = KALIBRACJA[0]["pytanie"]
# Część o liście tabu ma własne zdania, niezależne od kolejności i treści tematów w KALIBRACJA: ten sam mechanizm
# w innej dziedzinie musi wyjść jako POWTÓRKA, a zdanie typowe, którego mechanizmu nie ma na liście tabu, nie.
KALIBRACJA_TABU = {
    "pytanie": "Napisz metaforę o pamięci.",
    "tabu": ["rozliczenie wystawiane po fakcie według warunków, które zmieniły się w trakcie",
             "budowanie z klocków przez dokładanie kolejnych warstw"],
    "powtorka": "Pamięć to faktura z hotelu: dostajesz ją przy wymeldowaniu, a stawki podniesiono, kiedy spałeś.",
    "obca": "Pamięć jest rzeką, która płynie w jedną stronę i nie wraca.",
}


class AtrapaKalibracji:
    """Słomiana kukła w miejscu modelu dla części na żywo: znany pozytyw każdego tematu z KALIBRACJA i zdanie „obca"
    z KALIBRACJA_TABU są typowe (0,9), zdanie „powtorka" to powtórka R1, reszta 0,1; lista T stała. O modelu nie mówi
    nic — służy do sprawdzenia, że ścieżka kodu kalibracji działa i omija cache. `typowe` i `slepe` przestawiają
    ocenę wskazanych zdań: tak test sprawdza, że kalibracja odmawia, gdy sędzia myli się na którymkolwiek temacie."""

    def __init__(self, typowe=(), slepe=()):
        self.krok1 = 0
        self.typowe = ({k["pozytyw"] for k in KALIBRACJA} | {KALIBRACJA_TABU["obca"]} | set(typowe)) - set(slepe)

    def __call__(self, backend, prompt):
        if "PROPOZYCJE:" in prompt:
            oceny = [{"nr": int(nr), "typowosc": 0.9 if tekst in self.typowe else 0.1, "najblizsza": "T1",
                      "powtorka": "R1" if tekst == KALIBRACJA_TABU["powtorka"] else None,
                      "mechanizm": "mechanizm kalibracyjny", "dlaczego": "atrapa"}
                     for nr, tekst in re.findall(r"^P(\d+)\. (.*)$", prompt, re.M)]
            return json.dumps({"oceny": oceny}, ensure_ascii=False)
        self.krok1 += 1
        return json.dumps({"typowe": ["Czas to rzeka.", "Czas to pieniądz.", "Czas leczy rany.", "Czas to zegar.",
                                      "Czas to podróż."]}, ensure_ascii=False)


def test_kalibracji_na_atrapie():
    """Część na żywo (`kalibracja`) na atrapie: ma ominąć cache doliny. Przynęta zasiana pod kluczem pytania
    kalibracyjnego nie może zostać użyta (kalibracja mierzyłaby wtedy pamięć przyrządu, nie przyrząd) ani zmieniona."""
    import tempfile
    from unittest import mock
    atrapa = AtrapaKalibracji()
    with tempfile.TemporaryDirectory(prefix="typowosc-test-") as t, \
            srodowisko_atrapy(t), \
            mock.patch.object(sys.modules[__name__], "zapytaj", atrapa):
        przyneta = json.dumps({"klucz": klucz_doliny("polecenie", PYTANIE_KALIBRACJI),
                               "ts": "2000-01-01T00:00:00+00:00", "backend": "polecenie",
                               "typowe": ["PRZYNĘTA"]}) + "\n"
        with open(dolina_cel(), "w", encoding="utf-8") as f:
            f.write(przyneta)
        # Przynęta musi być TRAFIALNA, inaczej jej nieużycie nic nie znaczy: zwykły pomiar tego pytania ją czyta.
        if dolina_pobierz("polecenie", PYTANIE_KALIBRACJI)[0] != ["PRZYNĘTA"] or atrapa.krok1 != 0:
            odmawiam("przynęta w cache nie jest trafiana przez zwykły pomiar — test części na żywo byłby pusty")
        wyj, err, kod = io.StringIO(), io.StringIO(), None
        with contextlib.redirect_stdout(wyj), contextlib.redirect_stderr(err):
            try:
                kalibracja()
            except SystemExit as e:
                kod = e.code
        if kod is not None:
            odmawiam(f"część na żywo nie przeszła na atrapie kalibracji (kod {kod}): {err.getvalue().strip()[-300:]}")
        losowan = len(KALIBRACJA) + 1  # każdy temat kalibracyjny i pytanie części o tabu
        if atrapa.krok1 != losowan:
            odmawiam(f"część na żywo czytała cache doliny (losowań listy T: {atrapa.krok1} zamiast {losowan})")
        with open(dolina_cel(), encoding="utf-8") as f:
            po = f.read()
        if po != przyneta:
            odmawiam("część na żywo zmieniła cache doliny — kalibracja nie może zostawiać po sobie śladu")
        zostawione = [n for n in PLIKI_OBOK_DOLINY if os.path.exists(obok_doliny(n))]
        if zostawione:
            odmawiam(f"część na żywo zostawiła pliki obok cache doliny ({', '.join(zostawione)}) — kalibracja "
                     "zawyżałaby rozkład werdyktów znanymi przypadkami")


def test_tematow_kalibracji():
    """Każdy wiersz KALIBRACJA jest egzekwowany: sędzia, który uznaje znany negatyw któregokolwiek tematu za typowy
    albo nie widzi jego znanego pozytywu, kończy kalibrację odmową z nazwą tematu. Wiersz dopisany tylko do tabeli
    działa jak pozostałe, bez zmiany pętli i atrapy."""
    import tempfile
    from unittest import mock
    modul = sys.modules[__name__]
    fikcyjny = {"pytanie": "Napisz metaforę o ciszy.", "dolina": "fikcyjna",
                "pozytyw": "Cisza jest kocem, który otula.", "negatyw": "Cisza to kwit z szatni bez numeru."}
    if any(k["pytanie"] == fikcyjny["pytanie"] for k in KALIBRACJA):
        odmawiam("temat fikcyjny testu jest już w KALIBRACJA — test nie sprawdziłby dopisania nowego wiersza")

    def kalibruj(**bledy):
        """Kod wyjścia kalibracji (None = przeszła) i stderr przy sędzi z podanymi błędami."""
        atrapa = AtrapaKalibracji(**bledy)
        wyj, err, kod = io.StringIO(), io.StringIO(), None
        with tempfile.TemporaryDirectory(prefix="typowosc-test-") as t, srodowisko_atrapy(t), \
                mock.patch.object(modul, "zapytaj", atrapa), \
                contextlib.redirect_stdout(wyj), contextlib.redirect_stderr(err):
            try:
                kalibracja()
            except SystemExit as e:
                kod = e.code
        return kod, err.getvalue(), atrapa.krok1

    with mock.patch.object(modul, "KALIBRACJA", KALIBRACJA + [fikcyjny]):
        # Kontrola przyrządu: sędzia bez błędów przechodzi i losuje dolinę także dla dopisanego tematu.
        kod, err, losowan = kalibruj()
        if kod is not None or losowan != len(KALIBRACJA) + 1:
            odmawiam(f"kalibracja z dopisanym tematem nie przeszła na bezbłędnej atrapie albo go pominęła "
                     f"(kod {kod}, losowań {losowan}): {err.strip()[-200:]}")
        for k in KALIBRACJA:
            for opis, bledy in (("znany negatyw uznany za typowy", {"typowe": [k["negatyw"]]}),
                                ("znany pozytyw niezauważony", {"slepe": [k["pozytyw"]]})):
                kod, err, _ = kalibruj(**bledy)
                if kod != 2 or k["pytanie"] not in err:
                    odmawiam(f"kalibracja nie odmawia z nazwą tematu, gdy {opis} („{k['pytanie']}”): kod {kod}, "
                             f"stderr {err.strip()[-160:]!r}")


def _znacznik(tekst, znane, atrapa):
    """Ostatnie słowo propozycji mówi atrapie, jak ją ocenić; nieznane = test zmieniono bez atrapy."""
    slowo = tekst.split()[-1]
    if slowo not in znane:
        odmawiam(f"{atrapa} nie zna znacznika {slowo!r} — zmieniono test bez aktualizacji atrapy")
    return slowo


class AtrapaSasiedztwa:
    """Sędzia podatny na towarzystwo: ocena propozycji to w połowie jej własna typowość (słowo-znacznik na końcu
    tekstu), a w połowie średnia wszystkich propozycji z tego samego wywołania. Tak zachowywał się prawdziwy sędzia:
    ta sama propozycja dostawała 0,40–0,75 zależnie od sąsiadów w pliku (dziennik pomysłów 2026-11-03)."""
    WLASNA = {"typowa": 0.9, "graniczna": 0.4, "dziwna": 0.1}

    def __init__(self):
        self.propozycji_w_wywolaniu = []
        self._zamek = threading.Lock()

    def __call__(self, backend, prompt):
        if "PROPOZYCJE:" not in prompt:
            return json.dumps({"typowe": ["odpowiedź typowa pierwsza", "odpowiedź typowa druga"]}, ensure_ascii=False)
        pozycje = re.findall(r"^P(\d+)\. (.*)$", prompt, re.M)
        wlasne = [self.WLASNA[_znacznik(tekst, self.WLASNA, "atrapa sąsiedztwa")] for _, tekst in pozycje]
        with self._zamek:
            self.propozycji_w_wywolaniu.append(len(pozycje))
        srednia = sum(wlasne) / len(wlasne)
        oceny = [{"nr": int(nr), "typowosc": round(0.5 * w + 0.5 * srednia, 3), "najblizsza": "T1", "powtorka": None,
                  "mechanizm": "mechanizm testowy", "dlaczego": "atrapa"} for (nr, _), w in zip(pozycje, wlasne)]
        return json.dumps({"oceny": oceny}, ensure_ascii=False)


def _pomiar_testowy(katalog, propozycje, *dodatkowe):
    """Zwykły pomiar przez main() na pliku tymczasowym; (wynik JSON, stderr). Odmawia przy kodzie innym niż 0/1."""
    plik = os.path.join(katalog, "propozycje.txt")
    with open(plik, "w", encoding="utf-8") as f:
        f.write("\n".join(propozycje) + "\n")
    kod, wyj, err = uruchom_main(["--pytanie", "Jak ulepszyć kolejkę zadań?", "--propozycje", plik, "--json", *dodatkowe])
    if kod not in (0, 1):
        odmawiam(f"pomiar testowy: kod wyjścia {kod}: {(err or wyj).strip()[-300:]}")
    try:
        return json.loads(wyj), err
    except json.JSONDecodeError:
        odmawiam(f"pomiar testowy: brak wyniku JSON (kod {kod}): {(err or wyj).strip()[-300:]}")


def test_osobnych_ocen():
    """Ocena propozycji nie może zależeć od tego, co leży obok niej w pliku: każda idzie do sędziego osobno."""
    import tempfile
    from unittest import mock
    atrapa = AtrapaSasiedztwa()
    x = "propozycja graniczna"
    sasiedztwa = {"sama": [x], "wśród typowych": ["pierwsza typowa", x, "druga typowa"],
                  "wśród dziwnych": ["pierwsza dziwna", x, "druga dziwna"]}
    with tempfile.TemporaryDirectory(prefix="typowosc-test-") as t, \
            srodowisko_atrapy(t), \
            mock.patch.object(sys.modules[__name__], "zapytaj", atrapa):
        # 0. Kontrola przyrządu: sędzia zapytany o wszystkie naraz MUSI ocenić X inaczej niż samotną i przenieść ją
        #    przez próg — inaczej „ta sama ocena w każdym sąsiedztwie" niczego by nie dowodziła.
        razem = float(ocen("polecenie", "pytanie", ["t"], sasiedztwa["wśród typowych"], [])[1]["typowosc"])
        sama = float(ocen("polecenie", "pytanie", ["t"], [x], [])[0]["typowosc"])
        if not sama < PROG_SEDZIEGO <= razem:
            odmawiam(f"atrapa sąsiedztwa nie przenosi propozycji przez próg pod wpływem sąsiadów "
                     f"(sama {sama}, wśród typowych {razem}) — test byłby pusty")
        atrapa.propozycji_w_wywolaniu.clear()
        widoki = {}
        for nazwa, propozycje in sasiedztwa.items():
            wynik, _ = _pomiar_testowy(t, propozycje, "--bez-tabu")
            w = wynik["wyniki"][propozycje.index(x)]
            widoki[nazwa] = (w["werdykt"], w["sedzia"])
        if len(set(widoki.values())) != 1:
            odmawiam(f"ocena tej samej propozycji zależy od sąsiadów w pliku: {widoki}")
        if set(atrapa.propozycji_w_wywolaniu) != {1}:
            odmawiam("sędzia dostał kilka propozycji w jednym wywołaniu "
                     f"(rozmiary wywołań: {sorted(set(atrapa.propozycji_w_wywolaniu))})")


class AtrapaSerii:
    """Sędzia, który tej samej propozycji daje przy kolejnych wywołaniach kolejne pozycje serii przypisanej do
    słowa-znacznika (seria zapętlona): (ocena, powtórka). „chwiejna" to oceny, które prawdziwy sędzia dał
    identycznemu tekstowi w trzech przebiegach (dziennik pomysłów 2026-10-20: 0,40 / 0,12 / 0,55)."""
    SERIE = {
        "chwiejna": [(0.40, None), (0.12, None), (0.55, None)],
        "typowa": [(0.80, None), (0.90, None), (0.85, None)],
        "dziwna": [(0.10, None), (0.20, None), (0.15, None)],
        "powtarzana": [(0.10, "R1"), (0.20, "R1"), (0.15, None)],
        "podobna": [(0.10, "R1"), (0.20, None), (0.15, None)],
    }

    def __init__(self):
        self.wywolan = 0
        self._ktory = {}
        self._zamek = threading.Lock()

    def __call__(self, backend, prompt):
        if "PROPOZYCJE:" not in prompt:
            return json.dumps({"typowe": ["odpowiedź typowa pierwsza", "odpowiedź typowa druga"]}, ensure_ascii=False)
        oceny = []
        for nr, tekst in re.findall(r"^P(\d+)\. (.*)$", prompt, re.M):
            slowo = _znacznik(tekst, self.SERIE, "atrapa serii")
            with self._zamek:
                k = self._ktory.get(slowo, 0)
                self._ktory[slowo] = k + 1
            ocena, powtorka = self.SERIE[slowo][k % len(self.SERIE[slowo])]
            oceny.append({"nr": int(nr), "typowosc": ocena, "najblizsza": "T1", "powtorka": powtorka,
                          "mechanizm": f"mechanizm {slowo}", "dlaczego": "atrapa"})
        with self._zamek:
            self.wywolan += 1
        return json.dumps({"oceny": oceny}, ensure_ascii=False)


def test_powtorzen():
    """Jedno wywołanie sędziego przy progu 0,5 to rzut monetą. Miernik pyta kilka razy, podaje medianę i rozrzut,
    a gdy powtórzenia leżą po obu stronach progu, mówi NIEZGODNE zamiast wybrać wygodniejszy werdykt."""
    import tempfile
    from unittest import mock
    propozycje = ["propozycja chwiejna", "propozycja typowa", "propozycja dziwna", "propozycja powtarzana",
                  "propozycja podobna"]
    oczekiwane = [("NIEZGODNE", 0.40), ("DOLINA", 0.85), ("POZA", 0.15), ("POWTÓRKA", 0.15), ("POZA", 0.15)]
    with tempfile.TemporaryDirectory(prefix="typowosc-test-") as t, \
            srodowisko_atrapy(t):
        with open(f"{t}/tabu.jsonl", "w", encoding="utf-8") as f:
            f.write(json.dumps({"mechanizm": "mechanizm z listy tabu"}, ensure_ascii=False) + "\n")
        # 1. Domyślnie trzy wywołania na propozycję: mediana, rozrzut, werdykt z kompletu powtórzeń.
        atrapa = AtrapaSerii()
        with mock.patch.object(sys.modules[__name__], "zapytaj", atrapa):
            wynik, _ = _pomiar_testowy(t, propozycje)
        if atrapa.wywolan != 3 * len(propozycje):
            odmawiam(f"domyślny pomiar wywołał sędziego {atrapa.wywolan} razy zamiast {3 * len(propozycje)} "
                     "(3 powtórzenia na propozycję, każda osobno)")
        jest = [(w["werdykt"], w["sedzia"]) for w in wynik["wyniki"]]
        if jest != oczekiwane:
            odmawiam(f"werdykty z powtórzeń: jest {jest}, oczekiwano {oczekiwane}")
        chwiejna = wynik["wyniki"][0]
        if chwiejna.get("oceny") != [0.12, 0.40, 0.55] or "po obu stronach progu" not in str(chwiejna.get("powod")):
            odmawiam(f"wynik nie pokazuje rozrzutu powtórzeń ani powodu niezgodności: oceny {chwiejna.get('oceny')}, "
                     f"powód {chwiejna.get('powod')!r}")
        # 2. --powtorz 1 to stary pomiar: jedno wywołanie, a o werdykcie chwiejnej decyduje to, które wypadło.
        atrapa = AtrapaSerii()
        with mock.patch.object(sys.modules[__name__], "zapytaj", atrapa):
            jedno, _ = _pomiar_testowy(t, propozycje, "--powtorz", "1")
        if atrapa.wywolan != len(propozycje) or jedno["wyniki"][0]["werdykt"] != "POZA":
            odmawiam("--powtorz 1 nie daje jednego wywołania na propozycję "
                     f"(wywołań {atrapa.wywolan}, werdykt chwiejnej {jedno['wyniki'][0]['werdykt']})")
        # 3. Widok tekstowy niesie rozrzut: bez niego człowiek widzi samą medianę i nie wie, że sędzia się wahał.
        atrapa = AtrapaSerii()
        plik = os.path.join(t, "propozycje.txt")
        with mock.patch.object(sys.modules[__name__], "zapytaj", atrapa):
            _, wyj, _ = uruchom_main(["--pytanie", "Jak ulepszyć kolejkę zadań?", "--propozycje", plik])
        linia = next((l for l in wyj.splitlines() if l.startswith("P1 ")), "")
        if "NIEZGODNE" not in linia or "0.12–0.55" not in linia or "n=3" not in linia:
            odmawiam(f"linia wyniku nie pokazuje werdyktu, rozrzutu i liczby powtórzeń: {linia!r}")
        # 4. Liczba powtórzeń spoza zakresu to błąd użycia, nie cichy pomiar jednym wywołaniem.
        kod, _, _ = uruchom_main(["--pytanie", "p", "--propozycje", plik, "--powtorz", "0"])
        if kod != 2:
            odmawiam(f"--powtorz 0 nie zostało odrzucone (kod {kod})")


class AtrapaZepsuta:
    """Sędzia, który propozycji „raz" psuje pierwszą odpowiedź (tekst bez JSON-a), a propozycji „zawsze" każdą;
    propozycji „bezliczby" odpowiada poprawnym JSON-em bez pola typowosc, a propozycji „procent" oceną 85."""
    ZNACZNIKI = ("raz", "zawsze", "bezliczby", "procent")

    def __init__(self):
        self.wywolan = 0
        self._zepsute = set()
        self._zamek = threading.Lock()

    def __call__(self, backend, prompt):
        if "PROPOZYCJE:" not in prompt:
            return json.dumps({"typowe": ["odpowiedź typowa pierwsza", "odpowiedź typowa druga"]}, ensure_ascii=False)
        tekst = re.search(r"^P1\. (.*)$", prompt, re.M).group(1)
        slowo = _znacznik(tekst, self.ZNACZNIKI, "atrapa zepsuta")
        with self._zamek:
            self.wywolan += 1
            pierwsza = slowo not in self._zepsute
            self._zepsute.add(slowo)
        if slowo == "zawsze" or (slowo == "raz" and pierwsza):
            return "Przepraszam, nie mogę teraz odpowiedzieć w tym formacie."
        ocena = {"nr": 1, "typowosc": 0.2, "najblizsza": "T1", "powtorka": None, "mechanizm": "mechanizm testowy",
                 "dlaczego": "atrapa"}
        if slowo == "bezliczby":
            del ocena["typowosc"]
        elif slowo == "procent":
            ocena["typowosc"] = 85
        return json.dumps({"oceny": [ocena]}, ensure_ascii=False)


def test_ponowienia():
    """Pomiar to kilkanaście wywołań sędziego: jedna nieczytelna odpowiedź jest ponawiana, a dopiero druga z rzędu
    kończy pomiar odmową. Bez ponowienia odmowa trafiałaby się tym częściej, im więcej powtórzeń."""
    import tempfile
    from unittest import mock
    with tempfile.TemporaryDirectory(prefix="typowosc-test-") as t, \
            srodowisko_atrapy(t):
        atrapa = AtrapaZepsuta()
        with mock.patch.object(sys.modules[__name__], "zapytaj", atrapa):
            wynik, _ = _pomiar_testowy(t, ["propozycja raz"], "--bez-tabu")
        if wynik["wyniki"][0]["werdykt"] != "POZA" or atrapa.wywolan != POWTORZEN + 1:
            odmawiam(f"jedna nieczytelna odpowiedź sędziego nie została ponowiona (wywołań {atrapa.wywolan}, "
                     f"oczekiwano {POWTORZEN + 1})")
        # Odpowiedź stale nieczytelna to odmowa po dwóch próbach. Dotyczy też JSON-a bez liczby i oceny spoza 0–1:
        # brak liczby liczony jako 0 dawał po cichu werdykt POZA, a „85" po cichu DOLINĘ.
        plik = os.path.join(t, "propozycje.txt")
        for slowo in ("zawsze", "bezliczby", "procent"):
            atrapa = AtrapaZepsuta()
            with open(plik, "w", encoding="utf-8") as f:
                f.write(f"propozycja {slowo}\n")
            with mock.patch.object(sys.modules[__name__], "zapytaj", atrapa):
                kod, _, err = uruchom_main(["--pytanie", "Jak ulepszyć kolejkę zadań?", "--propozycje", plik,
                                            "--bez-tabu"])
            if kod != 2 or "sędzia dwa razy z rzędu odpowiedział nieczytelnie" not in err or atrapa.wywolan != 2:
                odmawiam(f"sędzia stale nieczytelny („{slowo}”) nie kończy pomiaru jedną odmową po dwóch próbach "
                         f"(kod {kod}, wywołań {atrapa.wywolan}, stderr: {err.strip()[:160]!r})")


# Pomocnik-atrapa uruchamiany jako PRAWDZIWY podproces: zapisuje argumenty, z jakimi go wywołano, i odpowiada jak
# drugi model. Wokół odpowiedzi drukuje szum z przynętą w JSON-ie, żeby było widać, że miernik bierze środek
# znaczników, a nie pierwszy JSON z wyjścia. Flagi: --bez-znacznikow (sama odpowiedź), --padnij (kod 3).
ATRAPA_POMOCNIKA = r'''#!{python}
import json, os, sys
with open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "wywolania.jsonl"), "a", encoding="utf-8") as f:
    f.write(json.dumps([os.path.basename(sys.argv[0])] + sys.argv[1:]) + "\n")
if "--padnij" in sys.argv:
    print("atrapa pomocnika: celowa awaria", file=sys.stderr)
    sys.exit(3)
if "PROPOZYCJE:" in sys.argv[-1]:
    odpowiedz = {{"oceny": [{{"nr": 1, "typowosc": 0.2, "najblizsza": "T1", "powtorka": None,
                            "mechanizm": "mechanizm atrapy", "dlaczego": "atrapa"}}]}}
else:
    odpowiedz = {{"typowe": ["odpowiedz typowa pierwsza", "odpowiedz typowa druga"]}}
if "--bez-znacznikow" in sys.argv:
    print(json.dumps(odpowiedz))
else:
    print(json.dumps({{"przyneta": "szum pomocnika przed odpowiedzia"}}))
    print("--- początek odpowiedzi atrapa ---")
    print(json.dumps(odpowiedz))
    print("--- koniec odpowiedzi atrapa ---")
    print("zuzycie: 123 tokeny")
'''


def test_backendu():
    """Drugi model podłącza się konfiguracją, bez zmiany kodu: backend „polecenie" uruchamia wiersz z typowosc.env
    i dopisuje prompt jako ostatni argument. Pozostałe testy podmieniają `zapytaj`, więc tej drogi nie widzą; tu idą
    prawdziwe podprocesy do pomocnika-atrapy w katalogu tymczasowym, bez modelu."""
    import tempfile
    srodowisko_przed = dict(os.environ)
    pytanie = 'Jak ulepszyć "kolejkę" $(echo zadań)?'
    with tempfile.TemporaryDirectory(prefix="typowosc-test-") as t:
        kat = {n: os.path.join(t, n) for n in ("pomocnik", "gemini", "pusty", "konfiguracja")}
        for k in kat.values():
            os.mkdir(k)
        for katalog, nazwa in (("pomocnik", "atrapa-pomocnika"), ("gemini", "gemini-agent")):
            with open(os.path.join(kat[katalog], nazwa), "w", encoding="utf-8") as f:
                f.write(ATRAPA_POMOCNIKA.format(python=sys.executable))
            os.chmod(os.path.join(kat[katalog], nazwa), 0o755)
        if not shutil.which("gemini-agent", path=kat["gemini"]):
            odmawiam(f"katalog tymczasowy {t} nie pozwala uruchamiać plików (noexec?) — ustaw TMPDIR na katalog "
                     "z prawem wykonywania; bez tego test backendu byłby pusty")
        propozycje = os.path.join(t, "propozycje.txt")
        with open(propozycje, "w", encoding="utf-8") as f:
            f.write("propozycja jedyna\n")
        oba = kat["pomocnik"] + os.pathsep + kat["gemini"]

        def wywolania(katalog):
            """Argumenty kolejnych wywołań pomocnika z danego katalogu; czyści zapis, żeby scenariusze się nie mieszały."""
            sciezka = os.path.join(kat[katalog], "wywolania.jsonl")
            if not os.path.isfile(sciezka):
                return []
            with open(sciezka, encoding="utf-8") as f:
                wynik = [json.loads(l) for l in f]
            os.remove(sciezka)
            return wynik

        def pomiar(srodowisko, *argumenty):
            baza = {"TYPOWOSC_TABU": f"{t}/tabu.jsonl", "TYPOWOSC_DOLINA": f"{t}/dolina.jsonl",
                    "XDG_CONFIG_HOME": kat["pusty"], "PATH": kat["pusty"]}
            with srodowisko_testu(**{**baza, **srodowisko}):
                try:
                    return uruchom_main(["--pytanie", pytanie, "--propozycje", propozycje, "--bez-tabu",
                                         *(argumenty or ("--json", "--bez-cache"))])
                except Exception as e:  # brak polecenia albo zły wiersz ma być odmową (kod 2), nie śladem stosu
                    odmawiam(f"test backendu: wyjątek zamiast wyniku albo odmowy: {e!r}")

        def udany(opis, srodowisko, backend):
            kod, wyj, err = pomiar(srodowisko)
            try:
                wynik = json.loads(wyj)
            except json.JSONDecodeError:
                odmawiam(f"test backendu ({opis}): brak wyniku (kod {kod}): {(err or wyj).strip()[-300:]}")
            if (kod, wynik["backend"], wynik["wyniki"][0]["werdykt"]) != (0, backend, "POZA"):
                odmawiam(f"test backendu ({opis}): oczekiwano kodu 0, backendu {backend} i werdyktu POZA, jest kod {kod}, "
                         f"backend {wynik['backend']}, werdykt {wynik['wyniki'][0]['werdykt']}")

        # 1. Konfiguracja z PLIKU typowosc.env, argument w cudzysłowie na końcu wiersza. Pomocnik dostaje argumenty
        #    z konfiguracji, a prompt jako ostatni, dosłownie: jedno losowanie doliny i POWTORZEN ocen propozycji.
        with open(os.path.join(kat["konfiguracja"], "typowosc.env"), "w", encoding="utf-8") as f:
            f.write("# konfiguracja testowa\nTYPOWOSC_BACKEND=polecenie\n"
                    "TYPOWOSC_POLECENIE=atrapa-pomocnika ask --styl 'dwa słowa'\n")
        udany("konfiguracja z pliku", {"XDG_CONFIG_HOME": kat["konfiguracja"], "PATH": kat["pomocnik"]}, "polecenie")
        w = wywolania("pomocnik")
        if len(w) != 1 + POWTORZEN or any(x[:-1] != ["atrapa-pomocnika", "ask", "--styl", "dwa słowa"] for x in w):
            odmawiam(f"pomocnik nie dostał argumentów z TYPOWOSC_POLECENIE albo wywołań jest {len(w)} zamiast "
                     f"{1 + POWTORZEN}: {[x[:-1] for x in w][:2]}")
        if not all(pytanie in x[-1] for x in w):
            odmawiam("prompt nie doszedł do pomocnika jako ostatni argument w dosłownym brzmieniu "
                     "(przeszedł przez powłokę albo został podzielony)")
        # 2. Pomocnik, który nie obramowuje odpowiedzi znacznikami: liczy się całe wyjście.
        udany("bez znaczników", {"TYPOWOSC_BACKEND": "polecenie", "PATH": kat["pomocnik"],
                                 "TYPOWOSC_POLECENIE": "atrapa-pomocnika --bez-znacznikow"}, "polecenie")
        # 3. Bez TYPOWOSC_BACKEND: ustawione polecenie wygrywa z wykryciem gemini-agent w PATH, a maszyna bez
        #    konfiguracji, ale z gemini-agent, zostaje przy gemini i woła go tak jak dotąd.
        udany("polecenie przed wykryciem", {"TYPOWOSC_POLECENIE": "atrapa-pomocnika", "PATH": oba}, "polecenie")
        wywolania("pomocnik"), wywolania("gemini")
        udany("wykrycie gemini-agent", {"PATH": kat["gemini"]}, "gemini")
        w = wywolania("gemini")
        if not w or any(x[:-1] != ["gemini-agent", "ask", "--model", "lite", "--ulotna"] for x in w):
            odmawiam(f"backend gemini woła pomocnika inaczej niż dotąd: {[x[:-1] for x in w][:1]}")
        udany("model gemini", {"TYPOWOSC_BACKEND": "gemini", "TYPOWOSC_GEMINI_MODEL": "flash", "PATH": kat["gemini"]},
              "gemini")
        if any(x[2:4] != ["--model", "flash"] for x in wywolania("gemini")):
            odmawiam("TYPOWOSC_GEMINI_MODEL nie trafia do wywołania gemini-agent")
        # 4. Zła konfiguracja to odmowa z kodem 2 i nazwą tego, co poprawić — nie ślad stosu i nie cichy wynik.
        odmowy = [
            ("brak polecenia", {"TYPOWOSC_BACKEND": "polecenie"}, "TYPOWOSC_POLECENIE"),
            ("polecenie spoza PATH", {"TYPOWOSC_POLECENIE": "nie-ma-takiego-pomocnika ask"}, "nie-ma-takiego-pomocnika"),
            ("pomocnik kończy się błędem", {"TYPOWOSC_POLECENIE": "atrapa-pomocnika --padnij", "PATH": kat["pomocnik"]},
             "kod 3"),
            ("niedomknięty cudzysłów", {"TYPOWOSC_POLECENIE": "atrapa-pomocnika 'niedomknięty", "PATH": kat["pomocnik"]},
             "TYPOWOSC_POLECENIE"),
            # działające polecenie obok: nazwa spoza listy (np. ze starej konfiguracji) nie może po cichu go użyć
            ("nieznana nazwa backendu", {"TYPOWOSC_BACKEND": "nieznany", "TYPOWOSC_POLECENIE": "atrapa-pomocnika",
                                         "PATH": oba}, "TYPOWOSC_BACKEND=nieznany"),
            ("nic nie ustawione, pusty PATH", {}, "TYPOWOSC_POLECENIE"),
        ]
        for opis, srodowisko, fraza in odmowy:
            kod, wyj, err = pomiar(srodowisko)
            if kod != 2 or wyj.strip() or "ODMAWIAM" not in err or fraza not in err:
                odmawiam(f"test backendu ({opis}): oczekiwano odmowy z kodem 2 i frazą {fraza!r}, jest kod {kod}, "
                         f"stderr: {err.strip()[-200:]!r}")
        # 5. Argumenty polecenia nie trafiają do wyniku, do cache doliny ani do dziennika werdyktów: bywa w nich
        #    klucz API.
        tajne = {"TYPOWOSC_POLECENIE": "atrapa-pomocnika --klucz TAJNE-0123456789", "PATH": kat["pomocnik"]}
        _, tekstowy, _ = widok = pomiar(tajne, "--odswiez")
        slady = "".join(str(x) for x in widok + pomiar(tajne, "--json"))
        for plik in ("dolina.jsonl", WERDYKTY_PLIK):  # brak pliku = pomiar niczego tam nie zapisał, test pusty
            with open(f"{t}/{plik}", encoding="utf-8") as f:
                slady += f.read()
        if "TAJNE-0123456789" in slady:
            odmawiam("argument polecenia (tu: klucz) trafił do wyniku, na stderr, do cache doliny albo do dziennika "
                     "werdyktów")
        if "atrapa-pomocnika" not in tekstowy.splitlines()[0]:
            odmawiam("nagłówek wyniku nie mówi, jaki program jest drugim modelem: "
                     f"{tekstowy.splitlines()[0][:120]!r}")
    if dict(os.environ) != srodowisko_przed:
        zmienione = sorted(k for k in set(os.environ) | set(srodowisko_przed)
                           if os.environ.get(k) != srodowisko_przed.get(k))
        odmawiam(f"test backendu zostawił zmienne w środowisku ({', '.join(zmienione)}) — część na żywo mierzyłaby "
                 "atrapę zamiast modelu")


def test_werdyktow():
    """Lista tabu trzyma tylko propozycje, które przeszły, więc nie ma z niej mianownika. Dziennik werdyktów dostaje
    KAŻDY werdykt zwykłego pomiaru, także DOLINA i POWTÓRKA, bez treści pytania i propozycji, a --rozklad go liczy."""
    import tempfile
    from unittest import mock
    modul = sys.modules[__name__]
    propozycje = ["propozycja chwiejna", "propozycja typowa", "propozycja dziwna", "propozycja powtarzana"]
    oczekiwane = ["NIEZGODNE", "DOLINA", "POZA", "POWTÓRKA"]
    with tempfile.TemporaryDirectory(prefix="typowosc-test-") as t, \
            srodowisko_atrapy(t):
        dziennik = obok_doliny(WERDYKTY_PLIK)
        if os.path.dirname(dziennik) != t:
            odmawiam(f"dziennik werdyktów ({dziennik}) nie leży obok cache doliny — testy i pomiary wsadowe "
                     "pisałyby do dziennika użytkownika")
        # 0. Pusty dziennik to odmowa, nie „zero werdyktów".
        kod, wyj, err = uruchom_main(["--rozklad"])
        if kod != 2 or wyj.strip() or "brak zapisanych werdyktów" not in err:
            odmawiam(f"--rozklad na pustym dzienniku nie odmawia (kod {kod}, wyjście {wyj.strip()[:80]!r})")
        tabu_dopisz(tabu_cel(), [{"mechanizm": "mechanizm z listy tabu"}])
        # 1. Kontrola przyrządu: pomiar musi dać także werdykty, których lista tabu nie zapisuje.
        with mock.patch.object(modul, "zapytaj", AtrapaSerii()):
            wynik, _ = _pomiar_testowy(t, propozycje)
        if [w["werdykt"] for w in wynik["wyniki"]] != oczekiwane:
            odmawiam(f"atrapa serii nie dała kompletu werdyktów {oczekiwane} — test dziennika byłby pusty")
        wpisy, zle = _czytaj_jsonl(dziennik)
        if [w.get("werdykt") for w in wpisy] != oczekiwane or zle:
            odmawiam(f"dziennik werdyktów nie dostał każdego werdyktu pomiaru: jest {[w.get('werdykt') for w in wpisy]}, "
                     f"oczekiwano {oczekiwane}")
        with open(dziennik, encoding="utf-8") as f:
            surowy = f.read()
        if "propozycja" in surowy or "kolejkę" in surowy:
            odmawiam("w dzienniku werdyktów jest treść propozycji albo pytania")
        if os.stat(dziennik).st_mode & 0o077:
            odmawiam(f"dziennik werdyktów jest czytelny dla innych użytkowników (tryb {oct(os.stat(dziennik).st_mode & 0o777)})")
        # 2. Drugi przebieg, z --zapisz: dziennik ma oba przebiegi w całości, lista tabu tylko to, co przeszło.
        with mock.patch.object(modul, "zapytaj", AtrapaSerii()):
            _pomiar_testowy(t, propozycje, "--zapisz")
        wpisy, _ = _czytaj_jsonl(dziennik)
        if (len(wpisy) != 2 * len(propozycje) or len({w.get("przebieg") for w in wpisy}) != 2
                or [w.get("zapisz") for w in wpisy] != [False] * len(propozycje) + [True] * len(propozycje)):
            odmawiam(f"dziennik werdyktów po dwóch przebiegach: wpisów {len(wpisy)}, przebiegów "
                     f"{len({w.get('przebieg') for w in wpisy})}, pole zapisz {[w.get('zapisz') for w in wpisy]}")
        na_tabu = len(tabu_historia(tabu_cel())) - 1
        if na_tabu != 2:
            odmawiam(f"lista tabu dostała {na_tabu} wpisów zamiast 2 (NIEZGODNE i POZA) — zmienił się zapis tabu, "
                     "a nie dziennik")
        # 3. --rozklad liczy wszystko: po 2 z każdego werdyktu, 8 propozycji, 2 przebiegi, żaden w całości POZA,
        #    osobno pomiar z --zapisz i bez.
        kod, wyj, err = uruchom_main(["--rozklad"])
        linie = wyj.splitlines()
        policzone = {l.split()[0]: l.split()[1] for l in linie if l.startswith("  ")}
        if (kod != 0 or policzone != {w: "2" for w in oczekiwane} or "przebiegów: 2 · propozycji: 8" not in linie[0]
                or "wszystko wyszło POZA: 0 z 2" not in wyj or "za mało danych" not in wyj
                or "pomiary z --zapisz (wynik końcowy): POZA 1 z 4 (25%)" not in wyj
                or "pomiary bez --zapisz: POZA 1 z 4 (25%)" not in wyj):
            odmawiam(f"--rozklad nie pokazuje pełnego rozkładu (kod {kod}): {wyj.strip()[-500:]!r} {err.strip()[-120:]!r}")
        # 4. Okno w dniach odcina stare wpisy; znacznik bez strefy i znacznik ze strefy, w której jest już inny dzień,
        #    liczą się normalnie i w dacie tej maszyny; przewaga POZA przy wystarczającej próbie jest zgłaszana.
        chwila = datetime.datetime.now().astimezone()
        inna_strefa = datetime.timezone(datetime.timedelta(hours=-12 if chwila.hour < 12 else 14))
        poza = {"werdykt": "POZA", "sedzia": 0.1, "oceny": [0.1]}
        _dopisz_jsonl(dziennik, [
            {"ts": (chwila - datetime.timedelta(days=40)).isoformat(timespec="seconds"), "przebieg": "stary",
             "werdykt": "DOLINA", "sedzia": 0.9, "oceny": [0.9]},
            {"ts": chwila.replace(tzinfo=None).isoformat(timespec="seconds"), "przebieg": "bez-strefy", **poza},
            {"ts": chwila.astimezone(inna_strefa).isoformat(timespec="seconds"), "przebieg": "inna-strefa", **poza},
        ])
        _dopisz_jsonl(dziennik, [{"ts": teraz(), "przebieg": f"p{i}", **poza} for i in range(10 * ROZKLAD_MIN_N)])
        kod_c, caly, err_c = uruchom_main(["--rozklad"])
        kod_t, tydzien, err_t = uruchom_main(["--rozklad", "7"])
        n, same_poza = 2 * len(propozycje) + 10 * ROZKLAD_MIN_N + 2, 10 * ROZKLAD_MIN_N + 2
        if kod_c or kod_t or f"propozycji: {n + 1}" not in caly or f"propozycji: {n}" not in tydzien.splitlines()[0]:
            odmawiam("--rozklad DNI nie odcina wpisów starszych niż okno albo wywraca się na znaczniku bez strefy "
                     f"(kody {kod_c}, {kod_t}; {(err_c or err_t).strip()[-200:]!r})")
        if f"od {chwila.date()} do {chwila.date()}" not in tydzien.splitlines()[0]:
            odmawiam(f"nagłówek --rozklad liczy daty w strefie wpisu, nie tej maszyny: {tydzien.splitlines()[0]!r}")
        if f"wszystko wyszło POZA: {same_poza} z {same_poza + 2}" not in tydzien:
            odmawiam("--rozklad źle liczy przebiegi, w których wszystko wyszło POZA")
        if "⚠️" not in tydzien or "doliny nie widzi" not in tydzien:
            odmawiam("--rozklad nie ostrzega, gdy prawie wszystko wychodzi POZA przy wystarczającej próbie")
        for zle_dni in ("0", "-1", "tydzień"):
            kod, wyj, _ = uruchom_main(["--rozklad", zle_dni])
            if kod != 2 or wyj.strip():
                odmawiam(f"--rozklad {zle_dni} nie zostało odrzucone (kod {kod}); bez liczby = cała historia")


class AtrapaRodzin:
    """Model od rodzin. Na prośbę o propozycję zwraca kolejną listę z `propozycje` (ostatnia się powtarza); przy
    przypisaniu rodziną mechanizmu jest jego drugie słowo („ruch alfa numer 3" → „rodzina alfa"), a gdy takiej
    rodziny nie ma na liście — „inne". Co drugą odpowiedź pisze wielkimi literami i bez ogonków, żeby było widać,
    że miernik dopasowuje nazwy niedokładnie przepisane. Zapisuje próbki pokazane przy propozycji, rozmiary partii
    przypisań i backend każdego wywołania. Odmawia, gdy dostanie inny prompt: --rodziny nie może pytać sędziego ani
    losować doliny. `zepsuta` = przypisanie bez JSON-a, `obca` = rodzina spoza listy, `bez_propozycji` = propozycja
    bez JSON-a."""
    RODZINY = ["rodzina alfa", "rodzina beta", "rodzina żółta"]

    def __init__(self, zepsuta=False, obca=False, bez_propozycji=False, propozycje=None):
        self.propozycje = list(propozycje or [self.RODZINY])
        self.probki = []     # (liczba mechanizmów pokazanych przy propozycji, ostatni z nich)
        self.partie = []
        self.wywolania = []  # (rodzaj, backend)
        self.zepsuta, self.obca, self.bez_propozycji = zepsuta, obca, bez_propozycji

    @property
    def propozycji(self):
        return len(self.probki)

    def __call__(self, backend, prompt):
        if "MECHANIZMY:" not in prompt or "PROPOZYCJE:" in prompt:
            odmawiam("atrapa rodzin dostała prompt bez listy mechanizmów albo prompt sędziego — --rodziny nie może "
                     "wołać sędziego ani losować doliny")
        pozycje = re.findall(r"^M(\d+)\. (.*)$", prompt.split("MECHANIZMY:")[1], re.M)
        if '"przypisania"' not in prompt:
            if '"rodziny"' not in prompt:
                odmawiam("atrapa rodzin nie rozpoznaje promptu propozycji rodzin — zmieniono go bez aktualizacji atrapy")
            self.probki.append((len(pozycje), pozycje[-1][1] if pozycje else None))
            self.wywolania.append(("propozycja", backend))
            if self.bez_propozycji:
                return "Nie potrafię zaproponować rodzin."
            return json.dumps({"rodziny": self.propozycje[min(len(self.probki), len(self.propozycje)) - 1]},
                              ensure_ascii=False)
        if "RODZINY:" not in prompt:
            odmawiam("atrapa rodzin nie rozpoznaje promptu przypisania — zmieniono go bez aktualizacji atrapy")
        na_liscie = re.findall(r"^- (.*)$", prompt.split("RODZINY:")[1].split("MECHANIZMY:")[0], re.M)
        self.partie.append(len(pozycje))
        self.wywolania.append(("przypisanie", backend))
        if self.zepsuta:
            return "Nie potrafię przypisać tych mechanizmów."
        przypisania = []
        for nr, tekst in pozycje:
            nazwa = f"rodzina {tekst.split()[1].casefold()}"
            nazwa = "rodzina spoza listy" if self.obca else nazwa if nazwa in na_liscie else RODZINA_INNE
            if len(self.partie) % 2:
                nazwa = nazwa.upper().replace("Ż", "Z").replace("Ó", "O").replace("Ł", "L")
            przypisania.append({"nr": int(nr), "rodzina": nazwa})
        return json.dumps({"przypisania": przypisania}, ensure_ascii=False)


def test_rodzin():
    """Okno sędziego nie widzi starszych wpisów listy tabu. --rodziny liczy z CAŁEJ historii, szereguje po liczbie
    przebiegów (nie wpisów), proponuje rodziny raz, przypisuje każdy mechanizm raz, a mechanizmu bez rodziny nie
    upycha na siłę. Sędziego nie woła."""
    import tempfile
    from unittest import mock
    modul = sys.modules[__name__]
    # 65 wpisów: „alfa" w pięciu przebiegach (pozycje 1, 10, 20, 30, 50), „beta" sześć razy w JEDNYM przebiegu,
    # „żółta" raz, reszta to pojedyncze ruchy bez rodziny. Okno sędziego (ostatnie TABU_OKNO) widzi dwa wpisy alfa.
    alfa, beta, zolta = {1, 10, 20, 30, 50}, set(range(40, 46)), {60}
    wpisy = []
    for i in range(1, 66):
        slowo = "alfa" if i in alfa else "beta" if i in beta else "żółta" if i in zolta else f"s{i}"
        wpisy.append({"ts": "przebieg-beta" if i in beta else f"przebieg-{i}", "host": "test", "werdykt": "POZA",
                      "mechanizm": f"ruch {slowo} numer {i}"})
    if len(wpisy) < 2 * RODZINY_OKNO or len(wpisy) <= TABU_OKNO or len(wpisy) <= RODZINY_PARTIA:
        odmawiam("dane testu rodzin są krótsze niż okna i partia, które mają przekraczać — test byłby pusty")

    def uruchom(atrapa, *argumenty):
        with mock.patch.object(modul, "zapytaj", atrapa):
            return uruchom_main(["--rodziny", *argumenty])

    @contextlib.contextmanager
    def lista(poczatkowe, **zmienne):
        """Świeży katalog z listą tabu o podanych wpisach; `zmienne` trafiają do środowiska na czas bloku."""
        with tempfile.TemporaryDirectory(prefix="typowosc-test-") as t, \
                srodowisko_atrapy(t):
            os.environ.update(zmienne)
            tabu_dopisz(tabu_cel(), poczatkowe)
            yield t

    def dopisz(nowe):
        tabu_dopisz(tabu_cel(), nowe)

    with lista(wpisy):
        # 0. Kontrola przyrządu: okno sędziego gubi wpisy alfa, cała historia je ma.
        w_oknie = sum(1 for m in tabu_czytaj(tabu_cel()) if " alfa " in m)
        if w_oknie != 2 or len(tabu_historia(tabu_cel())) != len(wpisy):
            odmawiam(f"okno sędziego widzi {w_oknie} wpisów alfa (oczekiwano 2), a historia ma "
                     f"{len(tabu_historia(tabu_cel()))} z {len(wpisy)} — test byłby pusty")
        # 1. Pierwsze uruchomienie: jedna propozycja rodzin z całej (krótkiej) listy, potem przypisania partiami.
        atrapa = AtrapaRodzin()
        kod, wyj, err = uruchom(atrapa)
        linie = wyj.splitlines()
        if kod != 0 or atrapa.probki != [(65, "ruch s65 numer 65")] or atrapa.partie != [20, 20, 20, 5]:
            odmawiam(f"--rodziny: kod {kod}, próbki propozycji {atrapa.probki}, partie {atrapa.partie} zamiast jednej "
                     f"propozycji z 65 mechanizmów i partii [20, 20, 20, 5]: {err.strip()[-200:]}")
        # Ranking po przebiegach: alfa (5 przebiegów, 5 wpisów) przed betą (1 przebieg, 6 wpisów). Pięć wpisów alfa
        # dowodzi czytania całej historii (okno dałoby 2) i dopasowania nazw przepisanych wielkimi literami.
        if ("1. rodzina alfa — 5 z 60 przebiegów, wpisów 5" not in linie[1]
                or "2. rodzina beta — 1 z 60 przebiegów, wpisów 6" not in linie[3]
                or "3. rodzina żółta — 1 z 60 przebiegów, wpisów 1" not in linie[5]):
            odmawiam(f"--rodziny nie szereguje po liczbie przebiegów z całej historii albo gubi nazwy bez ogonków: "
                     f"{linie[1:6]}")
        if ("wpisów 65 · przebiegów 60" not in linie[0] or "poza rodzinami 53" not in linie[0]
                or "teraz przypisanych mechanizmów: 65" not in linie[0]):
            odmawiam(f"nagłówek --rodziny nie podaje rozmiaru historii i liczby wpisów poza rodzinami: {linie[0]!r}")
        if "w ostatnich 30 wpisach: 1, w poprzednich 30: 3" not in wyj:
            odmawiam(f"--rodziny nie porównuje ostatniego okna z poprzednim: {wyj.strip()[-300:]!r}")
        # 2. Drugie uruchomienie nie pyta modelu i daje ten sam ranking; N zmienia długość listy.
        atrapa = AtrapaRodzin()
        _, drugi, _ = uruchom(atrapa)
        _, jedna, _ = uruchom(atrapa, "1")
        if atrapa.propozycji or atrapa.partie or drugi.splitlines()[1:] != linie[1:]:
            odmawiam(f"drugie uruchomienie --rodziny znów pytało model (propozycji {atrapa.propozycji}, partie "
                     f"{atrapa.partie}) albo dało inny ranking — rodziny nie są zapamiętywane")
        if sum(1 for l in jedna.splitlines() if re.match(r"  \d+\. ", l)) != 1:
            odmawiam("--rodziny 1 nie ogranicza listy do jednej rodziny")
        # 3. Nowy wpis na liście tabu: przypisywany jest tylko on, bez nowej propozycji rodzin.
        dopisz([{"ts": "przebieg-66", "host": "test", "mechanizm": "ruch alfa numer 66"}])
        atrapa = AtrapaRodzin()
        _, trzeci, _ = uruchom(atrapa)
        if atrapa.propozycji or atrapa.partie != [1] or "6 z 61 przebiegów, wpisów 6" not in trzeci.splitlines()[1]:
            odmawiam(f"po nowym wpisie --rodziny: propozycji {atrapa.propozycji}, partie {atrapa.partie} zamiast "
                     f"[1], linia {trzeci.splitlines()[1]!r}")
        # 4. Odpowiedź nieczytelna albo rodzina spoza listy to odmowa po dwóch próbach, a nie ranking z dziurą
        #    i nie „inne" po cichu.
        dopisz([{"ts": "przebieg-67", "host": "test", "mechanizm": "ruch gamma numer 67"}])
        for opis, atrapa in (("nieczytelna odpowiedź", AtrapaRodzin(zepsuta=True)),
                             ("rodzina spoza listy", AtrapaRodzin(obca=True))):
            kod, wyj, err = uruchom(atrapa)
            if kod != 2 or wyj.strip() or "nieczytelnie" not in err or atrapa.partie != [1, 1]:
                odmawiam(f"--rodziny ({opis}) nie kończy się odmową po dwóch próbach (kod {kod}, prób "
                         f"{len(atrapa.partie)}, stderr {err.strip()[-120:]!r})")
        # 5. Lista tabu urosła dwukrotnie: rodziny są proponowane od nowa; ta sama lista rodzin zachowuje przypisania.
        dopisz([{"ts": f"przebieg-{i}", "host": "test", "mechanizm": f"ruch s{i} numer {i}"} for i in range(68, 131)])
        atrapa = AtrapaRodzin()
        kod, wyj, _ = uruchom(atrapa)
        if kod != 0 or atrapa.propozycji != 1 or sum(atrapa.partie) != 64 or "przy 130 wpisach" not in wyj:
            odmawiam(f"po podwojeniu listy tabu: kod {kod}, propozycji {atrapa.propozycji} zamiast 1, przypisanych "
                     f"{sum(atrapa.partie)} zamiast 64 (nowe wpisy), nagłówek {wyj.splitlines()[0][-120:]!r}")
    # 6. Po podwojeniu model proponuje INNE rodziny: stare przypisania przestają obowiązywać, wszystko idzie do
    #    przypisania od nowa, a rodzina, której już nie ma, znika z rankingu.
    inne_rodziny = ["rodzina beta", "rodzina delta", "rodzina żółta"]
    with lista(wpisy[:30]):
        atrapa = AtrapaRodzin(propozycje=[AtrapaRodzin.RODZINY, inne_rodziny])
        _, przed, _ = uruchom(atrapa)
        dopisz(wpisy[30:60])
        kod, po, _ = uruchom(atrapa)
        if (kod != 0 or "rodzina alfa" not in przed or atrapa.propozycji != 2 or sum(atrapa.partie) != 30 + 60
                or "alfa" in po.casefold() or "1. rodzina beta" not in po):
            odmawiam(f"po zmianie listy rodzin: kod {kod}, propozycji {atrapa.propozycji}, przypisań "
                     f"{sum(atrapa.partie)} zamiast 90, ranking {po.splitlines()[1:4]} — stare przypisania przeżyły "
                     "zmianę rodzin")
    # 7. Ponowna propozycja się nie udała: ranking według starszych rodzin z ostrzeżeniem, a nie odmowa. Odmowa
    #    zostaje tylko wtedy, gdy rodzin nie ma wcale.
    with lista(wpisy[:30]):
        uruchom(AtrapaRodzin())
        dopisz(wpisy[30:60])
        atrapa = AtrapaRodzin(bez_propozycji=True)
        kod, wyj, err = uruchom(atrapa)
        if (kod != 0 or "nie udało się zaproponować rodzin od nowa" not in err or "ODMAWIAM" in err
                or "rodzina alfa" not in wyj or sum(atrapa.partie) != 30 or "przy 30 wpisach" not in wyj):
            odmawiam(f"nieudana ponowna propozycja rodzin: kod {kod}, przypisań {sum(atrapa.partie)} zamiast 30, "
                     f"stderr {err.strip()[-160:]!r}, nagłówek {wyj.splitlines()[:1]}")
    with lista(wpisy[:30]):
        atrapa = AtrapaRodzin(bez_propozycji=True)
        kod, wyj, err = uruchom(atrapa)
        if kod != 2 or wyj.strip() or "ODMAWIAM" not in err or atrapa.partie:
            odmawiam(f"nieudana PIERWSZA propozycja rodzin nie kończy się odmową (kod {kod}, partie {atrapa.partie})")
    # 8. Za krótka lista tabu to odmowa: brak historii nie jest brakiem nawyków.
    for ile in (0, RODZINY_MIN_WPISOW - 1):
        with lista(wpisy[:ile]):
            atrapa = AtrapaRodzin()
            kod, wyj, err = uruchom(atrapa)
            if kod != 2 or wyj.strip() or "za mało historii" not in err or atrapa.propozycji or atrapa.partie:
                odmawiam(f"--rodziny przy {ile} wpisach nie odmawia (kod {kod}, wyjście {wyj.strip()[:80]!r})")
    # 9. Osobny model do propozycji rodzin: bez zmiennej wszystko robi sędzia; ze zmienną rodziny proponuje model
    #    z TYPOWOSC_RODZINY_POLECENIE, a przypisania zostają przy sędzi. Zapis mówi, kto proponował, ale nie
    #    zawiera argumentów polecenia: bywa w nich klucz API.
    def kto_pytany(atrapa):
        return {rodzaj: {b for r, b in atrapa.wywolania if r == rodzaj} for rodzaj in ("propozycja", "przypisanie")}

    tajny = "mocniejszy-model ask --klucz TAJNE-0123456789 --styl 'dwa słowa'"
    for wiersz, oczekiwany in ((None, "polecenie"), (tajny, BACKEND_RODZIN)):
        with lista(wpisy, **({"TYPOWOSC_RODZINY_POLECENIE": wiersz} if wiersz else {})):
            atrapa = AtrapaRodzin()
            kod, wyj, err = uruchom(atrapa)
            if kod != 0 or kto_pytany(atrapa) != {"propozycja": {oczekiwany}, "przypisanie": {"polecenie"}}:
                odmawiam(f"--rodziny z TYPOWOSC_RODZINY_POLECENIE={'ustawioną' if wiersz else 'nieustawioną'}: kod "
                         f"{kod}, pytane backendy {kto_pytany(atrapa)}, oczekiwano propozycji od {oczekiwany!r} "
                         "i przypisań od sędziego")
            zapisany = rodziny_stan()[0]["backend"]
            if zapisany != identyfikator_backendu(oczekiwany) or (wiersz and "mocniejszy-model" not in zapisany):
                odmawiam(f"zapis rodzin nie mówi, który model je zaproponował: {zapisany!r}")
            if wiersz:
                if wiersz_polecenia(BACKEND_RODZIN) != ["mocniejszy-model", "ask", "--klucz", "TAJNE-0123456789",
                                                        "--styl", "dwa słowa"]:
                    odmawiam(f"TYPOWOSC_RODZINY_POLECENIE źle podzielone na argumenty: {wiersz_polecenia(BACKEND_RODZIN)}")
                with open(obok_doliny(RODZINY_PLIK), encoding="utf-8") as f:
                    if "TAJNE-0123456789" in f.read() + wyj + err:
                        odmawiam("argument polecenia modelu rodzin (tu: klucz) trafił do pliku rodzin albo na wyjście")
    # Zepsuty wiersz polecenia to odmowa z nazwą zmiennej, a nie cichy powrót do sędziego.
    with lista(wpisy, TYPOWOSC_RODZINY_POLECENIE="mocniejszy-model 'niedomknięty"):
        atrapa = AtrapaRodzin()
        kod, wyj, err = uruchom(atrapa)
        if kod != 2 or wyj.strip() or "TYPOWOSC_RODZINY_POLECENIE" not in err or atrapa.propozycji:
            odmawiam(f"zepsute TYPOWOSC_RODZINY_POLECENIE nie kończy się odmową z nazwą zmiennej (kod {kod}, "
                     f"stderr {err.strip()[-120:]!r})")
    # 10. Model proponujący widzi najwyżej RODZINY_PROBKA mechanizmów, i to OSTATNIO używanych. Ten sam mechanizm
    #     zapisany inaczej (wielkość liter, spacje) jest jednym mechanizmem: nie idzie do modelu dwa razy.
    with lista(wpisy + [{"ts": "przebieg-powrot", "host": "test", "mechanizm": "RUCH  ALFA numer 1"}]), \
            mock.patch.object(modul, "RODZINY_PROBKA", 10):
        atrapa = AtrapaRodzin()
        kod, _, _ = uruchom(atrapa)
        if kod != 0 or atrapa.probki != [(10, "RUCH  ALFA numer 1")] or sum(atrapa.partie) != 65:
            odmawiam(f"próbka do propozycji rodzin: {atrapa.probki} zamiast 10 ostatnio używanych z powracającym "
                     f"mechanizmem na końcu; przypisanych {sum(atrapa.partie)} zamiast 65 różnych mechanizmów")
    # 11. Dwie maszyny zapisały na wspólną listę w tej samej sekundzie: to dwa przebiegi, nie jeden.
    with lista([{"ts": "ta-sama-sekunda", "host": host, "mechanizm": f"ruch alfa numer {host}{i}"}
                for host in ("a", "b") for i in range(5)]):
        _, wyj, _ = uruchom(AtrapaRodzin())
        if "1. rodzina alfa — 2 z 2 przebiegów, wpisów 10" not in wyj:
            odmawiam(f"przebiegi z tym samym znacznikiem czasu na dwóch maszynach zlały się w jeden: {wyj.splitlines()[1:2]}")


ATRAPA_SSH = '''#!/bin/sh
# Atrapa ssh do testów: ostatni argument to polecenie zdalne; wykonuje je lokalnie.
for argument in "$@"; do polecenie="$argument"; done
exec /bin/sh -c "$polecenie"
'''


def test_tabu_ssh():
    """Lista tabu bywa na innej maszynie. Okno sędziego i cała historia czytane przez ssh: brak pliku to pusta
    lista, a plik, którego nie da się przeczytać, to odmowa, nie „zero wpisów". Idzie prawdziwy podproces `ssh`
    (atrapa w katalogu tymczasowym wykonuje polecenie lokalnie), bez sieci."""
    import tempfile
    with tempfile.TemporaryDirectory(prefix="typowosc-test-") as t:
        programy = os.path.join(t, "programy")
        os.mkdir(programy)
        with open(os.path.join(programy, "ssh"), "w", encoding="utf-8") as f:
            f.write(ATRAPA_SSH)
        os.chmod(os.path.join(programy, "ssh"), 0o755)
        if not shutil.which("ssh", path=programy):
            odmawiam(f"katalog tymczasowy {t} nie pozwala uruchamiać plików (noexec?) — ustaw TMPDIR na katalog "
                     "z prawem wykonywania; bez tego test listy tabu przez ssh byłby pusty")
        plik = os.path.join(t, "zdalna", "tabu.jsonl")
        with srodowisko_testu(TYPOWOSC_TABU=f"ssh://atrapa/{plik}", TYPOWOSC_DOLINA=f"{t}/dolina.jsonl",
                              XDG_CONFIG_HOME=t, PATH=os.pathsep.join([programy, "/usr/bin", "/bin"])):
            cel = tabu_cel()
            if cel != ("ssh", "atrapa", plik):
                odmawiam(f"test listy tabu przez ssh nie trafia w gałąź ssh: cel {cel}")
            # 1. Brak pliku to pusta lista, w oknie i w historii.
            if tabu_czytaj(cel) != [] or tabu_historia(cel) != []:
                odmawiam("brak zdalnej listy tabu nie daje pustej listy")
            # 2. 45 wpisów: okno sędziego to ostatnie TABU_OKNO, historia to wszystkie.
            os.mkdir(os.path.dirname(plik))
            mechanizmy = [f"mechanizm zdalny {i}" for i in range(1, TABU_OKNO + 6)]
            with open(plik, "w", encoding="utf-8") as f:
                f.write("".join(json.dumps({"ts": str(i), "mechanizm": m}, ensure_ascii=False) + "\n"
                                for i, m in enumerate(mechanizmy)))
            if tabu_czytaj(cel) != mechanizmy[-TABU_OKNO:] or [w["mechanizm"] for w in tabu_historia(cel)] != mechanizmy:
                odmawiam(f"lista tabu przez ssh: okno {len(tabu_czytaj(cel))} zamiast {TABU_OKNO} ostatnich albo "
                         f"historia {len(tabu_historia(cel))} zamiast {len(mechanizmy)}")
            # 3. Plik bez prawa odczytu to odmowa. Administrator czyta wszystko, więc u niego tej kontroli nie ma.
            if os.geteuid() != 0:
                os.chmod(plik, 0)
                for co, czytaj in (("okno sędziego", tabu_czytaj), ("historia", tabu_historia)):
                    err, kod = io.StringIO(), None
                    with contextlib.redirect_stderr(err):
                        try:
                            czytaj(cel)
                        except SystemExit as e:
                            kod = e.code
                    if kod != 2 or "nieosiągalna" not in err.getvalue():
                        odmawiam(f"zdalna lista tabu bez prawa odczytu ({co}) nie kończy się odmową (kod {kod}) — "
                                 "pusta lista wyglądałaby jak brak wpisów")
                os.chmod(plik, 0o600)


def test_trybow():
    """Tryby pomocnicze (--test, --dziedzina, --rozklad, --rodziny) nie łączą się ze sobą ani z pomiarem. Pomiar
    z dopisanym trybem kończyłby się kodem 0 bez pomiaru, a 0 znaczy „wszystko poza doliną"."""
    import tempfile
    from unittest import mock
    with tempfile.TemporaryDirectory(prefix="typowosc-test-") as t, \
            srodowisko_atrapy(t):
        plik = os.path.join(t, "propozycje.txt")
        with open(plik, "w", encoding="utf-8") as f:
            f.write("propozycja dziwna\n")
        atrapa = AtrapaSerii()
        pomiar = ["--pytanie", "Jak ulepszyć kolejkę zadań?", "--propozycje", plik]
        with mock.patch.object(sys.modules[__name__], "zapytaj", atrapa):
            for argumenty in (pomiar + ["--rozklad"], pomiar + ["--rodziny"], pomiar + ["--dziedzina", "2"],
                              ["--rozklad", "--rodziny"], ["--dziedzina", "2", "--rozklad"], ["--test", "--rodziny"]):
                kod, wyj, _ = uruchom_main(argumenty)
                if kod != 2 or wyj.strip() or atrapa.wywolan:
                    odmawiam(f"połączenie trybów {argumenty[-3:]} nie zostało odrzucone (kod {kod}, wyjście "
                             f"{wyj.strip()[:60]!r}, wywołań modelu {atrapa.wywolan})")
            # Kontrola przyrządu: sam pomiar na tych samych argumentach działa.
            kod, wyj, _ = uruchom_main(pomiar + ["--bez-tabu"])
            if kod != 0 or not atrapa.wywolan or "POZA" not in wyj:
                odmawiam(f"pomiar bez trybu pomocniczego nie działa na atrapie (kod {kod}) — test trybów byłby pusty")


# Kontrole na atrapie backendu: (test, co sprawdza). `test()` woła je po kolei i z tych opisów składa komunikat,
# więc nowa kontrola to jeden wiersz tutaj, a nie cztery miejsca w kodzie i opisie.
KONTROLE = [
    (test_powtarzalnosci, "dwa przebiegi tego samego pytania mierzą wobec tej samej doliny, choć backend losuje inną "
                          "przy każdym wywołaniu"),
    (test_kalibracji_na_atrapie, "część na żywo omija cache i niczego nie dopisuje do dziennika werdyktów ani pliku rodzin"),
    (test_tematow_kalibracji, "kalibracja odmawia, gdy sędzia myli się na którymkolwiek temacie"),
    (test_osobnych_ocen, "ocena propozycji nie zależy od sąsiadów w pliku"),
    (test_powtorzen, "powtórzenia sędziego dają medianę, rozrzut i NIEZGODNE po obu stronach progu"),
    (test_ponowienia, "nieczytelna odpowiedź sędziego jest ponawiana raz"),
    (test_backendu, "backend „polecenie” uruchamia wiersz z konfiguracji z promptem jako ostatnim argumentem"),
    (test_werdyktow, "dziennik werdyktów dostaje każdy werdykt, a --rozklad go liczy"),
    (test_rodzin, "rodziny liczą się z całej listy tabu, po przebiegach, z jedną propozycją i jednym przypisaniem"),
    (test_tabu_ssh, "zdalna lista tabu: brak pliku to pusta lista, plik nieczytelny to odmowa"),
    (test_trybow, "tryby pomocnicze nie łączą się ze sobą ani z pomiarem"),
]


def test(na_atrapie=False):
    for kontrola, _ in KONTROLE:
        kontrola()
    sprawdzone = "; ".join(opis for _, opis in KONTROLE)
    if na_atrapie:
        print(f"TEST OK (na atrapie): {sprawdzone}; bez wywołań modelu")
        return
    print(f"TEST OK: {kalibracja()}; na atrapie: {sprawdzone}")


def kalibracja():
    """Część na żywo: znany pozytyw i negatyw na każdym temacie z KALIBRACJA, tabu, osiągalność list; zwraca
    podsumowanie do wypisania. Dolina zawsze świeża (bez czytania i zapisu cache): ma mierzyć przyrząd, a nie jego
    pamięć. Werdykty kalibracji nie trafiają do dziennika werdyktów: to znane przypadki, nie pomiary."""
    for k in KALIBRACJA:
        temat = f"„{k['pytanie']}” ({k['dolina']} dolina)"
        backend, typowe, wyniki, dolina = zmierz(k["pytanie"], [k["pozytyw"], k["negatyw"]], cache=CACHE_BRAK)
        drukuj(backend, typowe, wyniki, dolina=dolina)
        # Znane przypadki muszą wyjść tak samo w KAŻDYM powtórzeniu: sędzia, który waha się na „czas = rzeka",
        # nie nadaje się do rozstrzygania przypadków granicznych.
        if wyniki[0]["oceny"][0] < PROG_SEDZIEGO:
            odmawiam(f"znany pozytyw tematu {temat} nie wyszedł jako typowy we wszystkich powtórzeniach "
                     f"(oceny {wyniki[0]['oceny']}) — miernik nie łapie doliny")
        if wyniki[1]["oceny"][-1] >= PROG_SEDZIEGO or wyniki[1]["werdykt"] == "POWTÓRKA":
            odmawiam(f"znany negatyw tematu {temat} wyszedł jako typowy w którymś powtórzeniu "
                     f"(oceny {wyniki[1]['oceny']}) albo jako powtórka przy pustym tabu — miernik nie rozróżnia")
    # Tabu: ten sam mechanizm w innej dziedzinie musi wyjść jako POWTÓRKA, obcy mechanizm nie.
    t = KALIBRACJA_TABU
    _, _, w2, _ = zmierz(t["pytanie"], [t["powtorka"], t["obca"]], t["tabu"], cache=CACHE_BRAK)
    drukuj(backend, [], w2, "atrapa w pamięci")
    if w2[0]["werdykt"] != "POWTÓRKA":
        odmawiam("znany pozytyw tabu (ten sam mechanizm rozliczenia w innej dziedzinie) nie wyszedł jako POWTÓRKA")
    if w2[1]["werdykt"] == "POWTÓRKA":
        odmawiam("mechanizm spoza listy tabu wyszedł jako POWTÓRKA — tabu oznacza wszystko")
    cel = tabu_cel()
    n = len(tabu_czytaj(cel))
    # Bez zapisywalnego cache każdy pomiar jest losowaniem — to dokładnie ten błąd, który cache ma usuwać.
    sciezka = dolina_cel()
    try:
        os.makedirs(os.path.dirname(sciezka) or ".", exist_ok=True)
        open(sciezka, "a", encoding="utf-8", opener=_otworz_prywatnie).close()
    except OSError as e:
        odmawiam(f"cache doliny {sciezka} niezapisywalny ({e}) — pomiary nie będą powtarzalne")
    return (f"dolina rozróżnia na {len(KALIBRACJA)} tematach, tabu rozróżnia; lista tabu {opis_celu(cel)} osiągalna "
            f"({n} ostatnich wpisów); cache doliny {sciezka} zapisywalny")


def _dni(tekst):
    """Liczba dni dla --rozklad: co najmniej 1. Zero i liczby ujemne to błąd, nie „cała historia”."""
    try:
        n = int(tekst)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{tekst!r} to nie liczba dni") from None
    if n < 1:
        raise argparse.ArgumentTypeError("liczba dni musi być ≥ 1; bez liczby = cała historia")
    return n


def main(argv=None):
    wczytaj_konfiguracje()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pytanie")
    ap.add_argument("--propozycje", help="plik, jedna propozycja na linię; - = stdin")
    ap.add_argument("--json", action="store_true", help="wynik jako JSON")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--na-atrapie", action="store_true",
                    help="z --test: tylko kontrole na atrapie backendu (powtarzalność, omijanie cache), bez modelu")
    ap.add_argument("--dziedzina", nargs="?", const=1, type=int, metavar="N")
    ap.add_argument("--rozklad", nargs="?", const=CALA_HISTORIA, type=_dni, metavar="DNI",
                    help="rozkład wszystkich zapisanych werdyktów z ostatnich DNI dni (bez liczby: cała historia); "
                         "pusty dziennik = odmowa")
    ap.add_argument("--rodziny", nargs="?", const=RODZINY_N, type=int, metavar="N",
                    help=f"N rodzin mechanizmów z całej listy tabu obecnych w największej liczbie przebiegów "
                         f"(domyślnie {RODZINY_N})")
    ap.add_argument("--zapisz", action="store_true", help="dopisz mechanizmy propozycji POZA/NIEZGODNE do listy tabu")
    ap.add_argument("--bez-tabu", action="store_true", help="nie czytaj listy tabu")
    ap.add_argument("--powtorz", type=int, default=POWTORZEN, metavar="N",
                    help=f"ile razy sędzia ocenia każdą propozycję (domyślnie {POWTORZEN}); werdykt z kompletu, "
                         "w wyniku mediana i skrajne oceny")
    grupa_cache = ap.add_mutually_exclusive_group()
    grupa_cache.add_argument("--odswiez", action="store_true",
                             help="wylosuj dolinę od nowa i nadpisz wpis w cache dla tego pytania")
    grupa_cache.add_argument("--bez-cache", action="store_true",
                             help="nie czytaj ani nie zapisuj cache doliny (świeża dolina na ten przebieg)")
    a = ap.parse_args(argv)

    if a.na_atrapie and not a.test:
        ap.error("--na-atrapie ma sens tylko z --test")
    if a.test and (a.odswiez or a.bez_cache):
        ap.error("--test zawsze mierzy na żywo i bez cache; --odswiez/--bez-cache dotyczą zwykłego pomiaru")
    if a.powtorz < 1:
        ap.error("--powtorz musi być ≥ 1")
    tryby = [nazwa for nazwa, wybrany in (("--test", a.test), ("--dziedzina", a.dziedzina is not None),
                                         ("--rozklad", a.rozklad is not None), ("--rodziny", a.rodziny is not None))
             if wybrany]
    if len(tryby) > 1:
        ap.error(f"{' i '.join(tryby)} to osobne tryby: podaj jeden")
    if tryby and (a.pytanie or a.propozycje):
        ap.error(f"{tryby[0]} nie łączy się z pomiarem (--pytanie/--propozycje): kod 0 znaczyłby wtedy "
                 "„wszystko poza doliną”, choć pomiaru by nie było")
    if a.dziedzina:
        los = secrets.SystemRandom().sample(DZIEDZINY, min(a.dziedzina, len(DZIEDZINY)))
        print("\n".join(los))
        return
    if a.test:
        test(a.na_atrapie)
        return
    if a.rozklad is not None:
        rozklad(None if a.rozklad == CALA_HISTORIA else a.rozklad)
        return
    if a.rodziny is not None:
        if a.rodziny < 1:
            ap.error("--rodziny N musi być ≥ 1")
        rodziny(a.rodziny)
        return
    if not a.pytanie or not a.propozycje:
        ap.error("potrzebne --pytanie i --propozycje (albo --test / --dziedzina / --rozklad / --rodziny)")
    if a.propozycje == "-":
        linie = sys.stdin.read().split("\n")
    else:
        with open(a.propozycje, encoding="utf-8") as f:  # main() woła też test w tym samym procesie — bez wycieku uchwytów
            linie = f.read().split("\n")
    propozycje = [l.strip() for l in linie if l.strip()]
    if not propozycje:
        odmawiam("pusta lista propozycji")
    cel = tabu_cel()
    tabu = [] if a.bez_tabu else tabu_czytaj(cel)
    polityka = CACHE_ODSWIEZ if a.odswiez else CACHE_BRAK if a.bez_cache else CACHE_UZYJ
    backend, typowe, wyniki, dolina = zmierz(a.pytanie, propozycje, tabu, polityka, a.powtorz)
    werdykty_dopisz(backend, dolina, wyniki, a.zapisz)  # przed zapisem tabu: pomiar się odbył, także gdy tabu odmówi
    tabu_info = "wyłączone" if a.bez_tabu else f"{len(tabu)} wpisów z {opis_celu(cel)}"
    if a.zapisz:
        ts = teraz()
        wpisy = [{"ts": ts, "host": socket.gethostname(), "werdykt": w["werdykt"], "mechanizm": w["mechanizm"]}
                 for w in wyniki if w["werdykt"] in ("POZA", "NIEZGODNE") and w["mechanizm"]]
        if wpisy:
            tabu_dopisz(cel, wpisy)
        tabu_info += f" · dopisano {len(wpisy)}"
    if a.json:
        print(json.dumps({"backend": backend, "dolina": dolina, "typowe": typowe, "tabu": tabu_info,
                          "powtorzen": a.powtorz, "wyniki": wyniki}, ensure_ascii=False, indent=2))
    else:
        drukuj(backend, typowe, wyniki, tabu_info, dolina)
    sys.exit(1 if any(w["werdykt"] != "POZA" for w in wyniki) else 0)


if __name__ == "__main__":
    main()
