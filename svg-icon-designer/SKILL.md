---
name: svg-icon-designer
description: >-
  Use when designing, generating, refining, or expanding an SVG icon or icon set, or a single-concept mark at large format — avatar (profile, project, team), logo mark, OG image, favicon. Triggers: "ikona", "ikonka", "icon", "iconset", "SVG icon", "avatar", "awatar", "znak graficzny", "OG image", "favicon", an icon or mark for a specific concept, extending an icon family, turning a feature into a visual symbol. A mark uploaded as a binary or cropped by a platform follows §12. Not for illustrations, wordmarks or logos with text, complex scenes, or photo editing.
metadata:
  opis-hash: fd970e0d6b9e
---

# SVG Icon Designer — Łukasz Style System

## 1. PURPOSE

Generate **flat / minimal-line SVG icons** with a recognizable, unique character — readable at 16–24 px, scalable to 48 px+. Output is **always a single self-contained `.svg` file** per icon, plus optional preview HTML when generating sets.

This is a **design discipline skill**, not a code-generation skill. The agent MUST think about silhouette, balance, and metaphor before writing path data.

---

## 2. CORE STYLE RULES (NON-NEGOTIABLE)

These constants define "the Łukasz style". Do NOT deviate without explicit user override.

### 2.1. Canvas & Grid

1. **viewBox**: `0 0 24 24` — always. This is the design grid.
2. **Padding (keyline area)**: 2 px on every side. All visual mass MUST sit inside `2,2 → 22,22`. Treat `0–2` and `22–24` as no-go zones except for intentional bleeding accents.
3. **Pixel snapping**: Anchor points land on integer or `.5` coordinates. Half-pixel values are allowed ONLY to compensate for stroke-width alignment (e.g., a 1.5 px stroke on a horizontal line at `y=12` renders crisp; `y=12.5` would blur).
4. **Optical centering**: Geometric center ≠ optical center. Triangles, arrows, and asymmetric shapes are nudged 0.5–1 px toward their visual mass.

### 2.2. Stroke

1. **stroke-width**: `1.5` (default). Never use `1` (too thin at 24 px) or `2` (too heavy, loses character).
2. **stroke-linecap**: `round` — always.
3. **stroke-linejoin**: `round` — always.
4. **fill**: `none` on stroked shapes. Solid fills are allowed ONLY for character accents (see 2.5).
5. **stroke**: `currentColor` — always. Never hardcode hex. The icon inherits color from CSS context.

### 2.3. Geometry vocabulary

The style is built from a **restricted geometric alphabet**. Stick to it:

1. **Corners**: rounded with `r=2` for outer shapes (containers), `r=1` for small inner shapes. Sharp corners only when semantically required (arrowheads, certain technical icons).
2. **Angles**: prefer 0°, 45°, 90°. Free angles only when the metaphor demands it (e.g., guitar neck, sound wave).
3. **Circles**: use `<circle>` for true circles. Don't approximate with `<path>` unless part of a compound shape.
4. **Lines**: prefer straight horizontals/verticals/45° diagonals over arbitrary slopes.

### 2.4. The "Character Mark" rule (signature element)

This is what makes the style **unique** rather than generic Lucide/Feather clone.

**EVERY icon MUST contain exactly ONE of the following character marks:**

1. **Accent dot** — a small filled `<circle r="1">` placed at a semantically meaningful point (e.g., the "i" of an info icon, the tip of an arrow, the play head of a player). Filled with `currentColor`, no stroke.
2. **Cut-corner** — one corner of the main shape is replaced with a 45° chamfer (~2 px). Used sparingly, for "technical" icons (settings, code, database).
3. **Broken line** — one stroke segment has a deliberate 1 px gap, suggesting motion, signal, or connection. Used for icons related to networking, audio, transmission.

The character mark is the **signature** of the system. An icon without one is rejected and regenerated.

### 2.5. Fill accents

If solid fill is used, it MUST be:
1. Confined to a single small region (the character mark, OR a status indicator).
2. Maximum 8% of the icon's visual area.
3. `fill="currentColor"`, `stroke="none"` on that element.

---

## 3. WORKFLOW (MANDATORY ORDER)

When the user requests an icon, follow these steps **in order**. Do NOT skip step 3.1.

### 3.1. Metaphor brief (BEFORE writing any SVG)

Write a 3–5 line plan in plain text:

```
CONCEPT: <what the icon represents>
METAPHOR: <the visual idea — e.g., "guitar amp = trapezoidal speaker cabinet with single knob">
PRIMITIVES: <list of shapes — e.g., "rounded rect + circle + 2 lines">
CHARACTER MARK: <which one from 2.4, and where>
RISK: <what could make it look generic or unreadable at 16 px>
```

Only after this plan is written, proceed to SVG generation.

### 3.2. Construction

1. Open with the exact header (see section 4).
2. Build geometry in **z-order**: largest container → mid-shapes → details → character mark last.
3. Use `<g>` grouping only when it improves readability or enables shared attributes — never gratuitously.
4. Comment each path with a one-line label: `<!-- speaker cone -->`.

### 3.3. Verification (MANDATORY before showing output)

Self-check the icon against this checklist. If any item fails, FIX before delivering:

1. [ ] `viewBox="0 0 24 24"` present
2. [ ] All visual mass inside `2,2 → 22,22`
3. [ ] `stroke-width="1.5"`, `stroke-linecap="round"`, `stroke-linejoin="round"` on every stroked element (or set on root `<svg>`)
4. [ ] `stroke="currentColor"` everywhere — no hardcoded colors
5. [ ] `fill="none"` on stroked shapes
6. [ ] Exactly ONE character mark present (2.4)
7. [ ] At least 50% of anchor points on integer coordinates
8. [ ] Readable at 16 px (mentally simulate: would the silhouette still communicate the concept?)
9. [ ] No `<text>`, no `<image>`, no `<filter>`, no `<defs>` unless explicitly needed
10. [ ] Total path count ≤ 6 (complexity budget — more usually means the metaphor is wrong)

### 3.4. Output format

**Jeśli znak jest wgrywany jako binarka albo kadrowany przez platformę** (avatar,
OG-image, favicon) — kontrakt wynikowy definiuje **§12**, nie ten punkt: SVG zostaje
źródłem, a do wgrania idzie raster. Nie negocjuj tego samodzielnie.

For a **single icon**: deliver one `.svg` file at the requested path (or print inline if no path given).

For a **set** (≥3 icons): deliver
1. One `.svg` per icon in a directory (e.g., `icons/`)
2. One `preview.html` that displays all icons in a grid at 16 px, 24 px, and 48 px, on both light and dark backgrounds — so the user can verify consistency at a glance.

---

## 4. CANONICAL FILE TEMPLATE

Every generated SVG MUST start from this skeleton:

```xml
<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"
     fill="none" stroke="currentColor" stroke-width="1.5"
     stroke-linecap="round" stroke-linejoin="round">
  <!-- ICON: <name> -->
  <!-- character mark: <which one + position> -->

  <!-- geometry here -->

</svg>
```

The two comment lines are NOT optional — they document the design decision and make the set auditable.

---

## 5. Worked example

Pełny przykład referencyjny (metaphor brief → construction → weryfikacja przed pokazaniem) — **[references/worked-example.md](references/worked-example.md)**.

## 6. ANTI-PATTERNS (REJECT IMMEDIATELY)

If the agent is tempted to do any of these, STOP and reconsider:

1. **Generic clone**: if the icon looks indistinguishable from Lucide / Feather / Heroicons → the character mark is missing or wrong. Add it.
2. **Detail soup**: 10+ paths, tiny features, dense grid → won't read at 16 px. Cut to the essential silhouette.
3. **Mixed stroke widths**: different paths with different `stroke-width` → inconsistent. Force 1.5 everywhere.
4. **Text labels inside icons**: never. If a concept can't be conveyed without text, the metaphor is wrong.
5. **Embedded raster**: `<image href="data:...">` is forbidden.
6. **Hardcoded colors**: `stroke="#000"`, `fill="red"` → breaks theming. Always `currentColor`.
7. **Non-24 grids**: `viewBox="0 0 32 32"`, `0 0 100 100`, etc. → breaks set consistency.
8. **Over-rounding**: every corner at `r=4` → loses character, becomes blobby. Use `r=2` for outer, `r=1` for inner.
9. **Skipping the brief** (step 3.1) → the most common failure mode. Without the brief, the icon becomes a literal sketch instead of a designed symbol.

---

## 7. SET CONSISTENCY RULES

When generating multiple icons (a "set"), additional constraints apply:

1. **Visual weight parity**: all icons in the set should occupy roughly the same proportion of the keyline area (e.g., all ~70% fill). An outlier icon (too small or too dense) breaks the set.
2. **Character mark variety**: across a set of 10+, use at least 2 of the 3 character mark types (2.4). All-dots feels monotonous; all-broken-lines feels nervous.
3. **Metaphor family**: related concepts share primitives. E.g., all "audio" icons share the rounded-rect container; all "code" icons share the cut-corner mark.
4. **Naming**: kebab-case, semantic: `backing-track.svg`, `amp-simulator.svg`, `record-arm.svg`. Never `icon1.svg`.

---

## 8. INTEGRATION HINTS (for the agent to remember)

1. Icons designed here are meant to be consumed as inline SVG OR via `<img src>` — both must work, hence `currentColor` and self-contained markup.
2. For Vue 3 / Quasar: the user typically wraps these in a `<q-icon>`-compatible component. Don't add `class=` or `id=` attributes — leave styling hooks empty for the consumer.
3. For React: same principle. No JSX-specific attributes (`className`, `strokeWidth` camelCase) — output pure SVG. The consumer transforms it.
4. If the user asks for "icon font" or "sprite" output, refuse and explain: this skill produces individual SVGs; sprite/font assembly is a separate build step.

---

## 9. WHEN UNSURE

If the requested concept is ambiguous (e.g., "make me an icon for 'flow'"), ASK ONE clarifying question before generating:
- "Flow as in audio signal flow, or flow as in workflow/process, or flow as in fluid/liquid?"

Never invent the metaphor silently — the metaphor is the most important design decision and the user must own it.

**Jeśli znak ma własne kolory** (tryb §12 — avatar, OG, favicon), paleta jest drugą
taką decyzją: dołóż o nią pytanie obok pytania o metaforę, z 3–4 konkretnymi
propozycjami. Ikona na `currentColor` koloru nie ma, więc ten punkt jej nie dotyczy —
znak wielkoformatowy owszem, i bez pytania oddasz placeholder.

---

## 10. RESERVED

(formerly placeholder — kept blank to preserve section numbering across older
references that point to §11 for animation patterns. Don't renumber without
updating CLAUDE.md/spec files that link by section number.)

---

## 11. Animation patterns (opcjonalne)

Wzorce animacji — current-flow pulse (overlay), layered splash, **reduced-motion fallback (obowiązkowy dla animowanych)** i checklist — w **[references/animation-patterns.md](references/animation-patterns.md)**. Ładuj tylko gdy robisz ikonę animowaną.

---

## 12. Tryb wielkoformatowy — avatar / znak / OG-image

**Wejdź w ten tryb, gdy glif opuszcza ekosystem CSS**, czyli gdy wynik jest
wgrywany jako binarka albo kadrowany przez platformę: avatar profilu, avatar
projektu/grupy, obrazek OG, favicon. Objaw rozstrzygający: nie ma przodka
z `color`, z którego `currentColor` mógłby dziedziczyć.

Mechanika, tabele platform i przepisy poleceń — **[references/large-format-marks.md](references/large-format-marks.md)**.

### 12.1. Kontrakt wynikowy — cztery pliki, w tej kolejności

| # | Plik | Czym jest |
|---|---|---|
| 1 | `<nazwa>.svg` | **master na siatce 24**, pełna zgodność z §2 i §3 (`currentColor`, `fill="none"`, stroke 1.5, jeden character mark) |
| 2 | `<nazwa>-plate.svg` | ten sam glif **opakowany**, nie przerysowany: `<g transform="translate(T T) scale(S)">` + pełnospadowa kryjąca płyta, kolory rozwiązane na hex |
| 3 | `<nazwa>-<N>.png` | raster do wgrania, rozmiar z wymagań platformy |
| 4 | `podglad-rozmiary.png` | arkusz weryfikacyjny wg §12.4 |

Plik 1 powstaje **zawsze**, także gdy zamówiono „tylko avatar" — bez niego znak
nie ma wektorowego rodowodu i nie da się go użyć jako ikony ani przeskalować.

Katalog oddawany userowi zawiera **dokładnie te cztery pliki** (plus generator,
jeśli powstał). Warianty porównawcze, pobrane arkusze CSS i inne materiały
dowodowe idą do katalogu **scratchpad sesji** — nie do podkatalogu katalogu
docelowego. Odbiorca dostaje komplet do użycia, nie ścieżkę dowodową.

