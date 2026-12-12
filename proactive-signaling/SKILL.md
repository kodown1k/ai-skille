---
name: proactive-signaling
description: Use when you notice during work — a repeatable procedure (skill candidate), context that should off-load to a subagent, a manual step that could be hooked/scripted/MCP-ified, missing tooling, or a surprising pattern worth saving in CLAUDE.md. Logs EVERY observation to a per-machine ideas journal via `~/.claude/bin/pomysl` (the human follows it with tail -f) and interrupts the session with a `💡 [TYPE] Observation / Proposal / Question` block ONLY when the idea is urgent — it changes the current task or loses value by waiting. Activate cross-project — an idea that lands nowhere is lost value.
metadata:
  opis-hash: 4580ed4f9347
---

# Proaktywne sygnalizowanie wartościowych obserwacji

## Zasada główna — dwa tory
Gdy w trakcie pracy zauważysz coś wartościowego, **zapisz to od razu do dziennika pomysłów**:

```bash
~/.claude/bin/pomysl TYP 'obserwacja' 'propozycja'
```

Człowiek czyta dziennik na żywo (`tail -f "$(~/.claude/bin/pomysl --sciezka)"`), a sesja zostaje czysta. Wpis w dzienniku nie jest milczeniem. Milczeniem jest pomysł, który nigdzie nie trafił.

**Sesję przerywasz tylko pomysłem PILNYM**, czyli takim, który spełnia co najmniej jeden z warunków:
1. **zmienia bieżące zadanie**: bez niego to, co właśnie robisz, nie zadziała albo nie dotrze tam, gdzie ma dotrzeć;
2. **traci wartość, jeśli czeka**: szkoda trwa (błąd leży na maszynach, na produkcji) albo okno się zamyka.

Pilny pomysł też idzie do dziennika (`pomysl --pilne …`), a dodatkowo zgłaszasz go w sesji blokiem 💡 i czekasz na decyzję. **W razie wątpliwości wybierz dziennik.**

Granica na przykładach z 2026-10-15:
- „Trzeci raz w sesji robię tę samą sekwencję ssh na flotę, to kandydat na skill” → **dziennik**: nic się nie pali, a decyzja może poczekać.
- „Repo konfiguracji nie ma rozsyłki, więc poprawka, którą właśnie wdrażam, nie dotrze na złom i ryzen” → **pilny**: zmienia bieżące zadanie, a błąd trwa na dwóch maszynach.

## Co kwalifikuje się jako "wartościowe"

**Priorytet wysoki — zapisuj zawsze:**
- **Pomysł na Skill** — powtarzalna procedura, którą właśnie wykonujesz/wykonałeś (3+ kroków, deterministyczna, wraca w różnych projektach)
- **Pomysł na agenta/subagenta** — wyspecjalizowana rola, która odciąży główny kontekst (review, research, refactor, testing)
- **Automatyzacja IT/AI** — zadanie, które aktualnie robimy ręcznie, a da się je zskryptować, scachować, zhookować lub przepiąć na pipeline
- **Wzorzec tooling/MCP** — luka w obecnym setupie (brakujący MCP server, hook, slash command, alias)

**Priorytet niższy — zapisuj tylko gdy mocno wartościowe:**
- Plane task (bug/TODO wykryty mimochodem, niezwiązany z bieżącym celem)
- Update do CLAUDE.md (nowa konwencja, gotcha, ścieżka)

## Triggery (kiedy "wpada do głowy")
Zapisz pomysł, gdy:
1. Robisz tę samą sekwencję czynności **drugi raz** w sesji → kandydat na Skill
2. Zauważasz, że trzymasz w kontekście dużo specjalistycznej wiedzy jednorazowej → kandydat na subagenta
3. Wykonujesz krok, który dałoby się zhookować (post-commit, pre-edit, on-save) → automatyzacja
4. Brakuje Ci narzędzia/danych, których nie masz pod ręką → kandydat na MCP/skrypt
5. Widzisz wzorzec "user zawsze prosi o X po Y" → kandydat na slash command lub alias
6. Coś w bieżącym repo zaskakuje cię na tyle, że warto to zapamiętać → CLAUDE.md
7. Pierwszy raz w sesji sięgasz po narzędzie albo procedurę, o której pamięć ma już **2+ notatki** z regułami (format pól, zaokrąglenia, pułapki) → kandydat na Skill. Nie czekaj na powtórkę w sesji: reguły rozsiane po pamięci to procedura powtarzana między sesjami, tylko niespisana w jednym miejscu (2026-10-20: 3 notatki o kodowniku, skill `kodownik` powstał dopiero na prośbę człowieka)

