#!/usr/bin/env python3
"""zanurzenie — bramka i partytura opowieści immersyjnej (skill bajarz-immersyjny).

Wejście: tekst z nagłówkami `## ` (Próg, sceny, Powrót, Za kulisami), akapity rozdzielone pustą
linią, dyrektywy lektora jako osobne akapity: `[cisza 4 s]` (0,5–30 s) i `[tempo 0,9]` (0,7–1,3).

  python3 zanurzenie.py plik.txt                              bramka: 🔴 błędy, 🟠 uwagi, liczby na część
  python3 zanurzenie.py --dla-lektora plik.txt                tekst do nagrania na stdout, bez dyrektyw
      [--zostaw-dyrektywy]                                    dla nagrywarki, która zamienia je na ciszę i tempo
      [--bez-kulis]                                           bez części „Za kulisami”
  python3 zanurzenie.py --test                                samokontrola: zły wzorzec pada, dobry przechodzi

Kody wyjścia: 0 bez 🔴 · 1 są 🔴 · 2 ODMAWIAM (zły plik, zła dyrektywa, nieznana flaga, samokontrola).
"""
import re
import statistics
import sys
from pathlib import Path

# To, czy nagrywarka rozumie dyrektywy, wie jej własna dokumentacja, nie ten skrypt: domyślnie --dla-lektora
# zdejmuje dyrektywy (nagrywarka, która ich nie zna, przeczytałaby je na głos), a zostawia je jawna flaga.
FLAGI = {"--test", "--dla-lektora", "--zostaw-dyrektywy", "--bez-kulis"}

CISZA = re.compile(r"^\[cisza (\d+(?:[.,]\d+)?) ?s\]$")
TEMPO = re.compile(r"^\[tempo (\d(?:[.,]\d+)?)\]$")
CISZA_ZAKRES = (0.5, 30.0)
TEMPO_ZAKRES = (0.7, 1.3)

WARSZTAT = re.compile(
    r"\b(gogl\w*|czujnik\w*|sensor\w*|przeglądark\w*|aplikacj\w*|symulac\w*|symulowan\w*|makiet\w*"
    r"|umown\w*|wirtualn\w*|piksel\w*|headset\w*|kontroler\w*|w wyobraźni|wyobraź sobie)", re.I)
UCZUCIA = re.compile(
    r"\b(poczujesz|ogarni[ae] cię|robi (?:ci )?się (?:ciszej|spokojniej|lżej|raźniej|nieswojo|błogo)"
    r"|ze zdumieniem|z zachwytem|z ulgą|spok[oó]j\w*|ulg[aęią]\b|zachwyt\w*|zdumi\w*|niepok[oó]j\w*"
    r"|lęk\w*|strach\w*|bezpieczn\w*|przeraż\w*|wzrusz\w*)", re.I)
WZROK = re.compile(r"\b(widzisz|zobaczysz|patrzysz|spojrzysz|spoglądasz|dostrzegasz|oglądasz|widać)\b", re.I)
POZA_WZROKIEM = re.compile(
    r"\b(słyszysz|słychać|usłyszysz|dźwięk\w*|szum\w*|szelest\w*|stuk\w*|puka\w*|dotyk\w*|ciężar\w*|ciąży"
    r"|oddech\w*|wydech\w*|wdech\w*|pod stopami|za plecami|pod plecami|oparci\w*|podłog\w*"
    r"|dło[nń]\w*|drż\w*|drga\w*)", re.I)
# Gogle nie dają chłodu, ciepła, zapachu ani wilgoci: słowo w scenie każe sprawdzić, czy to świat, czy obietnica dla skóry.
SKORA = re.compile(r"\b(chł[oó]d\w*|zimn\w*|ciepł\w*|gorąc\w*|zapach\w*|pachn\w*|wilgo\w*|mokr\w* (?:dłoni|twarz|skór)\w*)", re.I)
MORAL = re.compile(r"\b(być może|może warto|tak naprawdę|okazuje się|morał\w*|lekcj\w*|uczy nas|pamiętaj|warto)\b", re.I)
ZDANIE = re.compile(r"(?<=[.!?…])\s+")
RYTM_MIN = 3.0  # odchylenie długości zdań (w słowach); poniżej lektor brzmi jak metronom
TTS_MIN_ZNAKOW = 12  # krótszy albo jednowyrazowy kawałek synteza mowy potrafi dopowiedzieć własnym ciągiem dalszym


