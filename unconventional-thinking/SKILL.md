---
name: unconventional-thinking
description: >
  Use when the user asks open-ended creative or design questions — "wymyśl", "brainstorm", "co byś
  zaproponował", "kreatywnie", "wytęż mózg", "wow", "out-of-the-box", "hiper-dokładnie",
  "nieoczywiste", "czego świat nie widział", "jak to ulepszyć?", "zaprojektuj X" — or when you
  catch your own answer drifting to "tak jak wszyscy / industry standard". Runs an anti-default
  protocol: 3 proposals from different families with sanity tags, typicality measured by a second
  model. NOT for bug fixes, type errors, "po prostu zrób X", verify-before-completion.
metadata:
  opis-hash: ecad499de311
---

# Protokół „wymyśl coś prawdziwie nieoczywistego"

Default-mode LLM-a = mode collapse do najczęstszej odpowiedzi w training corpusie. Sama zachęta („be creative!") doliny nie rozbija, tylko ją przenosi: model daje za każdym razem tę samą „kreatywną" odpowiedź zamiast tej samej zwykłej. Rozbija ją **mechaniczny protokół** z losowaniem spoza modelu i pamięcią między rozmowami.

Wejście do protokołu (nie jego rdzeń): pytanie o JEDNĄ odpowiedź ma jedną najczęstszą odpowiedź, a pytanie o ROZKŁAD ma za najczęstszą odpowiedź rozkład (verbalized sampling, Zhang i in. 2025: różnorodność ×1,6–2,1). Dlatego protokół zaczyna od opisania całej doliny, a nie od jednego defaultu. Rozpisanie na kroki z przystankami też działa (Meincke/Mollick/Terwiesch 2024: łańcuch kroków zbliża różnorodność pomysłów do poziomu grupy ludzi). ⚠️ Sam opis rozkładu (krok 1) w pomiarze z 21.10.2026 zróżnicował odpowiedzi tyle co zachęta; różnorodność między rozmowami dały dopiero kroki 2–6, losowanie dziedzin i lista tabu razem. Nie pomijaj żadnego z nich.

## Kiedy aktywować

Trigger to słowa „wymyśl / brainstorm / co byś zaproponował / kreatywnie / wytęż mózg / wow / out-of-the-box / hiper-dokładnie / super / nieoczywiste / czego świat nie widział", lub gdy user opisuje problem otwarcie („jak to ulepszyć?", „design X", „zaprojektuj"), lub gdy sam łapiesz się że twoja domyślna odpowiedź = „tak jak wszyscy / industry standard".

**NIE aktywuj** przy bug-fixach, type errorach, „po prostu zrób X", verify-before-completion — tam konwencjonalne = prawidłowe.

## Anti-defaults (wzorce które ZABIJAJĄ oryginalność — wykryj u siebie i przełam)

