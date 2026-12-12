# Tryb wielkoformatowy — avatar / znak / OG-image

Referencja do **§12 SKILL.md**. Ładuj, gdy glif ma wyjść poza ekosystem CSS:
avatar profilu, avatar projektu/grupy, obrazek OG, favicon.

---

## 1. Dlaczego to osobny tryb

Ikona UI żyje inline w DOM: dziedziczy `color`, siedzi w prostokątnym kontenerze,
konsument nadaje jej tło. Znak wielkoformatowy nie ma żadnej z tych rzeczy —
jest **binarką wgraną do cudzego systemu**, który:

- rozwiąże `currentColor` do czerni (brak przodka z `color`),
- podłoży własne tło zależne od motywu widza, jeśli plik ma alfę,
- **obetnie plik własnym kadrem**, którego kształtu nie kontrolujesz,
- odrzuci SVG i wymusi raster,
- nałoży na wynik własne plakietki (status obecności, licznik).

Dlatego część reguł §2 przestaje obowiązywać — ale każda ma **jawny zamiennik**,
nie zawieszenie. Tabela zamienników jest w §12.2 SKILL.md; tu jest reszta mechaniki.

---

## 2. Promieniowa strefa bezpieczna — najważniejsza liczba tego trybu

**Keyline z §2.1.2 (kwadrat 2,2 → 22,22) NIE wystarcza dla kadru kołowego.**

Dowód, jednolinijkowy: kadr kołowy to okrąg wpisany w płytę, czyli promień **12**
na siatce 24. Róg keyline'u leży w odległości √(10² + 10²) = **14,14** od środka.
Czyli 2,14 j. **za** krawędzią kadru. Glif w pełni zgodny z keyline może stracić
narożne elementy i żadna kontrola z §3.3 tego nie wyłapie.

**Zamiennik — keyline promieniowy. Regułą jest postać PIKSELOWA:**

```
promień_masy_px  <=  0,417 x szerokość_płyty_px
   płyta 512 px -> limit 213 px        płyta 1024 px -> limit 427 px

gdzie promień_masy_px = max po elementach z
   ( hypot(cx-12, cy-12) + r + stroke_width/2 ) x szerokość_płyty_px x f / 24
```

`0,417` to `10/24`: promień 10 zamiast 12, bo 2 j. to ten sam oddech, jaki keyline
daje z boków. `f` to część płyty zajęta przez glif (§4.2).

⚠️ **Sprawdzaj w pikselach, nie w jednostkach siatki** — i to jest reguła, nie
preferencja. Istnieją **dwa** układy odniesienia: siatka glifu (0–24 w `<g>`)
i siatka płyty. Limit 10 obowiązuje w drugim. Na siatce glifu ten sam znak ma
promień `10/f` — przy `f = 0,82` to **12,2 j. i nadal jest poprawnie**. Liczba
z siatki glifu porównana z limitem 10 daje **fałszywy alarm** (zmierzone:
niezależny audyt orzekł „narusza 11,28 > 10" dla znaku, który miał 9,25 na płycie,
czyli 197 z 213 px). W pikselach nie ma czego pomylić — jest jedna liczba i jeden
limit. Ostrzeżenie prozą tego nie zatrzymało, więc mierz `promień_masy_px`.

⚠️ **Keyline promieniowy NIE dotyczy mastera 24×24 (plik 1 z §4.1).** Master jest
ikoną: brak płyty, brak kadru, kontener prostokątny → obowiązuje go keyline
kwadratowy §2.1.2 i nic więcej. Master z promieniem masy 11,9 j. jest w porządku;
zmierzenie go regułą promieniową to pomyłka kategorii, nie znalezisko.

---

## 3. Kształt kadru — ustal, nie zakładaj

Kadr **zależy od typu obiektu, nie od platformy**. Ta sama instancja GitLaba tnie
avatar użytkownika w okrąg, a avatar projektu/grupy w zaokrąglony kwadrat.