## Tor A — wpis w dzienniku (domyślny)
`pomysl` sam dopisuje datę, maszynę i repo. Obserwacja i propozycja mają po jednym zdaniu. TYP to jedno z: `Skill | Agent | Automation | MCP | CLAUDE.md | Plane`.
- **W sesji nic o tym nie piszesz.** Jednolinijkowe „📝 zapisano” z wyjścia narzędzia w zupełności wystarczy.
- Gdy `pomysl` odmówi (kod 2), popraw wywołanie. Nie dopisuj do pliku ręcznie przez `>>`, bo rozjedzie się format.
- **Jeden pomysł = jedno wywołanie.** Na maszynie z hookami CT skill `pomysly` i `~/.local/share/ct-hooks/hooks/pomysl.sh` to TEN SAM mechanizm co `~/.claude/bin/pomysl` (ten deleguje do CT). Wołaj tylko `~/.claude/bin/pomysl` — drugie wywołanie tego samego pomysłu daje podwójny wpis i podwójny event w CT.
- Treść obserwacji i propozycji podawaj w **pojedynczych cudzysłowach** (`'…'`): w podwójnych bash wykona `$(…)` i odwrotne apostrofy z treści pomysłu.
- Żadnych wartości sekretów w treści wpisu, bo dziennik to zwykły plik tekstowy.

## Tor B — przerwanie (tylko pilne)
Najpierw `pomysl --pilne TYP "…" "…"`, potem **krótki blok** w sesji:

```
💡 [TYP: Skill | Agent | Automation | MCP | CLAUDE.md | Plane]
Obserwacja: <1 zdanie — co zauważyłem i dlaczego to pilne>
Propozycja: <1 zdanie — co konkretnie zrobić>
Pytanie: <jedno pytanie zamknięte: tak/nie/odłożyć>
```

Po pytaniu **czekaj na odpowiedź**. Nie kontynuuj pierwotnego zadania, dopóki user nie zdecyduje (chyba że odpowie „kontynuuj, zapisz na potem”).

## Reguły higieny
- **Jedna obserwacja na wpis i na blok.** Nigdy nie łącz dwóch.
- **Maks. 1 przerwanie na ~10 minut pracy.** Kolejne pilne pomysły zapisz z `--pilne` i zgłoś je razem po zakończeniu bieżącego zadania. Dziennik nie ma limitu.
- **Nie zapisuj banałów.** Jeśli nie umiesz w jednym zdaniu uzasadnić wartości, pomiń.
- **Nie powtarzaj.** Pomysł odrzucony w tej sesji nie wraca ani do bloku, ani do dziennika.
- **Konkret > ogólnik.** „Skill do generowania changeloga z git log” zamiast „może warto coś zautomatyzować”.
- **Akcja > opis.** Propozycja musi mieć jasny pierwszy krok, a nie „warto by się zastanowić”.

## Przykłady

Tor A (dziennik):
```bash
~/.claude/bin/pomysl Skill 'Drugi raz w tej sesji parsuję output kubectl get pods i filtruję po statusie.' 'Skill k8s-pod-triage: input namespace, output tabela problematycznych podów + sugerowane akcje.'
```

Tor B (pilny):
```
💡 [Automation]
Obserwacja: Repo konfiguracji nie ma automatycznego pulla — poprawka orphan-procs, którą właśnie wdrażam, leży na złomie i ryzenie 3 commity w tyle.
Propozycja: cron co 15 min z `git pull --ff-only` w ~/.claude, odmawiający przy lokalnych zmianach.
Pytanie: Robimy teraz, czy zapisać na potem?
```

## Anty-przykłady (nie rób tak)
- ❌ Blok 💡 w sesji dla pomysłu niepilnego (to należy do dziennika)
- ❌ „Zauważyłem, że X. Idę dalej z zadaniem.” bez wpisu w dzienniku (to jest milczenie)
- ❌ „Może warto by zrobić jakiś skill do tego?” (za ogólne, brak akcji)
- ❌ Trzy obserwacje w jednym wpisie albo bloku (bombardowanie)
- ❌ Komentarz w sesji o tym, co właśnie zapisałeś do dziennika (zaśmieca sesję, a o to chodziło)

## Gdy `~/.claude/bin/pomysl` nie istnieje
Pomocnik jedzie z repo konfiguracji `perun/claude-config`. Na maszynie bez niego dopisz wpis ręcznie, w tym samym kształcie, do `~/.local/state/pomysly/pomysly.md`. Cały wpis zapisz jednym poleceniem, żeby równoległe sesje się nie przeplatały:

```
## RRRR-MM-DD GG:MM · <hostname -s> · <repo albo katalog, ~/…> · [TYP]
Obserwacja: …
Propozycja: …
```

## Powiązany workflow: Plane tasks

Gdy obserwacja jest typu "future enhancement / workaround → native feature / bug-z-mitygacją" — zamiast `💡 [CLAUDE.md]` rozważ stworzenie Plane taska (patrz sekcja "Inicjatywa: tworzenie Plane tasków" w `~/.claude/CLAUDE.md`). Notki w CLAUDE.md się kurzą, taski mają lifecycle.