class Odmowa(Exception):
    pass


def rozloz(tekst):
    """-> lista części: {'tytul', 'rola': prog|scena|powrot|kulisy, 'akapity': [(nr_linii, tekst)]}."""
    czesci, biezaca, bufor, start = [], None, [], 0

    def zamknij():
        if bufor and biezaca is not None:
            biezaca["akapity"].append((start, " ".join(bufor)))
        bufor.clear()

    for nr, linia in enumerate(tekst.splitlines(), 1):
        s = linia.strip()
        if s.startswith("## "):
            zamknij()
            tytul = s[3:].strip()
            niski = tytul.lower()
            rola = ("prog" if re.match(r"pr[oó]g", niski) else "powrot" if "powr" in niski
                    else "kulisy" if "kulis" in niski else "scena")
            biezaca = {"tytul": tytul, "rola": rola, "akapity": []}
            czesci.append(biezaca)
        elif not s:
            zamknij()
        elif s.startswith("#"):
            continue  # tytuł całości (# …) nie jest częścią
        else:
            if biezaca is None:
                raise Odmowa(f"linia {nr}: tekst przed pierwszym nagłówkiem `## `")
            if not bufor:
                start = nr
            bufor.append(s)
    zamknij()
    if not czesci:
        raise Odmowa("brak nagłówków `## ` — podziel tekst na Próg, sceny, Powrót i Za kulisami")
    return czesci


def dyrektywa(nr, akapit):
    """-> ('cisza', s) | ('tempo', x) | None; Odmowa przy zapisie podobnym do dyrektywy, ale błędnym."""
    if not (akapit.startswith("[") and akapit.endswith("]")):
        return None
    for wzor, nazwa, (lo, hi) in ((CISZA, "cisza", CISZA_ZAKRES), (TEMPO, "tempo", TEMPO_ZAKRES)):
        m = wzor.match(akapit)
        if m:
            v = float(m.group(1).replace(",", "."))
            if not lo <= v <= hi:
                raise Odmowa(f"linia {nr}: {akapit} poza zakresem {lo}–{hi}")
            return nazwa, v
    raise Odmowa(f"linia {nr}: nieznana dyrektywa {akapit} (znane: [cisza 4 s], [tempo 0,9])")


