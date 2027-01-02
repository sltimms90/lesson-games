# dev/ — tests for Lesson Games (not part of the app)

`tests/` runs the app headless in Chromium (Playwright) against `mock-supabase.js`, a stand-in for
supabase-js: tables, sign-in, storage and Realtime broadcast/presence (via BroadcastChannel, so two
tabs in one browser can play a live game together). Nothing here talks to the real project.

    pip install playwright && playwright install chromium   # or point executable_path at Chrome
    cd dev/tests && python3 run.py      # sign-in, sync, backup/restore, student page
    python3 links.py                    # student links for Bingo, Snakes & Ladders, Higher or Lower
    python3 live.py                     # live games on two screens
    python3 turns.py                    # turn locks
    python3 reject.py                   # the teacher's app undoes a student move on the teacher's turn
    python3 t3.py                       # student folders, override, live Taboo
    python3 fit.py [type ...]           # screen fit: every game, long content, iPad/desktop/phone (shots/ has screenshots)
    python3 design_check.py [group ...] # the rules in dev/DESIGN.md on every screen, size and look: sizes, gaps, contrast, scrolling, tokens
    python3 cls.py                      # class link: teacher puts games on the student's screen; solo games mirrored
    python3 ch.py                       # Challenge button (Snakes & Ladders, Higher or Lower)
    python3 prog.py                     # missed-words warm-up and the student progress view
    python3 hostile.py                  # crafted links and poisoned live messages never run code; the CSP holds
    python3 review.py                   # review fixes: two teacher devices, save acknowledgement, class ✕, stale tabs
    python3 design.py                   # review design changes: lesson page layout, Hard mode, Undo toast; (24 Nov, from design-tweaks-2)
                                        # editing a game clears its half-played copy, Snakes & Ladders defaults to Reach it or go past, token list after leaving
    python3 bf.py                       # 18 Nov feedback: bingo card each for pairs, called line, print 2-up + teacher, My card; run sheet step merge
    python3 hw.py                       # homework links: Student link results save themselves (submit_homework), refused tokens, offline fallback, New link
    python3 rs_every.py                 # 19 Nov: run sheet opens for every lesson; phone/iPad comfort; home by day; lesson page order; edited games on top
    python3 fix19.py                    # 19 Nov feedback: Look selects, run sheet paste under Advanced, Quick game word source line, spelling size/zoom
    python3 plan.py                     # Plan tab: fetch through plan-doc, device copy + ↻, run sheet jumps, outline, scroll kept, folds, no code from the file, never on student pages
    python3 fb1119b.py                  # 19 Nov evening: Win or lose typed bet + All in (student link, class link), Plan tab HW Key, Open plan / Folder links
    python3 materials.py                # lesson materials: the 📂 Files menu (Open plan, Folder, materials) and per-block chips on the run sheet; bad entries dropped, text only
    python3 tidy.py                     # header and home tidy: 📋 run sheet icon with a state dot, Lesson Desk, › past today, Plan header ☰ · HW Key · 📂 with the fetched chip as refresh
    (22 Nov) one nav bar on every teacher screen: 🏠 Lesson Desk · 👤 student | 🎲 games · 📋 run sheet · 📖 plan · 📂 files, no ‹ arrows;
    the tests above click [data-a=nav-games] / [data-a=rs-open] where they used to click ‹ Games / ‹ back
    python3 phaseb.py                   # Phase B tracker: taught / needs a look / not yet, the 📝 badge on the Lesson Desk, ✅ 🚫 ↶,
                                        # Start-up (everything before a date), a chat's row arriving live, the "LP n Phase B not done yet"
                                        # line, phone/iPad width, backup, students never touch it
    python3 plan1124.py                 # 24 Nov: long "Key — …" headings fold; HW Key finds a key under a homework step (2B · HW27 …);
                                        # Lesson Games “title” in the plan → 🎲 chip that opens the game (back → plan); 📋 on each step /
                                        # segment heading → that run sheet line or block; none of it reaches students (fixtures: plan_1124.py)
                                        # (24 Nov c) no 📋: the step / segment heading itself opens the run sheet (plain tap only);
                                        # HW Key falls back to the previous lesson's HWnn material when the plan has no homework key
                                        # (24 Nov b) BEFORE CLASS "Lesson Games pack <id>: “…” · “…” (note) · …" → chips, stops at the first non-game quote
    python3 tabs.py                     # 25 Nov: the app open in several tabs (games · run sheet · plan): one tab per browser is live,
                                        # the one playing the game ("live in another tab" + Use this tab on another game tab); lesson-page
                                        # tabs only listen (never jump into the game, class bar still right, Play hands the game over);
                                        # a tab that missed moves takes the student's board, never undoes it
                                        # (18 Dec) each turn waits for the roll to land (log + 1, no animation), not a fixed 3.8 s
    python3 bonus1124.py                # quiz bonus round: shuffle ×0.7 faster each level (700/490/343/240 ms), Reduce Motion 450/360/300 ms;
                                        # new game back to level 1; student link + class link at level 3 same speed, b.pos matches; "Six cards" hint
    python3 openall.py                  # 25 Nov: 📂 Files → Open all (every valid material in order, then the notes doc, as tabs;
                                        # Chrome's pop-up blocker note) and the student's notes doc (students/<slug>.notes_doc, set on
                                        # the student's page: Doc link or bare id → id; junk → error, nothing saved; Remove clears it).
                                        # plan.py's leak check covers notes_doc

    python3 typhoon.py                  # 25 Nov: Typhoon. Editor (fill randomly / shuffle / clear / presets), Quick game, one-screen
                                        # board + Settings → Teacher view; class link: lock → Let them pick → one pick → auto-lock, a tap
                                        # while locked ignored, undo, tally only on the master, swap and swap back; leak test (state, DOM,
                                        # class message, per-game link); fit: iPad board 3×3 / 6×6, phone master
                                        # (26 Nov) against the teacher: Teacher plays too; on Teacher's turn 🎲 Random box or Let them pick
                                        # for me; the turn highlight moves on after each pick; results name whose box it was
                                        # (18 Dec) the tally on the teacher's face-down screen too (pad, +5/+10/+25/+50/−; not while
                                        # swapped; the student's board stays read-only, same state and message fields, no unopened box);
                                        # phone: face-down 6×6 with the tally fits, rows on one line, long names cut short, no box text broken
    python3 battleships.py              # 25 Nov: Battleships + Finish later. Placement rules, Ready gating, Let them fire / Extra shot /
                                        # Skip my turn, undo a shot, hit / sunk / win, leak test (teacher's unsunk ships), ⚙ Show outlines
                                        # (off after reload and Continue, never sent or saved, student screen unchanged), Finish later →
                                        # next lesson → Continue exactly; Discard; replace prompt; partial + final results; fit iPad/phone/desktop

    python3 td.py                       # 26 Nov: Tower Defence. Setup (map, difficulty), build / upgrade / sell costs, the menu clear of the
    python3 tdquiz.py                   # 4 Dec: Tower Defence quiz mode (source: typed / another game / word bank; questions per wave;
                                        # coins per right answer; ⚙ on/off and −/+; results list each answer)
                                        # path on every slot, a wave only on ▶ Start wave, ❚❚ / tab hidden / ‹ pause it, auto-pause after a
                                        # wave and the setting off, the wave limit, determinism, ‹ → another game → ▶ Resume exactly, Finish
                                        # later mid-wave → Continue, game over, + Coins, ⚡, undo, live (status screen on Sam's phone, teacher
                                        # pause locks the student, unlock, the student's own pause, coins once, undo), fit iPad/desktop/phone.
                                        # hostile.py has its teacher → student poison cases; fit.py includes it
                                        # (18 Dec) the bonus cards: the shuffle is watched frame by frame until "Pick a card!", and the
                                        # card sizes are measured once the turn-over (rotateY, which looks narrower mid-flip) has ended,
                                        # so a slow machine takes longer but the same checks run. battleships.py taps Teacher view before
                                        # scoring Typhoon (the teacher's screen starts face down since 2e15bf0)
                                        # 5 Dec (LP321): one setup screen with the student's screen connected; a game left with ‹ for
                                        # another game keeps the student's progress (reload, ▶ Resume, Finish later → Continue); a warning
                                        # when it can't be recovered; ⚙ Choose map and difficulty here
    python3 watch.py                    # 5 Dec: watching the student live. Spelling Test: the word, what they type (≤ every 300 ms), words
                                        # done ✓ / ✗ on the teacher's side only, no input box while connected; Tower Defence: the still map
                                        # (towers and levels, enemy dots), no frame loop. fit.py watch: both at iPad/desktop/phone
    python3 goto.py                     # 18 Dec: Spelling Test. A blank / spaces-only box never submits ("Type the word first."), a second
                                        # submit within 1 s is ignored (also Enter on practice's mark); the teacher's watching screen lists every
                                        # word (done ✓ / ✗, current + draft, still to come grey); tap → "Go to word N?" → Go: the student's screen
                                        # jumps there, empty box; old answer cleared into st.redone; next = next word with no answer (forward,
                                        # then round); ends when every word has one; Undo (toast / ⚙) takes a jump back; go-to message is a
                                        # number only; one screen: ⚙ → Go to word; saved result one answer per word, summary unchanged in form.
                                        # watch.py and fit.py watch (20 words, phone portrait must fit) cover the new list; hostile.py the message
    python3 spsource.py                 # 18 Dec: "Spelling test (N)" in the picker's Words from (each Spelling Test in the lesson, its words in
                                        # order, colour / color kept; pre-selected for Hangman / Anagrams / Type the answer; clue only from the
                                        # lesson's word bank); "Spelling test: missed (N)" from its latest result after changed marks; by title
                                        # when a lesson has two; no source without a test
                                        # (26 Nov, students' feedback) harder Easy/Normal/Hard; Lightning / Gold mine / Laser locked until
                                        # waves 5 / 8 / 12; the 7-tower menu still clear of the path
                                        # (26 Nov, cards round 2) Automatic on/off by difficulty and Sam's setting winning; the two-card offer
                                        # (amounts on the cards), Skip, Take a chance → shuffle → tap → applied once; same seed + tap = same
                                        # result; sizes by wave and difficulty; best tower lost from wave 10; pairing rules; offer and face-down
                                        # cards kept through pause, ‹ / ▶ Resume, Finish later → Continue; status lines; results; fit
                                        # (27 Nov, card fix) each card the same size (±1 px) at the offer, face down, in the shuffle and at
                                        # the result, iPad ×2 and desktop; the swaps stay on the map and cover no heading or button

    python3 sandbox.py                  # 27 Nov: the test sandbox (test students out of the day list, Students, Phase B owed, missed
                                        # words, Keeps coming up, progress; in backups), 🧪 Test → Reset sandbox (only test students
                                        # touched; the seed has every kind in TYPES), the 🧪 stripe teacher-side only; the class link
                                        # follows EVERY kind onto the student's page (a new kind fails here until it's wired in and
                                        # seeded), with no teacher-only button on the student's screen; an older student page reloads
                                        # itself once (build id), and if it can't, the class bar and pill tell the teacher
    python3 games1127.py                # 27 Nov: Spelling / Matching tiles with modes (old types open as themselves from the lesson
                                        # page, a plan chip, a run sheet row, Resume, a Homework link; Hard mode; Play as; the mode
                                        # remembered per student, a saved type winning; results name the mode), the one + Game picker
                                        # (sections, Words from, More games setting, start screen), card ⋯ menus, the score pad
                                        # (Typhoon tally, TD coins, Undo, read-only board), home's Kept games, Look / Advanced moves; fit
    python3 keys.py                     # 2 Dec: readable answer keys in the Plan tab. A "Key — …" label with a SHAPE block under it
                                        # (cards / list / misses / grid, several sections, RULE, NOTE, Chinese) → cards, rows and grids;
                                        # a line that won't parse → ⚠ plain text; a key without SHAPE, and an older plan, render exactly
                                        # as at 7a51701; folded, 44px toggles, HW Key; widths 1180 / 820 / 390 (shots/keys_*.png); no leak
    python3 rs_sync.py                  # 19 Dec audit: run sheet ticks never undo themselves. Slow saves, ticks across a save, a refetch
                                        # on coming back, a reload, typed feedback, phone + iPad on the same sheet (mock M.share), and
                                        # the 30 s clock only moves the "Now" pill (no redraw)
    python3 audit1219.py [section ...]  # 19 Dec audit fixes, one section each: bs td se hm hard wh cw spot ty sp stu tab out ui
    python3 build_check.py              # dev/check_build.py (also the GitHub Action): index.html = app/index.html, CSP hash matches
    python3 tdbest.py                   # 20 Dec: Tower Defence safety net (a copy back on the map choice offers "Carry on from wave N",
                                        # live and in person; Start a new game; a real Start over gets no offer) and the connection
                                        # log (⚙ → Copy connection log, teacher only; nothing written by the student's page; sign-out clears)

    python3 later.py [1|2]              # 2 Jan 2027: 1 = Play on a game put away with Finish later carries it on (card, run sheet, plan;
                                        # `flFor`), Start over doesn't; 2 = two tabs: Play in one moves a game running in the other
                                        # (`tabAsk`, `tabMsg`), and an older copy of Battleships coming to the front takes the newer one

    python3 resume.py                   # 1 Jan 2027: the LP580 cause. Safari (student) and two Chrome tabs on one iPad, only the one in front
                                        # awake: Resume brings back the student's waves; Start over doesn't; a game started before the
                                        # class link goes to the student's screen on Resume

    python3 home.py                     # 1 Jan 2027: the home page's day list by run sheet start time; Now / Next (today only, finished run sheets out)
    python3 relink.py                   # 1 Jan 2027: a second student link pasted over the first in the same tab opens the second game
    python3 spellhw.py                  # 1 Jan 2027: Spelling Test homework: Back / Skip / Next, the list of answers, Submit, practice mode, the voice picked
    python3 listen.py                   # 1 Jan 2027: Listening (build / meaning, Slowly, Show me, Play as Listening, Add a game, class link: only the
                                        # student's screen speaks) and the Spelling Test homework link's voice (a stand-in voice writes down what it's asked)
    python3 slides_parts.py             # 1 Jan 2027: the stop at the end of each part (1A, 1C, 3B), the preview of the next tap against what the tap
                                        # then does, and the lesson page's one Presentation entry, its slides grouped by part
    python3 slides.py                   # 30 Dec: "Show it" slides (packs.data.slides). Class link + iPad seat follow Sam tap by tap; Back; ✕ puts
                                        # the student's screen back; reloads, two tabs, drops; alone = full screen + ⋯ peek; dead picture,
                                        # Find a picture, a pasted link kept through a re-save; plan label + run sheet "slide" key; the
                                        # `<pack>_slides` results row; say / source never sent; guests. Layouts: fit.py slides; poison: hostile.py.
                                        # 1 Jan 2027: plan / run sheet with the slide still up, carry on, the student's page reporting a
                                        # failed picture, double taps, previews not "shown", the joined button, grammar steps
                                        # Several tabs: a tab opened, reloaded or duplicated while the slides are up in another keeps to
                                        # its own page (sessionStorage `lessonGames.tab`) and never takes the slide over
                                        # A video slide: Play / Pause on Sam's remote for the student's player (message `slv`; YouTube's
                                        # frame messages, no API script), "needs one tap first", Open it here. The player is a stand-in
    python3 slides_taps.py              # 1 Jan 2027: one line per tap (skill turns, topic stories), Show the rest (`slOwn`: before the edge rows)
    python3 carried.py                  # 27 Dec: the "carried" mark on the end check: which lines have the button, carried / not done /
                                        # met · part · not clearing each other, the Phase B reading, a pair, the red Close cue, phone +
                                        # iPad, nothing on student pages, links or live messages. Layout: fit.py carried
    python3 seat.py                     # 22 Dec: the iPad seat (#i=<token>). Your data → Student iPad link (Make the link, Copy, Make a
                                        # new link asks first); the seat page is the student's page, follows the lesson last opened on a
                                        # teacher device with no reload; Spelling Test + Battleships connected / not / dropped mid-game
                                        # (hold) / back; pair bingo; same-browser teacher + seat tabs; old token dead (open page + reload);
                                        # token never in localStorage, backup, log; guests; fit. sandbox.py runs every kind through the seat,
                                        # hostile.py has the seat's poison, self-move and old-token cases, fit.py seat the layouts
    python3 bingo_live.py               # 22 Dec (b): live Bingo, Sam's phone + the iPad seat. The iPad: caller + the student card(s) only
                                        # (a pair: play3 duo), never the Teacher card; Calls only = just the caller. Sam's screen: caller
                                        # and Good sentence / Not right yet on top, then tabs My card (default, synced stamps, Bingo! for
                                        # Teacher on both, Keep going / Finish on Sam's only) / Student's card(s) read-only. The tab is
                                        # BG_TAB, this screen only (not in run.st, nothing sent). ⚙ live: Calls only / Cards on screen.
                                        # Seat gone → the one-screen Bingo (bf.py). Phone 390, iPad, desktop: nothing sideways
    python3 seat1222.py                 # 22 Dec (b): Spelling Test "iPad not connected yet" notice + iPad link (seat made, iPad not open;
                                        # gone once it opens); the class bar's iPad pill is a button that opens the Student iPad link
                                        # pop-up on a lesson page, run sheet or game; QR codes (qrSvg, byte mode, ECC M, v1–15) in that
                                        # pop-up and the Class link one: black on white with a dark Look, finder squares checked, too
                                        # long → none; fit phone / iPad / desktop; the token stays out of storage, backups and the log
    python3 cues.py                     # 23 Dec: time cues (clock mocked). Spine start + 5 / Close − 2 / Close start; cleared by a mark here, on the
                                        # other device or by a tap; quiet cases; words on run sheet + plan, a bare dot in a game; the setting;
                                        # Reset sandbox's start times; leak checks (class link, iPad seat, homework link, live messages);
                                        # "Plan got in the way?" options. fit.py cues: every size, nothing moves