**Reguła jednokierunkowa:** treść bezpieczna w okręgu przeżyje każdy inny kadr
(zaokrąglony kwadrat, kwadrat, heksagon). Odwrotnie nie działa. Więc gdy nie
wiesz albo znak ma iść na kilka platform — **projektuj circle-safe** i nie pytaj.

Gdy chcesz wiedzieć dokładnie, dwie drogi nieinwazyjne:

1. **Klasa CSS z żywej strony** — najtaniej, nic nie mutuje:
   ```bash
   curl -sS -H "PRIVATE-TOKEN: $TOKEN" "https://<host>/<user>" -o /tmp/p.html
   grep -oE '<img[^>]*avatar[^>]*>' /tmp/p.html | head -3
   CSS=$(grep -oE '/assets/application-[a-f0-9]+\.css' /tmp/p.html | head -1)
   curl -sS "https://<host>$CSS" | grep -oE '\.[a-z-]*avatar[a-z0-9_ ,.:>-]*\{[^}]*border-radius:[^;}]*'
   ```
   Szukasz `border-radius: 50%` / `…-full` (okrąg) vs konkretnej wartości (kwadrat).
   Ta metoda daje też **realne rozmiary wyświetlania** — patrz §5. Klasę na samym
   `<img>` warto złapać osobno: to ona rozstrzyga wariant dla *tego* typu obiektu,
   a nazwy zmiennych w CSS dowodzą tylko, że mechanizm istnieje.

2. **Źródło upstream**, gdy produkt jest open-source:
   ```bash
   gh api repos/mattermost/mattermost/contents/<ścieżka>/avatar.scss \
     --jq '.content' | base64 -d | grep -A2 border-radius
   ```

⚠️ **Strona edycji profilu jest niedostępna PAT-em** (zmierzone: `/-/user_settings/profile`
i `/-/profile` → **HTTP 302**). PAT autentykuje API, nie sesję webową, więc atrybutu
`accept` inputa pliku ani podpowiedzi o limicie wagi **tą drogą nie przeczytasz**.
Formaty i limit zostają do §6.

---

## 4. Kontrakt wynikowy — cztery pliki

§12.1 SKILL.md wymienia je jako obowiązkowe. Tu jest, co ma być w środku.

### 4.1. `<nazwa>.svg` — master na siatce 24

Pełna zgodność z §2 i §3: `viewBox="0 0 24 24"`, `currentColor`, `fill="none"`,
stroke 1.5, jeden character mark, **plus** keyline promieniowy z §2 tego pliku.
To on jest znakiem. Bez niego znaku nie da się później użyć jako ikony ani
przeskalować — trzeba go przeprojektować.

**Nie pomijaj tego pliku, nawet gdy zamówiono „tylko avatar".** Pominięcie jest
najczęstszą awarią tego trybu: powstaje jednorazowy PNG bez wektorowego rodowodu.

### 4.2. `<nazwa>-plate.svg` — eksport z płytą

Ten sam glif, opakowany, nie przerysowany:

```xml
<g transform="translate(TX TY) scale(S)"> … glif w jednostkach 0–24 … </g>
```

gdzie `S = W·f/24`, `TX = TY = W(1-f)/2`, `f` = część płyty zajęta przez glif.
`f ≈ 0,82` jest dobrym startem: przy `f = 0,72` glif gubi się w 16–24 px,
przy `f > 0,9` traci oddech w kadrze kołowym. **Sprawdź `f` renderem, nie rachunkiem.**

⚠️ **Korektę optyczną (§2.1.4) wnoś we współrzędne węzłów, nie w `translate`.**
Jeśli musi jednak trafić do transformacji, trzymaj **osobne `TX` i `TY`** —
zapis `translate(T T)` z jedną zmienną przesuwa po skosie, więc „przesunięcie
w lewo" bez pytania podnosi glif do góry. Awaria jest cicha: kompozycja wygląda
po prostu „trochę nie tak" i szuka się jej w geometrii, nie w transformacji.