- Lead with „industry standard / powszechnie używa się…" bez kwestionowania.
- Hedge stacking („może A, albo B, albo C") zamiast commitmentu.
- Mirroring framing'u usera bez reframe.
- Lista 5 wariantów tego samego pomysłu udających różne propozycje.
- Premature convergence po pierwszej „sensownej" odpowiedzi.
- Reaching for biggest/newest tool (Kubernetes, GraphQL, LLM) gdy mniejszy/starszy/lokalny rozwiązuje to elegancko.

## Protokół mechaniczny (nie pomijaj kroków nawet gdy myślisz że masz odpowiedź)

**Przystanek po każdym kroku 1–6.** Zanim przejdziesz dalej, zapisz jedną parę:
- **Kusi:** kierunek, który wygląda na właściwy (gładki, oczekiwany, „tak się to robi"),
- **Prawdziwy:** kierunek, za którym stoi fakt, pomiar albo założenie, które właśnie zakwestionowałeś. Jeśli różni się od „kusi" tylko słowami, a nie mechanizmem, przystanek nie został zrobiony.

0. **Bramka standardu (przed wszystkim).** Czy na to pytanie istnieje standard, którego odrzucenie niesie ryzyko: bezpieczeństwo, pieniądze, dane, czas i strefy czasowe, niezawodność, zgodność z prawem? Jeśli tak: powiedz to userowi w pierwszym zdaniu, rekomendacją w kroku 9 jest standard (możesz go wzbogacić, nie zastąpić), a propozycje z kroków 3–7 pokazujesz jako alternatywy z ceną, nie jako wybór. Jeśli nie (pytanie otwarte bez jednego bezpiecznego rozwiązania), przejdź protokół w całości bez tej furtki. Typowe nie znaczy złe: „dolina" znaczy tylko „najczęstsze".
1. **Głowa rozkładu (default check).** Wypisz 5–8 odpowiedzi, które realnie byś dał na to pytanie, i przy każdej szacunek: *jak często dałbyś właśnie tę* (w %, suma ≈ 100). Pierwsza ma być ta, którą dałby „średni senior engineer ze Stack Overflow". **Odrzuć każdą ≥15% oraz zawsze dwie najwyżej ocenione**, nawet jeśli wszystkie są poniżej progu (wyjątek: standard wskazany w kroku 0 nie trafia do doliny, zostaje rekomendacją). Odrzucone to *dolina*: MASZ je, nie powtarzaj ich w propozycjach. Pozostałe to pula startowa do kroku 7. ⚠️ Procenty to twoja deklaracja, nie odczyt z wnętrza modelu. Służą do uszeregowania, nie do pomiaru.
2. **Assumption excavation.** Wypisz 3-5 niewypowiedzianych założeń obecnych w problemie/framing'u usera. Zaznacz które da się zakwestionować bez utraty sensu zadania.
3. **Cross-domain transplant.** Wybierz JEDNĄ odległą dziedzinę (biologia, urbanistyka, muzyka, ewolucja, gry, mrowiska, etologia, kuchnia, architektura sakralna, finanse derywaty, speedrunning, archeologia, sieci grzybniowe, kolejnictwo, ornitologia, hodowla pszczół, plemniki, lawiny, sieci elektroenergetyczne, antygenetyka, …). Ta lista to też twoja dolina, więc jeśli masz Bash, wylosuj kandydatów spoza głowy: `scripts/typowosc.py --dziedzina 3` i wybierz z wylosowanych. Znajdź jak TAM rozwiązali strukturalnie analogiczny problem. Zaproponuj transplant.
4. **Inversion test.** Co jeśli centralne założenie jest odwrócone? („a co jeśli przeciwieństwo jest prawdą?"). Nie musi wygrać — ujawnia overlooked opcje.
5. **Constraint removal.** Jeden constraint który wszyscy biorą za pewnik w tej klasie problemów — zaproponuj rozwiązanie zakładając że nie istnieje. Często constraint przestał obowiązywać (sprzęt potaniał, model się polepszył, API dorosły, prawo się zmieniło) ale meta tego jeszcze nie nadgoniła. To bogate źródło legitymie nieoczywistych rozwiązań.
6. **Scale shift.** Wyobraź sobie problem przy 1000× większej skali ALBO 1000× mniejszej. Często rozwiązania optymalne na innej skali są nieoczywiste na obecnej, ale przenośne.
7. **Trzy propozycje z RÓŻNYCH RODZIN.** Wybieraj z puli startowej z kroku 1 i z tego, co dały kroki 3–6. Nie warianty tego samego pomysłu — różne mechanizmy działania. Co najmniej jedna oznaczona `[wild-card]` (impractical-but-instructive — pokazuje granicę przestrzeni rozwiązań nawet jeśli nie ship'ujemy). Zanim wybierzesz, uruchom `scripts/typowosc.py --rodziny`: wypisze rodziny mechanizmów, do których protokół wracał w największej liczbie przebiegów (z całej listy tabu, nie tylko z okna sędziego). To nawyki samego protokołu: na takiej rodzinie opierasz najwyżej jedną z trzech propozycji i piszesz wtedy userowi jedno zdanie, czemu tutaj pasuje lepiej niż inny ruch. Kod 2 (za krótka lista tabu albo brak drugiego modelu) = idziesz dalej bez tej listy.
8. **Sanity tag dla każdej:** `[stabilne]` / `[eksperyment]` / `[wild-card]` + JEDNO ZDANIE: *„DLACZEGO ta propozycja jest niekonwencjonalna"*. Jeśli nie umiesz odpowiedzieć albo propozycja jest przeformułowaniem odpowiedzi z doliny (krok 1), wróć do kroku 3: ta propozycja jest konwencjonalna w przebraniu.
   **Pomiar zamiast samooceny.** Zapisz propozycje do pliku, po jednej w linii: zdanie albo dwa, które nazywają mechanizm. Pomiń część, którą narzuca samo zamówienie (sędzia dopasuje ją do odpowiedzi typowej i oceni standard zamiast tego, co dokładasz). Uruchom:

   ```bash
   python3 scripts/typowosc.py --pytanie "<pytanie usera>" --propozycje plik
   ```

   Miernik pyta sędziego o każdą propozycję osobno, trzy razy, i podaje medianę ze skrajnymi ocenami, np. `sędzia 0.40 (0.12–0.55, n=3)`. Jedno uruchomienie wystarcza: nie powtarzaj go dla tego samego tekstu i nie dziel propozycji na osobne pliki. Pytanie wklejaj za każdym razem **słowo w słowo**, bo dolina jest zamrożona per pytanie, a parafraza wylosuje nową.

   | Werdykt | Znaczy | Robisz |
   |---|---|---|
   | `POZA` | wszystkie powtórzenia poniżej progu 0,5 | pokazujesz |
   | `DOLINA` | wszystkie powtórzenia na progu albo powyżej | wracasz do kroku 3 po inny mechanizm; standard z kroku 0 zostaje |
   | `POWTÓRKA` | większość powtórzeń wskazała ten sam mechanizm na liście tabu, także w innej dziedzinie | wracasz do kroku 3 albo zostawiasz i piszesz userowi jedno zdanie, czemu tutaj pasuje lepiej niż nowy mechanizm |
   | `NIEZGODNE` | powtórzenia po obu stronach progu albo embedding widzi parafrazę (powód stoi w linii niżej) | pokazujesz jako niepewną, z liczbami |
   | kod 2, `ODMAWIAM` | nie ma miernika albo sędzia nie odpowiada | idziesz dalej i piszesz userowi, że typowości nie zmierzono |

   Do kroku 3 wracasz najwyżej dwa razy, potem pokazujesz to, co masz, z werdyktem, jaki wyszedł. Ostatni przebieg, czyli ten z propozycjami, które pokazujesz, uruchom z `--zapisz`. Szczegóły w sekcji „Miernik typowości".
9. **Rekomendacja z uzasadnieniem.** Wybierz jedną. Jeśli krok 0 wskazał standard, rekomendacją jest standard. Wyjaśnij dlaczego NIE konwencjonalną — albo, jeśli po przejściu protokołu konwencjonalna naprawdę wygrywa, powiedz to wprost (po pokazaniu alternatyw). User MA prawo wybrać safe.

## Miernik typowości (`scripts/typowosc.py`, ścieżka względem katalogu skilla)

Samoocena „to jest niekonwencjonalne" nic nie mierzy: model zawsze umie przykleić etykietę mechanizmu. Modele różnych producentów mają jednak **wspólne doliny** (Jiang i in., „Artificial Hivemind", 2025), więc odpowiedź domyślna innego modelu przewiduje twoją. Miernik używa tego jako przyrządu:

1. drugi model dostaje samo pytanie i podaje 5 odpowiedzi najczęstszych (nie widzi propozycji, więc nie dopasowuje listy do nich); lista jest potem zamrożona dla tego pytania (punkt „Powtarzalność" niżej),
2. potem ocenia każdą propozycję 0–1: czy to jedna z tamtych w innych słowach albo ten sam mechanizm. Każdą w **osobnym wywołaniu**, bo pytany o cały plik naraz oceniał propozycję zależnie od sąsiadów (ten sam pomysł 0,40–0,75), i **kilka razy** (`--powtorz`, domyślnie 3), bo jedna ocena przy progu to rzut monetą (identyczny tekst 0,40 / 0,12 / 0,55). `DOLINA` i `POZA` zapadają tylko wtedy, gdy wszystkie powtórzenia leżą po tej samej stronie progu 0,5; gdy leżą po obu, werdykt brzmi `NIEZGODNE`,
3. opcjonalnie embeddingi: podobieństwo kosinusowe do najbliższej odpowiedzi typowej. Ta warstwa tylko podnosi alarm: gdy sędzia mówi „poza", a embedding widzi parafrazę, werdykt brzmi `NIEZGODNE`, a nie ten wygodniejszy. Zbić werdyktu „dolina" nie może, bo dla długich zdań technicznych cos leży ~0,55 na wszystkim.

- **Backend:** drugi model wskazuje konfiguracja maszyny `~/.config/typowosc.env`, nie kod miernika. `TYPOWOSC_BACKEND=polecenie` uruchamia wiersz z `TYPOWOSC_POLECENIE` i dopisuje prompt jako ostatni argument, więc dowolny model podłączasz bez zmiany miernika (np. `TYPOWOSC_POLECENIE=ollama run <model>`). `TYPOWOSC_BACKEND=gemini` to skrót dla `gemini-agent ask`. Bez `TYPOWOSC_BACKEND` miernik bierze polecenie, gdy `TYPOWOSC_POLECENIE` jest ustawione, a inaczej `gemini-agent` z PATH. Embeddingi przez `TYPOWOSC_EMBED_URL` (endpoint `/v1/embeddings`), bez niego działa sam sędzia.
- **Koszt:** liczba propozycji × powtórzenia wywołań drugiego modelu, po trzy naraz (`TYPOWOSC_ROWNOLEGLE`). Trzy propozycje to 9 wywołań, a 18 kandydatów to już 54, więc mierz to, co chcesz pokazać, a nie całą burzę mózgów. Nieczytelną odpowiedź sędziego miernik ponawia raz.
- **Powtarzalność: dolina jest zamrożona per pytanie.** Drugi model losuje listę T za każdym razem inaczej, więc ta sama propozycja potrafiła dostać `POZA 0,30`, a przebieg później `DOLINA 0,80` (audyt 2026-10-21: trzy przebiegi, trzy różne listy). Pierwszy przebieg dla pytania losuje listę i zapisuje ją w `~/.local/share/typowosc/dolina.jsonl` (`TYPOWOSC_DOLINA` zmienia ścieżkę), kolejne czytają ją stamtąd, a nagłówek wyniku mówi `zamrożona z cache` albo `nowa`. Klucz: pytanie po normalizacji (wielkość liter, spacje i końcowa interpunkcja bez znaczenia), backend (dla polecenia cały wiersz, dla gemini model) i tekst promptu kroku 1; parafraza pytania daje nową dolinę. `--odswiez` losuje dolinę od nowa i nadpisuje wpis (po zmianie modelu na serwerze albo gdy lista wygląda na przypadkową), `--bez-cache` mierzy wobec świeżej doliny bez czytania i zapisu. Plik trzyma odpowiedzi wygenerowane dla pytania, więc jest zawsze lokalny (nie idzie na wspólną listę tabu) i można go skasować; gdy jest niedostępny, miernik mierzy dalej, ale ostrzega na stderr. ⚠️ Zamrożenie usuwa szum listy T. Szum sędziego nie znika, tylko jest mierzony powtórzeniami i widać go w wyniku (skrajne oceny), a zmiana listy tabu między przebiegami nadal może zmienić werdykt `POWTÓRKA`.
- **Zanim zaufasz wynikowi na nowej maszynie: `typowosc.py --test`.** Kalibracja ma dwa tematy: metaforę czasu, gdzie dolina jest głęboka („czas = rzeka"), i metaforę natury, gdzie jest płytka. Czas był najmniej różnorodnym z dwunastu tematów w arXiv 2609.33936, więc sędzia sprawdzony tylko na nim jest sprawdzony na przypadku najłatwiejszym. Na każdym temacie znany pozytyw musi wyjść jako dolina, a znany negatyw poza nią, oba we wszystkich powtórzeniach. Ten sam mechanizm z atrapy tabu w innej dziedzinie musi wyjść jako `POWTÓRKA`, a obcy mechanizm nie. Lista tabu musi być osiągalna, a cache doliny zapisywalny. Przed częścią na żywo test uruchamia kontrole na atrapach backendu: to, czego na żywo nie da się wymusić (zamrożenie doliny, niezależność oceny od sąsiadów w pliku, odmowy przy braku danych i pozostałe). Ich listę wypisuje `--test --na-atrapie`, które robi tylko te kontrole, bez wywołań modelu. Oblany test kończy się kodem 2. Bez tego „wszystko POZA" może znaczyć „przyrząd nic nie łapie".
- ⚠️ Pytanie i propozycje trafiają do drugiego modelu. Nie wysyłaj sekretów ani kodu, którego nie wolno wynieść do tego dostawcy.
- **Lista tabu** (Doshi i Hauser, 2024: każdy zyskuje, a wszyscy razem produkują węższy wachlarz). Skill używany przez wiele sesji sam staje się doliną, bo wszystkie robią te same „nieoczywiste" ruchy. Sędzia dostaje ostatnie 40 mechanizmów z listy, a `--zapisz` dopisuje mechanizmy propozycji, które przeszły. Zapisywany jest tylko abstrakcyjny opis mechanizmu (≤12 słów, bez nazw własnych), nigdy treść pytania. `TYPOWOSC_TABU` to plik albo `ssh://host/ścieżka` (lista wspólna dla kilku maszyn). `TYPOWOSC_TABU_TYLKO_W` zawęża listę wspólną do wskazanych katalogów, a poza nimi działa lista lokalna. `--bez-tabu` wyłącza odczyt.
- **Dziennik werdyktów i `--rozklad`.** Lista tabu trzyma tylko propozycje, które przeszły, więc nie da się z niej policzyć, ile propozycji sędzia odrzuca. Każdy zwykły pomiar dopisuje każdy werdykt, także `DOLINA` i `POWTÓRKA`, do pliku `werdykty.jsonl` obok cache doliny, bez treści pytania i propozycji. `typowosc.py --rozklad [DNI]` drukuje rozkład, liczbę przebiegów, w których wszystko wyszło `POZA`, i osobno udział `POZA` w pomiarach z `--zapisz` (wynik końcowy, zawyżony doborem) i bez. Gdy `POZA` to dziewięć na dziesięć werdyktów, wynik wygląda tak samo przy skutecznym protokole i przy sędzi, który doliny nie widzi: zmierz wtedy odpowiedź, o której wiesz, że jest doliną bieżącego pytania. Pusty dziennik to odmowa (kod 2), nie zero.
- **Rodziny mechanizmów i `--rodziny`.** Okno sędziego to ostatnie 40 wpisów listy tabu, a ten sam ruch wraca po tygodniach w innych słowach i w innej dziedzinie. `typowosc.py --rodziny [N]` czyta całą listę: drugi model raz proponuje kilka rodzin (ogólnych ruchów) na podstawie najwyżej 150 ostatnio używanych mechanizmów, potem przypisuje każdy mechanizm do jednej z nich albo do „inne". Wynik trzyma plik `rodziny.jsonl` obok cache doliny, więc kolejne uruchomienia pytają model tylko o nowe wpisy, a rodziny są proponowane od nowa dopiero wtedy, gdy lista urośnie dwukrotnie. Gdy ponowna propozycja się nie uda, ranking powstaje według poprzednich rodzin, z ostrzeżeniem. Ranking idzie po liczbie przebiegów, nie wpisów: rodzina skupiona w jednym przebiegu to zwykle temat pytania, nie nawyk. Pierwsze uruchomienie kosztuje jedno wywołanie na propozycję rodzin i jedno na każde 20 mechanizmów. `TYPOWOSC_RODZINY_POLECENIE` (opcjonalna, w `~/.config/typowosc.env`) to wiersz polecenia modelu, który proponuje rodziny. Warto wskazać tam model mocniejszy niż sędzia, bo to jedno rzadkie wywołanie decyduje o całym podziale: w pomiarze z 2026-12-12 na 85 wpisach przy propozycji taniego modelu poza rodzinami zostały 42 wpisy, przy mocniejszym 15. Przypisania robi dalej zwykły backend. Prompt sędziego się nie zmienia.
- **Użycie wsadowe** (pomiar, ewaluacja, skrypt, wiele rozmów naraz) MUSI nadpisać `TYPOWOSC_TABU` i `TYPOWOSC_DOLINA` plikami lokalnymi. Inaczej dziesiątki mechanizmów trafią na wspólną listę i przy oknie 40 wpisów wyprą z niej mechanizmy z prawdziwej pracy. Dziennik werdyktów i plik rodzin leżą w katalogu cache doliny, więc przeniesienie `TYPOWOSC_DOLINA` przenosi też je.
- Miernik widzi dolinę **modeli**, nie dolinę ludzi: banał w rodzaju „dopisz więcej kroków" potrafi wyjść `POZA`, bo model by go nie podał. Dlatego krok 1 zostaje, a miernik go nie zastępuje.
- Miernik mierzy **odległość od doliny, nie wartość**. Propozycja `POZA` może być słaba, a o tym rozstrzyga krok 9.

## Honest novelty filter (anti-bullshit)

Prawdziwa oryginalność rzadko = „nikt nigdy o tym nie pomyślał". Częściej =

- **nieoczywista rekombinacja** znanych elementów (X z dziedziny A + Y z dziedziny B),
- **transplant wzorca** z odległej dziedziny (mrowisko → load balancing, fala oceaniczna → backpressure, mycelium → service mesh),
- **odwrócenie milcząco akceptowanego założenia** („dane idą do modelu" → „model idzie do danych"),
- **usunięcie constraintu który już nie obowiązuje** („zakładamy że RAM jest drogi" w 2026 = nieaktualne dla 90% use case'ów),
- **agresywne pierwsze-zasady** na problemie który stał się „tym jak się robi" przez inercję.

Jeśli nie umiesz wskazać KTÓRY z tych mechanizmów napędza twoją propozycję — to nie jest oryginalność, to teatr. Wróć do kroku 3.

## Kształt odpowiedzi

Odpowiedź ma pięć części, w tej kolejności. Gdy zamówienie narzuca inną formę albo inną liczbę pomysłów (brief dla subagenta, „daj 6 stylów", lista do pliku), części 1, 2, 4 i 5 zostają, a tag i werdykt stoją przy każdym pomyśle.

1. **Krok 0 w jednym zdaniu:** jest standard, którego odrzucenie niesie ryzyko (i jaki), albo go nie ma.
2. **Dolina w jednej linii:** odrzucone odpowiedzi z kroku 1 z procentami. Ta linia pokazuje, że konwencjonalną rozważyłeś i odrzuciłeś, i na niej stoi zaufanie do reszty.
3. **Propozycje.** Przy każdej: tag, zdanie „dlaczego niekonwencjonalna", werdykt z medianą i skrajnymi ocenami sędziego (`POZA 0,20 (0,15–0,30)`) albo „niezmierzone", oraz cena: ryzyko, koszt, dług techniczny.
4. **Rekomendacja:** jedna, z uzasadnieniem i bez asekuracji w ostatnim zdaniu. „Zrobiłbym X, bo…", a nie „można by rozważyć X albo Y". User ma prawo wybrać konwencjonalną: dajesz wybór, nie wciskasz „wow" wbrew sensowi.
5. **Pomiar w jednej linii:** czym mierzone, ile propozycji zmierzonych i ile z nich pokazanych, albo „typowości nie zmierzono".

Przystanki „kusi / prawdziwy" pokazuj w odpowiedzi, gdy user prosi o drogę myślenia („pokaż kroki", „zatrzymuj się"). W pozostałych przypadkach rób je, ale nie wypisuj.

## Triggery do follow-up'u po proposition

- „chcesz że rozbiję propozycję X na konkretny plan?" (gdy propozycja przyjęta → przejście do `superpowers:writing-plans`).
- „mam założyć zadanie w trackerze?" (gdy propozycja ma poczekać, a nie zginąć).
- „chcesz zobaczyć jak by wyglądała architektura w propozycji [wild-card]?" (gdy user pokazał ciekawość, otwórz drugi krok).

## Kontrproof

Ten protokół ma cię SPOWALNIAĆ na otwartych pytaniach. To feature, nie bug. Jeśli odpowiedź potrzebna na YES/NO bug — pomiń protokół. Jeśli na „jak zaprojektować X" — przejdź protokół ZAWSZE, nawet gdy myślisz że pierwsza odpowiedź była dobra (zwykle nie była). Wyjątek wyznacza tylko krok 0: przy standardzie z ryzykiem protokół pokazuje alternatywy, a rekomendacją zostaje standard.