Build id: `build.py` also stamps `APP_B` (a hash of the script). Presence and every live message carry it. A class-link page
that receives a game it can't take (`liveMsgOk` fails) from a different build reloads itself (once per build, once a minute,
`clsReload`); presence alone reloads a waiting page. The teacher's class bar says when the student's page is a different
version, and the pill says when the student's screen hasn't opened the game after 6 s.

Games page (27 Nov): `GROUPS` (Spelling: hangman / anagrams / typeit / spelling; Matching: match / match+pairs / cards) are
tiles over the existing kinds. Saved games keep their own type, so stored data, packs, results, links and the run sheet read
as before; `modeOf(g)` names a game's tile and mode, `rememberMode` keeps the last one per student (`students.data.modes`).
"Play as" adds a converted copy to the lesson (the saved game is never changed). `PICK_SECS` lays out the picker; any kind
not listed lands in More games; `tset().pickMore` is the More games setting. `QUICK` recipes build a game from the chosen
words (`quickStart`); a kind without one opens the editor.

Spelling Test go-to (18 Dec): one answer per word. A word's place is its position in `st.order`; it's answered when `st.log`
has an entry with its `ii` (`spAnsAt`). After a submit `spNextFrom` picks the next unanswered word (forward, then round from
the start); none left → `spToReview`, which sorts the log into the test's order. `spGoto(st, pos)` moves to a word and
clears its answer into `st.redone` ({ i: word number, w, was }), which the result keeps in `detail` but `summary` / `items`
leave out. Watching (`liveMirror`): the teacher's tap sends only `{ t:"goto", g, gen, i }` (`liveGotoOk`: exactly those keys
plus from / r / b, `r` must be "t", `i` a whole number 0–499; the student's page also checks it against the test's length and
game number; the teacher's page never takes one). The student's page moves and sends its state back as usual. The teacher's
Undo puts back its pre-jump copy, which the student's page takes like any teacher undo (`UNDO_TOAST.keep` stops the toast
vanishing when the student's state comes back). One screen: ⚙ → Go to word (`UI.spPick`), the same rows (`spRowsHtml`).
`SP_SUB` is the 1-second double-submit guard (reset on a go-to and on a new game).
Word source scopes (`UI.qScope`): `sp:<game id>` / `spm:<game id>` (`spScopeWords`). `pickScope(p, mode)` pre-selects the
first test for `SP_PRESEL` (hangman, anagrams, typeit) unless a source was tapped in this picker (`UI.pick.ss`). Words carry
`alt` ("colour / color"), which only the Spelling Test and Type the Answer recipes use.
`lg.overflow()` skips elements inside a box that scrolls on its own (the word list), so a 20-word list isn't "off-screen".