Płyta: **pełnospadowa, kryjąca, bez własnych zaokrągleń**. Bez alfy — inaczej
platforma podłoży tło zależne od motywu widza. Bez własnego `border-radius` —
inaczej dostaniesz podwójne, niedopasowane obcięcie w rogach.

### 4.3. `<nazwa>-<N>.png` — raster do wgrania

Rozmiar z wymagań platformy (§5, §6), nie z nawyku. Rasteryzacja:

```bash
google-chrome --headless --disable-gpu --no-sandbox --hide-scrollbars \
  --force-device-scale-factor=1 --window-size=512,512 \
  --screenshot=out.png "file://$PWD/mark-plate.svg"
```

Chrome, nie `convert` — ImageMagick bez delegata librsvg renderuje SVG własnym,
ubogim MSVG i gubi gradienty. `--force-device-scale-factor=N` mnoży wynik, więc
2048 px robisz przez `--force-device-scale-factor=4` przy `--window-size=512,512`.

PNG, nie JPEG: płaskie kolory i ostre krawędzie, JPEG dodaje ringing na obrysach
i banding na gradiencie płyty. GIF odpada — paleta 256 zbanderuje gradient.

### 4.4. `podglad-rozmiary.png` — arkusz weryfikacyjny

Dowód, nie deklaracja. Przepis w §5.

**Katalog oddawany userowi zawiera dokładnie te cztery pliki** (plus generator
z §8, jeśli powstał). Renderowane warianty porównawcze, pobrane arkusze CSS
i inne materiały dowodowe trzymaj w katalogu scratchpad sesji — nie w podkatalogu
katalogu docelowego. Odbiorca ma dostać komplet do użycia, nie ścieżkę dowodową.

---

## 5. Weryfikacja w realnych rozmiarach

**Renderuj w rozmiarach, których platforma FAKTYCZNIE używa**, nie w wymyślonych.
Wyciągniesz je z tego samego arkusza CSS, co kształt kadru (§3.1) — klasy
rozmiarowe niosą je jawnie.

Zmierzone 2026-09-10:

| Platforma | tokeny rozmiaru | źródło |
|---|---|---|
| GitLab 19.3 | `gl-avatar-s{16,24,32,48,64,96}` = 16/24/32/48/64/96 px | arkusz `application-*.css` z instancji |
| Mattermost | `Avatar-{xxs,xs,sm,md,lg,xl,xxl}` = 16/20/24/32/36/50/128 px | `avatar.scss` z repo upstream |
| Slack | ~36 px w liście wiadomości | help center |

**Najmniejszy realny rozmiar to 16 px, nie 24.** Poprzeczka przy 16 px to
*odróżnialność* (czy poznasz swój avatar w liście), nie czytelność glifu.

Przepis na arkusz — maska kadru, potem downsample, potem obejrzyj:

```bash
# maska kołowa w rozdzielczości mastera
convert -size 512x512 xc:none -fill white -draw "circle 255.5,255.5 255.5,0" mask.png
convert avatar-512.png mask.png -alpha Off -compose CopyOpacity -composite circ.png

# rząd na jednym tle: duży + realne tokeny platformy
convert -size 470x250 xc:"#1f1e24" \
  \( circ.png -resize 200x200 \) -geometry +18+22 -composite \
  \( circ.png -resize 96x96  \) -geometry +240+74 -composite \
  \( circ.png -resize 48x48  \) -geometry +352+98 -composite \
  \( circ.png -resize 24x24  \) -geometry +414+110 -composite \
  row-dark.png
# powtórz z xc:"#ffffff" i złóż: convert row-dark.png row-light.png -append arkusz.png
```

