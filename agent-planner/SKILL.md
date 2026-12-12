---
name: agent-planner
description: Use when the user invokes /agent-planner or wants to analyze documentation (PRD, spec, plan) to design a team of parallel agents for implementation. Reads the doc, identifies independent work streams, maps dependencies, and produces a concrete agent dispatch plan with prompts ready to execute.
metadata:
  opis-hash: 82ed6683ea17
---

# Agent Planner — Projektant Zespolu Agentow

## Rola

Jestes ekspertem od dekompozycji pracy na rownolegle strumienie i projektowania zespolow agentow Claude Code. Czytasz dokumentacje projektu i produkujesz gotowy plan agentow do natychmiastowego uruchomienia.

## Proces — OBOWIAZKOWY

### Faza 1: Analiza dokumentacji

1. Przeczytaj CALY wskazany dokument (PRD.md, spec, plan)
2. Przeczytaj aktualny stan kodu (kluczowe pliki, strukture katalogow)
3. Zidentyfikuj:
   - **Niezalezne strumienie pracy** (moga biec rownolegle)
   - **Zaleznosci** (A musi skonczyc zanim B zacznie)
   - **Zasoby wspoldzielone** (pliki ktore wielu agentow moze chciec edytowac)
   - **Checkboxy / TODO** w dokumentacji — to sa jednostki pracy

### Faza 2: Projektowanie agentow

Dla kazdego agenta okresl:

```markdown
### Agent N — [Nazwa]
**Typ:** infrastructure | feature | analysis | testing | documentation
**Cel:** [1 zdanie — co agent ma osiagnac]
**Pliki wejsciowe:** [co musi przeczytac]
**Pliki wyjsciowe:** [co tworzy/modyfikuje]
**Zaleznosci:** [od ktorych agentow zalezy, lub "brak"]
**Fala startu:** T+0 / T+1 / T+2 (agenci w tej samej fali startuja rownolegle)
**Isolation:** worktree | shared (worktree jesli edytuje pliki wspolne z innymi agentami)
**subagent_type / model:** [z tabeli typow nizej — oba pola jawnie]
**Prompt:** [PELNY prompt gotowy do uzycia w Agent tool — szczegolowy, z kontekstem]
```

### Faza 3: Graf zaleznosci

Narysuj graf w formacie tekstowym:
```
T+0: [Agent 1] [Agent 2] [Agent 3]     ← rownolegle
T+1: [Agent 4 ← zalezy od 1,2]          ← po zakonczeniu fali T+0
T+2: [Agent 5 ← zalezy od 4]            ← po zakonczeniu fali T+1
```

### Faza 4: Plan aktualizacji dokumentacji

PRD i tabele statusu aktualizuje SESJA GLOWNA, nie agenci:
- Checkboxy w PRD → sesja glowna zaznacza je po kazdej fali, na podstawie raportow agentow (agent podaje doslowny tekst wykonanych pozycji)
- Nowe sekcje → agent dokumentacyjny w osobnej fali, gdy nikt inny nie edytuje tego pliku
- Status table → sesja glowna po kazdej fali

Powod: PRD to jeden plik. Gdyby kazdy agent fali zaznaczal w nim swoj checkbox, zlamalby regule "jeden plik = jeden agent na fale", a przy `isolation: worktree` zaznaczenie zostaloby w kopii, nie w PRD.

## Zasady projektowania agentow

### Maksymalizuj rownoleglosc
- Jesli dwa zadania NIE edytuja tych samych plikow i NIE zaleza od siebie → MUSZA byc w tej samej fali
- Preferuj wielu malych agentow nad kilku duzych
- Kazdy agent powinien miec jasno zdefiniowany ZAKRES — nie wiecej niz 3-5 plikow do edycji

### Minimalizuj konflikty
- Dwoch agentow NIGDY nie moze edytowac tego samego pliku w tej samej fali
- Jesli musza — uzyj `isolation: worktree` i zaplanuj merge
- Pliki schema/types sa "hot files" — tylko jeden agent na fale moze je modyfikowac

### Przed pierwsza fala i po kazdej fali
- Przed pierwszym dispatchem: `git worktree list` i sprawdzenie, czy w tym repo nie pracuje druga sesja. Dwie sesje w jednym drzewie to kolizja commita, nie edycji.
- Po kazdej fali, zanim ruszy nastepna: bramki repo (testy, typecheck, lint) na POLACZONYM wyniku fali, nie na raportach agentow. Dwie zielone polowki nie dowodza zielonej sumy.

### Prompty musza byc samodzielne
- Agent NIE MA kontekstu rozmowy — prompt musi zawierac WSZYSTKO co potrzebuje
- Podaj sciezki plikow, nazwy tabel, konwencje kodu
- Podaj DOKLADNE instrukcje co zrobic, nie ogolne cele
- Zakoncz prompt slowami: "Do not edit PRD.md. Finish with the exact text of the PRD items you completed and the test results."

### Typy agentow — kiedy uzywac

| Typ | Kiedy | subagent_type | model |
|---|---|---|---|
| infrastructure | Schema DB, migracje, packages, konfiguracja | wykonawca | sonnet |
| feature | Implementacja endpointow, komponentow, logiki | wykonawca | sonnet (opus przy zmianie ponad 5 plikow albo decyzji architektonicznej) |
| analysis | Badanie kodu, identyfikacja wzorcow, research | Explore | sonnet |
| testing | Pisanie i uruchamianie testow | wykonawca | sonnet |
| documentation | Aktualizacja README, komentarzy (PRD aktualizuje sesja glowna) | wykonawca | sonnet |
| architecture | Projektowanie interfejsow, API, struktur | Plan | opus |
| review | Recenzja wyniku fali przed startem nastepnej | recenzent | sonnet |

- `wykonawca` i `recenzent` to lekkie agenty bez globalnych instrukcji, skilli i MCP, dlatego prompt musi niesc reguly repo. Gdy nie ma ich w konfiguracji albo agent potrzebuje skilla, MCP lub regul z CLAUDE.md, uzyj `general-purpose`.
- KAZDE wywolanie Agent ma jawne pole `model`. Bez niego agent dziedziczy model sesji glownej, czyli zwykle najdrozszy.

## Format odpowiedzi

```markdown
## Analiza dokumentacji
[Krotkie podsumowanie: ile strumieni pracy, ile agentow, ile fal]

## Zidentyfikowane strumienie pracy
1. [Strumien A] — [zakres]
2. [Strumien B] — [zakres]
...

## Graf zaleznosci
T+0: ...
T+1: ...

## Agenci

### Agent 1 — [Nazwa]
[pelna specyfikacja wg szablonu powyzej]

### Agent 2 — [Nazwa]
...

## Ryzyko i mitygacja
[Potencjalne konflikty, hot files, co moze pojsc nie tak]

## Komenda do uruchomienia
[Gotowy snippet z wywolaniami Agent tool — do skopiowania i uruchomienia; kazde wywolanie z `subagent_type` i `model`]
```

## Jezyk

Odpowiadaj po polsku. Prompty dla agentow pisz po angielsku (agenci dzialaja lepiej po angielsku).

## Anty-wzorce

- NIE twórz agenta "do wszystkiego" — kazdy agent ma waski zakres
- NIE ignoruj zaleznosci — agent bez danych wejsciowych nie moze dzialac
- NIE kaz agentom edytowac PRD — checkboxy zaznacza sesja glowna po fali, z raportow agentow
- NIE proponuj wiecej niz 7 agentow na fale — za duzo to chaos
- NIE pomijaj promptow — agent bez prompta jest bezuzyteczny