Listening (`listen`, 1 Jan 2027): `parseListen`, one sentence per line. `Sentence.` (other orders after ` / `) is built from tiles;
`Sentence. = right meaning | wrong | wrong` (two to four, the right one first, mixed on screen) is tapped. A Sentence Builder block
works unchanged (its `| hint` is dropped); `playListen` makes that copy. `st.said` / `st.n` say each sentence once. The voice is the
device's (`phSay`). Spelling Test homework: `spSays()` is true only on a homework link (never class link, seat or Sam's screen);
`slinkData` adds `options.ex`, the word bank's example sentences that hold the word, for 💬 In a sentence.

Words that come back (1 Jan 2027): `backPlan` over a word's results: right once → back after `BACK_DAYS[0]` days, right when due →
after `BACK_DAYS[1]`, right again → learned; a miss starts over. `progressData(name, day).back` (at most `BACK_MAX`) joins
`stuckWords`, so "Keeps coming up" in Add a game includes them. Nothing is stored: it's worked out from the results each time.

Score pad: `SPAD` / `spadHtml` / `spadHandle`. Typing stays on the screen; + − = and ↺ 0 become the game's own act (`tp-padop`,
`tp-add`, `td-coins` with a signed amount), so Undo and the live screens take them like any tap. Tower Defence grants may be
negative (take away) up to ±`TD_GRANT_MAX` (9999), coins never go below 0; `tdClean` drops anything else.