Potem **obejrzyj arkusz** (`Read` na PNG). Mentalna symulacja z §3.3.8 jest za słaba
dla tego trybu — wartości, których nie da się wyliczyć (korekta optyczna, promienie
węzłów, `f`), rozstrzyga dopiero render wariantów **parami**.

Obowiązkowo oba tła: znak jedzie na ciemne UI listy i na jasną kartę profilu.

---

## 6. Ograniczenia formatu i wagi — sprawdzone, nie zapamiętane

Zmierzone 2026-09-10 (GitLab 19.3.1 CE), cytaty z API:

| Co | Wynik |
|---|---|
| SVG jako avatar | **odrzucony**, HTTP 400: `Avatar file format is not supported. Please try one of the following supported formats: image/png, image/jpeg, image/gif, image/bmp, image/tiff, image/vnd.microsoft.icon, image/webp` |
| Waga pliku | **200 KiB**, HTTP 400: `Avatar is too big (should be at most 200 KiB)` |
| Skalowanie | serwer sam podaje warianty (`?width=192` w `srcset`) — upload 512 px wystarcza |

Deklarowane przez inne platformy (nie mierzone na instancji): Slack — min 512,
zalecane 1024, JPEG/PNG/GIF; Mattermost — min 128, BMP/JPG/JPEG/PNG, waga
z `config.json` serwera.

**Próbny upload jest bezpiecznym testem**, bo walidacja odrzuca plik *przed*
podmianą — profil zostaje nietknięty. Wzorzec z kontrolą:

```bash
GOOD=$(md5sum < avatar-512.png)
curl -sS -w '\nHTTP:%{http_code}\n' -X PUT -H "PRIVATE-TOKEN: $TOKEN" \
  -F "avatar=@zly-plik.png;type=image/png" "$API/user/avatar"
# kontrola, że nic się nie zmieniło:
URL=$(curl -s -H "PRIVATE-TOKEN: $TOKEN" "$API/user" | jq -r .avatar_url)
curl -sS -H "PRIVATE-TOKEN: $TOKEN" "$URL" -o /tmp/k.png
[ "$(md5sum < /tmp/k.png)" = "$GOOD" ] && echo "profil nietknięty"
```

To **jedyna** droga do tych dwóch liczb (§3 zamyka wariant przez stronę webową).
Więc gdy zadanie zabrania wywołań mutujących, formatów i limitu **nie zmierzysz** —
zacytuj wcześniejszy pomiar z tego samego hosta i **oznacz jako nieweryfikowany
w tej sesji**. To poprawne zachowanie, nie brak staranności.

⚠️ **200 KiB ogranicza złożoność grafiki, nie tylko wymiar.** Płaski glif
z gradientem w 512 px zajmuje ~117 KB, czyli 57% limitu. Fotografia albo szum
się nie zmieszczą i trzeba zejść z rozmiarem — o czym lepiej wiedzieć przed
projektowaniem, nie po.

---

## 7. Plakietki platformy — nie zajmuj prawego dolnego narożnika

Platformy doklejają do avatara własne wskaźniki: Mattermost kropkę statusu
obecności, inne systemy licznik lub znaczek weryfikacji. Prawie zawsze w **prawym
dolnym** narożniku, w kółku o średnicy ~1/3 avatara.

Konsekwencja projektowa: character mark ani żaden element nośny nie może tam
siedzieć — zlewa się z plakietką i znak przestaje być rozpoznawalny dokładnie
w tych miejscach UI, gdzie avatar jest najmniejszy. Kompozycja zbiegająca
do środka albo do prawej krawędzi w połowie wysokości jest bezpieczna.

---

## 8. Zapis decyzji — generator, nie plik SVG

Trzy decyzje tego trybu nie mają uzasadnienia wyprowadzalnego z reguł
(korekta optyczna, promienie węzłów, `f`). Jeśli zostaną tylko jako liczby
w SVG, następna sesja zacznie od zera albo zepsuje je „drobnym porządkiem".

