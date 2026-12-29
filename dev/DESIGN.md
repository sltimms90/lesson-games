# Lesson Desk: the design rules

One look for the whole app. The values live at the top of the `<style>` in `app/index.html`; `dev/tests/design_check.py` measures them
on every screen. New screens use these and nothing else. The app is read three ways: a landscape iPad at arm's length by a child in a
bright room, Sam's phone in one hand, and Chrome shared over Meet.

## Values

| What | Values |
|---|---|
| Space | `--s0` 2 (hairline) · `--s1` 4 (inside a control) · `--s2` 8 (between controls: never less) · `--s3` 12 (inside a tile, between cards) · `--s4` 16 (inside a card, page edge) · `--s5` 24 (between groups) · `--s6` 32 (between sections) |
| Text | `--t-mark` 14 (tags, small print) · `--t-note` 16 (secondary text; 18 in a game on iPad and desktop) · `--t-body` 18 · `--t-head` 22 (card and section headings) · `--t-title` 26–34 (page titles, prompts) · `--t-answer` 28–44 (what the student answers) · `--t-display` 36–56 (scores, "Well done") |
| Weight | 400 and 700 |
| Font | `--display` for headings, buttons, game words; `--text` for everything read as sentences |
| Corners | `--r1` 4 (board squares, tags) · `--r2` 12 (buttons, inputs, tiles) · `--r3` 16 (cards, dialogs) · `--pill` (chips) |
| Shadow | `--shadow` only on what floats (dialog, menu, toast). `--lip`, `--shade`, `--dent` are for game pieces |
| Tap | `--tap` 44 (48 in a game on iPad) · `--tap-big` 56 (main buttons, the student's controls in a game) |

**Colours are named by job.** `--bg` page · `--surface` card · `--soft` quiet fill, chosen · `--ink` text and main button · `--muted` secondary
text · `--line` divider (decoration only) · `--edge` outline of anything you can tap or type in · `--ball` focus, chosen · `--ok` `--no` `--amber` ·
`--on` text on a coloured fill (white in light looks, dark in dark ones) · `--c-<game>` one accent per game. Every look (bright, chalk,
clouds, bats, pumpkins, snow) and the dark theme define **all** of them. `--paper*`, `--scrim*`, `--tag*`, `--soon*`, `--now`, `--gold*` are the
same in every look: real paper (dice, cards, QR), what lies over a dimmed screen, answer-key tags, time cues.

## What must be true on screen

Measured as drawn, after `fitStage()` has zoomed the game.

- Contrast 4.5:1 for text; 3:1 for text of 24px (19px bold) or more, icons and control outlines, in every look.
- Student text in a game 18px or more on iPad. Run sheet, plan and keys 16px or more. Nothing under 13px. Inputs 16px or more.
- Tap targets 44 × 44 with 8 between them. Board squares, letter keys and the Tower Defence build menu follow their board instead.
- Games don't scroll on a landscape iPad or desktop. If bigger text and no scrolling collide, no scrolling wins.

## Parts

| Part | Class | Rule |
|---|---|---|
| Main button | `.btn` | Solid `--ink`. One per screen, the clearly strongest thing |
| Ordinary button | `.btn.ghost` | Outline in `--edge`, no fill. `.sm` is 44 high, the rest 56 |
| Right / wrong | `.btn.ok` `.btn.no` | Marking only, always as a pair |
| Destructive | `.btn.danger` | Outline and text in `--no`, never filled |
| Icon button | `.btn.ic` | 44 square, `aria-label` and `title`. The only kind in a game header |
| Chip | `.chip` | Pill. Tappable ones are 44 high with an `--edge` outline |
| Tag / label | `.rs-tag`, `.kx-tag` | Solid fill, white or dark text, `--r1`. Never a pale tint, never shaped like an answer |
| Card | `.game`, `.card` | `--surface`, 2px `--line`, `--r3`, padding `--s3` or `--s4` |
| Text and number input | `input`, `textarea` | `--surface`, 2px `--edge`, `--r2`, 44 high |
| Toggle | `.setopt`, `.check` | Full-width row: bold name, one line under it |
| Segmented choice | `.choice`, `.rs-seg`, `.bgtabs` | Same height, chosen one filled |
| Dialog | `.overlay` | `--r3`, `--shadow`, page dimmed with `--scrim`; main button first |
| Toast | `.toast` | `--ink` fill, bottom centre. “Marked” with ↶ never covers a button: on the title in a game, at the top of the results |
| Teacher nav bar | `.nav` | Icon buttons left, `--s2` apart, page action right. On a phone the title has its own line |
| Game header | `.bar` | Back, clock, title, points, then ⚡ pause settings close. On Sam’s phone the title has its own line under them |
| Class-link bar | `.clsbar` | Card with status left and one button right |
| List row | `.list .item` | Whole row taps; bold title, `--muted` line under it, `--line` between rows |
| Table / grid cell | `.cell`, `.bs-c`, `.ty-box` | `--r1` or `--r2`; text sized to the square |
| Folded section | `details.fold` | ▸ that turns; the whole line taps |

**States are written once** for all of these: focus (3px `--ball` ring), pressed (10% darker), disabled (40%), chosen (`--ball` outline on `--soft`),
watching (`main.ro`: dashed inputs, not typed in).

## Before a push

    python3 dev/build.py
    python3 dev/tests/design_check.py                 # every screen, size, look
    python3 dev/shots.py OUT --seed normal            # then look at them