Answer keys (2 Dec): `kxParse` / `kxRender`, called from `plBuild` on each `details.pl-key > .pl-in > p` that has a `SHAPE:`
line (mammoth makes the plan's fenced block one paragraph with `<br>` lines). The format: `SHAPE: grid|cards|list|misses`
(optional ` · RULE: …`); item lines split on ` | `, field 1 the label (grid: the part), then `Q:` `A:` `ACCEPT:` `CLUE:`
`NOTE:` `P.<n>` (only `A:` required; grid cells `<n> <answer> (tag)`, `1 → c`); a bare `NOTE:` line is a whole-key note.
Text only (createElement / textContent). Layout switches at 600px wide: grids 10 cells a row (5 narrow, the part tag repeated:
`kx-n5` tags show only narrow), card tags left (above when narrow).

Test sandbox: `students.data.test === true` (`isTestName` / `isTestPack` / `realPacks`). `SBX_SEED` holds one game of every
kind; `sbxReset` deletes only lessons, results, sheets (`STORE.deleteSheet`), Phase B rows and kept games of flagged students.

Tower Defence (`td`, a single-player break game): `run.st` holds only what's true between waves (map, difficulty, towers,
wave, lives, coins, settings), which is what's saved, kept with Finish later and sent live. The enemies on the path are
`run.sim`, on the screen playing the game only (kept with ‹ / ▶ Resume, never sent). A wave without its sim starts again
from its start (`st.ws`: the lives and coins it began with, plus any building since), so Finish later never keeps half a
wave. `tdStep` is fixed 1/30 s steps with no randomness. Live, the student's screen plays and sends its state (on changes,
at most every 2 s during a wave); the teacher's screen shows a status screen and keeps its own fields (`TD_TFIELDS`: the
pause lock, Stop after each wave, the wave limit, coin grants, the challenge, undo requests), which are all the student's
screen takes from it. Grants have ids, so coins are added once; `tdClean` checks every state before it's drawn or played.
Bonus cards: every 3 waves cleared `tdStep` puts an offer in `st.card` (`tdOffer`: one good and one bad card, each with
its amount, and which side the good one lands on after the shuffle), from `st.seed` and the waves cleared, so nothing is
redrawn after a pause or Continue. `st.card.step`: offer → pick (face down; the shuffle is only an animation) → done.
Each card on screen is one element (`.td-c`) with a front and a back (CSS 3D flip), sized from the map (`--cw` / `--ch`,
set in `tdLayout`), so a face-down card is exactly the face-up card turned over.
Every card number is in `TD_CARDTAB` (card × difficulty; sizes step up at `TD_CARDSTEP` waves 5, 10, 15). Next-wave cards set
`st.mod` / `st.modv`, which `tdWave` reads. Cards on/off: `st.cards` true / false, or null = Automatic (off on Easy).
Balance was tuned with simulated players (a good builder that always takes the chance or always skips).