def sprawdz(tekst):
    """-> (bledy, uwagi, wiersze_tabeli)."""
    czesci = rozloz(tekst)
    bledy, uwagi, tabela = [], [], []
    role = [c["rola"] for c in czesci]
    for rola, nazwa in (("prog", "Próg"), ("powrot", "Powrót"), ("kulisy", "Za kulisami")):
        if rola not in role:
            bledy.append(f"budowa: brak części „{nazwa}”")
    if role.count("scena") < 2:
        bledy.append(f"budowa: scen {role.count('scena')}, potrzebne co najmniej 2")

    for c in czesci:
        mowione, cisze, w_ramie, tempo = [], [], c["rola"] in ("scena", "powrot"), 1.0
        for nr, a in c["akapity"]:
            d = dyrektywa(nr, a)
            if d:
                if d[0] == "cisza":
                    cisze.append(d[1])
                else:
                    tempo = d[1]
                continue
            mowione.append((nr, a))
            if w_ramie:
                for m in WARSZTAT.finditer(a):
                    bledy.append(f"rama: „{m.group(0)}” w części „{c['tytul']}” (linia {nr}) — słowa warsztatu tylko na progu i za kulisami")
                for m in UCZUCIA.finditer(a):
                    uwagi.append(f"uczucie nazwane? „{m.group(0)}” w części „{c['tytul']}” (linia {nr})")
                for m in SKORA.finditer(a):
                    uwagi.append(f"skóra: „{m.group(0)}” w części „{c['tytul']}” (linia {nr}) — świat sceny czy obietnica, której gogle nie spełnią?")
            if c["rola"] != "kulisy" and re.search(r"\d|[()]", a):
                uwagi.append(f"lektor: cyfra albo nawias w części „{c['tytul']}” (linia {nr})")
            goly = re.sub(r"[\s.,;:!?…]+$", "", a)
            if c["rola"] != "kulisy" and (len(goly) < TTS_MIN_ZNAKOW or " " not in goly):
                uwagi.append(f"lektor: akapit „{a}” (linia {nr}) jest jednowyrazowy albo krótszy niż {TTS_MIN_ZNAKOW} znaków — synteza na takich dopowiada")
        calosc = " ".join(a for _, a in mowione)
        zdania = [len(z.split()) for z in ZDANIE.split(calosc) if z.strip()]
        rytm = statistics.pstdev(zdania) if len(zdania) > 1 else 0.0
        wzrok, poza = len(WZROK.findall(calosc)), len(POZA_WZROKIEM.findall(calosc))
        if tempo != 1.0:
            # Jedne nagrywarki niosą tempo do następnej dyrektywy, inne zaczynają każdą część od tempa 1:
            # bez zamknięcia ten sam tekst brzmiałby różnie.
            bledy.append(f"tempo: część „{c['tytul']}” kończy się w tempie {str(tempo).replace('.', ',')} — zamknij ją akapitem [tempo 1]")
        if c["rola"] == "scena":
            if not cisze:
                bledy.append(f"cisza: scena „{c['tytul']}” nie ma ani jednej dyrektywy [cisza N s]")
            if poza == 0:
                uwagi.append(f"zmysły: scena „{c['tytul']}” nie ma nic poza wzrokiem")
            if len(zdania) > 3 and rytm < RYTM_MIN:
                uwagi.append(f"rytm: scena „{c['tytul']}” ma zdania jednej długości (odchylenie {rytm:.1f} słowa, próg {RYTM_MIN})")
        if c["rola"] == "powrot" and mowione and MORAL.search(mowione[-1][1]):
            uwagi.append(f"koniec: ostatni akapit Powrotu brzmi jak wniosek (linia {mowione[-1][0]})")
        tabela.append((c["tytul"], c["rola"], len(calosc.split()), len(zdania), rytm, len(cisze), sum(cisze), wzrok, poza))
    return bledy, uwagi, tabela


def dla_lektora(tekst, zostaw_dyrektywy, bez_kulis=False):
    """-> (tekst do nagrania, liczba zdjętych dyrektyw). Nagłówki `## ` stają się zwykłymi akapitami."""
    wyj, zdjete = [], 0
    for c in rozloz(tekst):
        if bez_kulis and c["rola"] == "kulisy":
            continue
        wyj.append(c["tytul"].rstrip(".") + ".")
        for nr, a in c["akapity"]:
            if dyrektywa(nr, a):
                if zostaw_dyrektywy:
                    wyj.append(a)
                else:
                    zdjete += 1
                continue
            wyj.append(a)
    return "\n\n".join(wyj) + "\n", zdjete


def raport(bledy, uwagi, tabela):
    print(f"{'część':<28} {'rola':<7} {'słów':>5} {'zdań':>5} {'rytm':>5} {'cisz':>5} {'cisza s':>8} {'wzrok':>6} {'poza':>5}")
    for t, rola, slow, zdan, rytm, n, suma, wzrok, poza in tabela:
        print(f"{t[:28]:<28} {rola:<7} {slow:>5} {zdan:>5} {rytm:>5.1f} {n:>5} {suma:>8.1f} {wzrok:>6} {poza:>5}")
    print("rytm = odchylenie długości zdań w słowach · wzrok / poza = ile razy padają słowa patrzenia / słowa innych zmysłów (dotyk, ciężar, dźwięk, oddech)")
    for b in bledy:
        print("🔴 " + b)
    for u in uwagi:
        print("🟠 " + u)
    print(f"razem: 🔴 {len(bledy)} · 🟠 {len(uwagi)}")


ZLY = """## Wejście
Wyobraź sobie pokój. Zakładasz gogle i widzisz stół. Czujniki mierzą twój oddech.

Poczujesz spokój i chłód na twarzy. Widzisz lampę. Widzisz okno. Widzisz drzwi. Widzisz ścianę.

[tempo 0,9]

Czekasz.

## Koniec
Być może warto czasem usiąść.
"""