### 12.2. Które reguły §2 ustępują i co wchodzi w ich miejsce

| Reguła | Zamiennik w tym trybie |
|---|---|
| §2.1.1 `viewBox 0 0 24 24` | siatka 24 zostaje **układem projektowym** (plik 1); pliki 2–3 mają kanwę platformy, a glif wchodzi przez `scale()` |
| §2.1.2 keyline kwadratowy | **keyline promieniowy** — §12.3, twardy |
| §2.2.5 `currentColor` | konkretne hexy w plikach 2–3; plik 1 zostaje na `currentColor` |
| §2.2.4 `fill="none"` | płyta kryjąca, bez alfy (inaczej platforma podłoży tło zależne od motywu widza) |
| §2.5 limit wypełnień 8% | liczony na **glifie**, nie na płycie |
| §3.3.10 budżet ≤6 ścieżek | liczony na **glifie**; płyta, gradienty i halo się nie liczą |
| §3.4 „wynik to zawsze `.svg`" | §12.1 — SVG zostaje źródłem, do wgrania idzie raster |

### 12.3. Keyline promieniowy (twardy, zastępuje §2.1.2)

Kadr kołowy to okrąg o promieniu 12 na siatce 24, a róg keyline'u §2.1.2 leży
√(10²+10²) = **14,14** od środka. **Zgodność z keyline nie chroni przed obcięciem.**

```
REGUŁA (w pikselach — jeden układ odniesienia, nie ma czego pomylić):
   promień_masy_px  <=  0,417 x szerokość_płyty_px      (512 px -> 213 px)

   promień_masy_px = max po elementach z
      ( hypot(cx-12, cy-12) + r + stroke_width/2 ) x szerokość_płyty_px x f / 24
```

Na siatce **glifu** ten sam znak ma promień `10/f` — przy `f = 0,82` to 12,2 j.
i **nadal jest poprawnie**. Dlatego mierz w pikselach: liczba z siatki glifu
porównana z limitem 10 daje fałszywy alarm. Reguła **nie dotyczy mastera 24×24**
(plik 1) — master jest ikoną w prostokątnym kontenerze i obowiązuje go §2.1.2.

Kształt kadru **zależy od typu obiektu, nie od platformy** — ta sama instancja
GitLaba tnie avatar użytkownika w okrąg, a projektu w zaokrąglony kwadrat.
Treść bezpieczna w okręgu przeżyje każdy inny kadr, więc **gdy nie wiesz —
projektuj circle-safe**. Prawy dolny narożnik zostaw wolny: platformy doklejają
tam plakietkę statusu obecności.

### 12.4. Weryfikacja (zastępuje §3.3.8 dla tego trybu)

Wyrenderuj raster, nałóż maskę kadru, zeskaluj do rozmiarów, których platforma
**faktycznie** używa (GitLab 16/24/32/48/64/96; Mattermost 16/20/24/32/36),
złóż na tle ciemnym **i** jasnym — i **obejrzyj wynik**. Mentalna symulacja tu
nie wystarcza: wartości, których nie da się wyliczyć (korekta optyczna, promienie
węzłów, wypełnienie płyty), rozstrzyga porównanie wariantów parami.
Najmniejszy realny rozmiar to **16 px, nie 24**; poprzeczka tam to odróżnialność,
nie czytelność glifu.

### 12.5. Pytanie o paletę

Ikona koloru nie ma, znak wielkoformatowy ma — więc paleta jest decyzją usera,
nie Twoją. Zadaj o nią **jedno** pytanie razem z pytaniem o metaforę z §9,
z 3–4 konkretnymi propozycjami (hexy + jedno zdanie, gdzie która wygrywa).
Bez tego oddajesz placeholder i sam o tym nie wiesz.

### 12.6. Fakty o platformie sprawdzaj, nie przypominaj

Formaty, limit wagi, kształt kadru i rozmiary wyświetlania są **mierzalne jednym
żądaniem** — arkusz CSS z żywej strony, źródło upstream albo próbny upload złego
pliku (walidacja odrzuca go *przed* podmianą, więc profil zostaje nietknięty).
Przepisy: [references/large-format-marks.md](references/large-format-marks.md) §3 i §6.
Zmierzone na GitLab 19.3.1: SVG odrzucony, limit **200 KiB**, avatar użytkownika
w okręgu. Podając te wartości z pamięci, oznacz je jako nieweryfikowane.