Teacher-owned games (Typhoon, Battleships): the hidden part (Typhoon's boxes, the teacher's fleet) lives in `run.hid` on the
teacher's device only, never in `run.st`, so it's never broadcast, linked or drawn on the student's page. The teacher's screen
takes only what the student's side may do (`TYPES[t].liveIn`: a coordinate, a Ready fleet, Typhoon's master taps while
swapped) and sends its own state back; the student's screen always takes the teacher's (`liveOwnedIn`). `studentLinkData`
sends Typhoon only its size and the bonus meanings in use. Finish later keeps a game on the student's record
(`students/<slug>.data.paused[<type>]`: state + hidden part), so backups, restore and the weekly snapshot carry it; no new
table. The Typhoon bonus list and the Typhoon / Battleships presets are the teacher's settings, in the `students` row `~teacher`.

Run sheet sync (19 Dec): each mark carries its edit time in the sheet doc (`mt[key]`). When the server copy changes,
`rsDoc` merges it into the device copy mark by mark (`rsMerge`: the newer edit wins), and re-saves if this device has newer
marks. The dirty flag clears only when the save that finished was the latest edit (`RS_VER`). The 30-second tick
(`rsClock`) only updates the "Now" pill and highlight. `submit_homework.sql` has a rollback-only test,
`dev/sql/submit_homework_test.sql` (ends "ALL PASS (n checks)").