DOBRY = """## Próg
Usiądź na podłodze i załóż gogle. Tu obowiązuje jedna reguła: światło idzie za twoim wzrokiem.

## Latarnia
Deski pod dłońmi są nierówne. Za plecami słychać schody, które pracują, chociaż nikt po nich nie idzie.

[cisza 3 s]

A kiedy wydech się kończy, snop światła rusza w stronę morza i zatrzymuje się dokładnie tam, gdzie patrzysz.

## Schody
Jeden stopień skrzypi niżej niż poprzedni. Ciężar przenosi się z desek na twoje ramiona, zanim cokolwiek zdążysz zobaczyć.

[tempo 0,9]

Nie odwracaj się.

[cisza 5 s]

[tempo 1]

## Powrót
Lampa stoi tam, gdzie stała. Klucz zostaje w twojej dłoni.

## Za kulisami
Prawdziwa jest soczewka Fresnela z 1822 roku. Dopowiedziane są schody.
"""


def samokontrola():
    b, u, _ = sprawdz(ZLY)
    braki = [k for k in ("budowa: brak części „Próg”", "rama: „Wyobraź sobie”", "rama: „gogle”", "rama: „Czujniki”", "cisza: scena", "tempo: część „Wejście”")
             if not any(x.startswith(k) for x in b)]
    braki += [k for k in ("uczucie nazwane? „Poczujesz”", "skóra: „chłód”", "rytm: scena", "zmysły: scena „Koniec”", "lektor: akapit „Czekasz.”") if not any(x.startswith(k) for x in u)]
    if braki:
        raise Odmowa(f"samokontrola: zły wzorzec nie wywołał: {braki}")
    b, u, _ = sprawdz(DOBRY)
    if b or u:
        raise Odmowa(f"samokontrola: dobry wzorzec został zatrzymany: {b + u}")
    czysty, zdjete = dla_lektora(DOBRY, False)
    if zdjete != 4 or "[" in czysty:
        raise Odmowa(f"samokontrola: zdejmowanie dyrektyw ({zdjete} zamiast 4)")
    if dla_lektora(DOBRY, True)[0].count("[cisza") != 2:
        raise Odmowa("samokontrola: tor z dyrektywami zgubił ciszę")
    if "Fresnela" in dla_lektora(DOBRY, False, bez_kulis=True)[0] or "Fresnela" not in czysty:
        raise Odmowa("samokontrola: --bez-kulis nie zdejmuje samej części „Za kulisami”")
    try:
        main(["--tor", "panel", "x.txt"])
    except Odmowa:
        pass
    else:
        raise Odmowa("samokontrola: nieznana flaga przeszła bez odmowy")
    for zla in ("[cisza 90 s]", "[pauza 3 s]"):
        try:
            sprawdz(DOBRY.replace("[cisza 3 s]", zla))
        except Odmowa:
            continue
        raise Odmowa(f"samokontrola: {zla} przeszło bez odmowy")
    print("samokontrola: zły wzorzec zatrzymany (6 🔴, 5 🟠 sprawdzone), dobry przechodzi, dyrektywy zdejmowane i zostawiane")


def main(argv):
    if "--test" in argv:
        samokontrola()
        return 0
    nieznane = [a for a in argv if a.startswith("--") and a not in FLAGI]
    if nieznane:
        raise Odmowa(f"nieznana flaga {', '.join(nieznane)} (znane: {', '.join(sorted(FLAGI))})")
    pliki = [a for a in argv if not a.startswith("--")]
    if len(pliki) != 1:
        raise Odmowa("podaj dokładnie jeden plik z opowieścią (albo --test)")
    try:
        tekst = Path(pliki[0]).read_text(encoding="utf-8")
    except OSError as e:
        raise Odmowa(f"nie czytam {pliki[0]}: {e}") from e
    if "--dla-lektora" in argv:
        wynik, zdjete = dla_lektora(tekst, "--zostaw-dyrektywy" in argv, "--bez-kulis" in argv)
        sys.stdout.write(wynik)
        if zdjete:
            print(f"zdjęto {zdjete} dyrektyw, cisza została granicą akapitu; nagrywarce, która je rozumie, podaj --zostaw-dyrektywy", file=sys.stderr)
        return 0
    bledy, uwagi, tabela = sprawdz(tekst)
    raport(bledy, uwagi, tabela)
    return 1 if bledy else 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Odmowa as e:
        print(f"ODMAWIAM: {e}", file=sys.stderr)
        sys.exit(2)