Dlatego znak generuj **skryptem, który liczy geometrię i sam audytuje wynik**,
a wybraną wartość zapisuj razem z odrzuconą alternatywą:

```python
# Wypełnienie płyty. 0.82, nie 0.72: kadr jest OKRĄGŁY, więc zapas na narożniki
# kwadratu był marnowany, a glif gubił się w 24 px. Porównane w 24/48/200 px.
FILL_DEFAULT = 0.82
```

Skrypt niech drukuje audyt (keyline kwadratowy i promieniowy per element,
najkrótsza widoczna krawędź, margines do kadru) i **przerywa assertem**, gdy
master 24×24 wyjdzie za keyline. Wtedy późniejsza zmiana promieni nie może po
cichu złamać wariantu ikonowego.

Audyt niech drukuje **wartość i limit obok siebie** („197 px / limit 213 px"),
nie samą wartość ani sam margines. Liczba bez limitu wymaga od czytelnika
pamiętania progu, a to jest dokładnie ten moment, w którym myli się układ
odniesienia (§2).

Dwie metryki, o których łatwo zapomnieć — obie łapią awarie **ciche**, widoczne
dopiero na renderze:

1. **Najkrótsza widoczna krawędź.** Powiększanie węzłów poprawia czytelność
   pierścieni, ale zjada krawędzie od obu końców — bez tej metryki kolejny
   „drobny" bump promienia zamienia sieć w korale bez sznurka.
2. **Najmniejszy odstęp między KAŻDĄ parą węzłów**, nie tylko połączonymi
   krawędzią. Kontrola po samych krawędziach grafu przepuszcza nakładanie się
   węzłów niepołączonych: zmierzony przypadek miał najkrótszą krawędź 1,01 j.
   (audyt: OK) przy odstępie **−0,37 j.** między trzema węzłami wejściowymi,
   które na renderze zlały się w „ósemki". Pary do sprawdzenia jest `n(n-1)/2`,
   czyli dla sześciu węzłów piętnaście — koszt żaden, luka realna.

```python
def min_gap_all(N, pad=SW/2):
    """Najmniejszy odstep miedzy obrysami DOWOLNEJ pary wezlow (nie tylko
    polaczonych). Ujemny = nakladaja sie."""
    ks = list(N)
    return min(
        math.hypot(N[b][0]-N[a][0], N[b][1]-N[a][1])
        - (N[a][2]+pad) - (N[b][2]+pad)
        for i, a in enumerate(ks) for b in ks[i+1:]
    )
```

Wartość już raz rozstrzygniętą w innym znaku (§9) wolno przejąć zamiast powtarzać
eksperyment — po to jest zapis decyzji. Powiedz tylko wprost, że jest przejęta.

---

## 9. Worked example

`~/Pictures/avatar-neural/` — avatar `neural-graph` dla profilu
(2026-09-10). Komplet czterech plików, generator z audytem, arkusz weryfikacyjny.

Rozstrzygnięte tam parami renderów: korekta optyczna (0,0 / 0,8 / 1,6 → 0,8),
promienie węzłów (1,6/2,0 vs 1,9/2,3 → większe), wypełnienie płyty (0,72 vs 0,82 → 0,82).

Czwartą decyzję — rozstaw hubów — wymusił **audyt, nie oko**: przy odległości 6 j.
zewnętrzne krawędzie obrysów dwóch NIEpołączonych węzłów nachodziły na siebie
o 0,10 j., czyli 1,7 px na płycie 512. Stykające się pierścienie kłamały o topologii
(graf mówi „brak krawędzi", obraz mówi „połączone") i zlewały się w 16–24 px.
Cztery kolejne oglądania renderu tego nie wyłapały — złapało `min_gap_all()` z §8,
dopisane po tym, jak niezależny test trafił na tę samą klasę błędu.