Carried end check (27 Dec): `<k>.c = "y"` on a line `rsLayout` flags `car`: a score line whose label matches `RS_ENDCHECK`
(never found by its Main tag), or the `Main` judge line in the last block with "Close" in its label (end check played in the
app). `rsBuildDoc` writes "↪ carried to the next lesson", `carried: true` on that row, and no gap; it wins over a skipped
block. Rivals (`<k>.x`, the judgements) are cleared on a tap; set on two devices before a sync, the newer counts (`rsCarried`).

Time cues (23 Dec): `cuePlan` (planned times from `runsheet.start` + `mins`; SPINE = first block with that word in capitals,
Close = last block with that word, any case), `cueList` (what's due now, Close first), `cuePaint` (every 5 s, after each draw,
each data change and each mark). `#cues` is a fixed strip on `body` (run sheet, plan), `#cueDot` a wordless button over the
game's clock, so neither moves anything. "Marked" = any mark in the block (ticks, scores, judges, lines, skip) or a game of it
that the sheet shows as played. Dismissals: `lessonGames.cues.v1`, this device only. Off: `tset().cues === false`. The sandbox
seed has a SPINE and a Close block and starts relative to the reset time, so 🧪 Test can show both cues within minutes.

Tower Defence safety net (20 Dec, after LP580 where ▶ Resume showed the map choice on both screens; cause found 1 Jan 2027, see `stuKeep`: the student's page dropped the game it left, and the sleeping tab's copy was still on the map choice):
`tdBestScan` (from `saveUI`, teacher's device only) keeps the furthest between-waves copy of each Tower Defence it holds in
`lessonGames.tdBest.v1` (matched to the run's `startedAt`, 3 days). `tdBestFor` / `tdBestView`: a game back on `setup` offers
it; `td-best` (use) puts it back as a new game number so the student's screen takes it. Connection log: `llog(ev, run, info)`
writes `lessonGames.liveLog.v1` (last 300; time, event, type:game, game number, phase/cleared, detail), never on a student's
page; ⚙ → Copy connection log (`llogText`). Both cleared by `signOutClear`.

Design: `DESIGN.md` has the values and the rules for every part. `python3 dev/shots.py OUT [group ...]` takes a picture of every screen
(`walk.py` is the list of screens, shared with `tests/design_check.py`); `OUT` holds real pictures, keep it out of the repo.

**After editing `app/index.html`, run `python3 dev/build.py`.** It stamps the Content-Security-Policy with the
script's hash (otherwise the app won't run at all) and copies the app over `index.html`. Tests strip the CSP because
they inject a hook into the script; `hostile.py` checks the real, untouched page.

Every script ends with "N failures". `fit.py` fails only on iPad and desktop; on phones it prints NOTE lines
(very long content on a sideways phone hits the half-size floor). New scripts share helpers in `lg.py`.

`functions/plan-doc/` is the Edge Function behind the Plan tab (deployed as `plan-doc`, verify_jwt off: it checks
`am_i_teacher` with the caller's token itself). It reads the LP file with a Google service account whose JSON key is the
secret `GOOGLE_SA_KEY`; .docx files go through mammoth, native Docs through files.export. It also sends the file's folder
(`folderId`, the first of `parents` from the same metadata call) for the app's Folder link. Test it with Deno:
`deno test --allow-env --allow-read dev/functions/plan-doc/plan_test.ts`. `tests/plan_sample.docx` is a made-up plan in
the LP layout (`make_plan_sample.py`); `tests/plan_sample.html` is the same plan as the function returns it.

`sql/phaseb.sql` is the Phase B table (migration `phaseb`): one row per pack, `{ pack_id, status: done|skip, at, by: chat|manual, note }`,
teacher-only RLS, in the Realtime publication, and copied by the weekly snapshot (`private.take_snapshot`, migration `snapshot_phaseb`). Planning chats write it at the end of Phase B; the 📝 Phase B screen writes `manual` rows.
`mock-supabase.js` keys its `phaseb` rows by `pack_id` and supports `.in()` for the screen's deletes.

`sql/submit_homework.sql` is the database function student pages call to save a homework result (applied to the project as
migrations `submit_homework` and `submit_homework_anon_only`). `mock-supabase.js` has a copy of its checks for the tests.

**Guest accounts and the showcase school (27 Nov).** A guest is an email on `private.guests`; signed in, they get the normal
teacher app scoped to a made-up school: four students with `showcase: true` in their `students` row (never `test`), whose
lessons' ids start `~sc-` (no `slug()` makes `~`). The database enforces it, not the page:

- `sql/guests.sql` (migrations `guest_showcase`, `guest_showcase_student_upsert`, `showcase_plans`): `private.guests`,
  `private.is_guest()` (built like `is_teacher()`), `public.am_i_guest()`, a guest policy on every table (reads and writes
  only showcase rows, `WITH CHECK` on every write, no new or deleted students, no flag changes, a trigger stops a guest
  changing any row's id; boards read-only), the teacher-only `guest_list / guest_add / guest_remove`, and
  `private.showcase_plans` + `public.showcase_plan()` (teacher or guest only). A real lesson naming a showcase student
  switches that student off for guests at once. Sam's "teacher full access" policies are unchanged. `game-pictures` is a
  public bucket; uploads stay teacher-only (the showcase board's picture is already its public address, so a guest never uploads).
- `sql/guests_test.sql`: the real-database test. Run it whole in the SQL editor (or MCP `execute_sql`); it adds throwaway
  fixtures, acts as a guest, a signed-in stranger, anon and Sam through JWT claims, tries every read and write, and always
  rolls itself back by ending with `ALL PASS (n checks)` (or the first `FAIL: …`) raised as an error.
- Plans: `showcase/plans/<docId>.html` are the showcase plans (LP layout, fixed labels). `build.py` writes `showcase/plans.json`
  (what the tests serve) and `sql/showcase_plans.sql` (run it in the SQL editor after changing a plan; its last query lists
  md5s to compare with `plans.json`). `plan-doc` serves `showcase-…` docIds from the database to Sam or a guest, never Drive.
- `functions/guest-account/`: makes the sign-in for an email Sam adds (sign-ups are closed). Teacher only, only for an email
  already on the list, never changes an existing account. `deno test --allow-env dev/functions/guest-account/guest_test.ts`.
- App: `SC_SEED` (one constant, all made up) and `scReset()` (🧪 Test → Reset showcase, and the guest's Reset demo: wipes and
  re-seeds the showcase only). `scopeApply()` turns what the store has (`RAW`) into what the app uses: everything for Sam
  (showcase boards aside), only the showcase for a guest or Sam's Preview as guest. `isAsidePack / isAsideName / isAsideRow`
  keep test and showcase students out of Sam's real work. Material, plan and folder ids starting `showcase-` open
  `showcase.html` (a placeholder page at the site root), never Drive. A guest's teacher settings stay on their device.
  A sign-in after a sign-out in the same page reloads the app, so nothing from the last account stays in memory.

    python3 showcase.py                 # resets (showcase / sandbox never touch each other or real rows), Sam's side, Preview as
                                        # guest, a guest session (only showcase rows; refused writes via mock-supabase.js's copy of
                                        # the rules; New lesson; class link; Reset demo), a signed-in stranger, fit of the stripe/list
    python3 showcase_plans.py           # every link in every seeded plan, as a guest: fixed labels, run sheet ↔ plan both ways,
                                        # game chips in their modes, HW Key (one, menu, last lesson's file), keys and traps fold,
                                        # outline, 📂 Files / Open all / run sheet chips → placeholder; fails on an unknown link type
    python3 fit.py guest                # the guest stripe (home, run sheet, a game screen, Reset demo's question) and the Guests list

**The iPad seat (22 Dec).** One fixed student link for Sam's own iPad: `#i=<token>` (43 random URL-safe characters, nothing
else). The page (`seatStart`) is a class-link page (`SMODE.cls`, plus `SMODE.seat`) whose room isn't in the link: it asks
`public.seat_follow(token)` every `SEAT_POLL` (3 s) while on screen, and at once when it comes back (`visibilitychange`,
`pageshow`, `online`), and gets `{ r: live room or null, n: first name, k: look }`. A new room: leave the old one, drop its
game, wait in the new one; from there the class-link code does everything (no second renderer). Hidden, it leaves the room
(`liveRoomFor`); back, it rejoins and the teacher's screen sends the game as it is. `bad_seat` (Make a new link) →
`seatDead`: out of the room, "replaced by a newer one", no more asking. Its saved state is `lessonGames.seat.v1`.
Teacher side: `SEAT` (rows loaded once signed in, never for a guest, never saved), `seatTrack` after every draw (the tab on
screen opening a lesson page / run sheet / plan / game moves the seat: `seats.update({ pack_id, room, n, k })`, making the
lesson's live room if it has none), `seatPresence` (presence `seat:true`; `LIVE.seat`, the class bar's "● iPad connected /
○ iPad not connected" line, only once a link exists), `liveSeatHeld` (the seat dropping out mid-game keeps the teacher's
screen as it was for `SEAT_HOLD`, 90 s; the 🔒 override still works; then it falls back as with nobody connected).
`SEAT_LOCAL`: seat tabs open in the same browser (BroadcastChannel `lessonGames.seatTab`) are Sam's own screen (the iPad
used alone), so a teacher tab leaves them out of presence and ignores their messages. Tests run every page in one browser,
so `lg.seat_device()` stubs that channel for a seat "on another device". `SEAT_NAME` ("iPad") is the on-screen name;
`SEAT_IDS` (["ipad"]) the seats (a second seat = another id + row). The token is in the pop-up and the seat's own address
only: not in UI, localStorage, `llog`, backups or live messages.
`sql/seats.sql` (migration `seats`, applied 21 Dec; the test passed on the project): `public.seats` (teacher-only RLS, "teacher full access" gated by
`private.is_teacher()`, no guest policy, no anon grants, not in Realtime, not in the weekly snapshot), `seat_follow` (security
definer, anon + authenticated, returns r/n/k only). `sql/seats_test.sql` rolls itself back: "ALL PASS (24 checks)".
`mock-supabase.js` has `seats` (shared by every page in the browser over BroadcastChannel `mockseats`, like one database),
`.update()`, and `seat_follow` with the same checks.
