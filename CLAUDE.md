# CLAUDE.md — Ages of Humanity

Guide for any AI agent (or person) picking up this project. Read this first, then `docs/ARCHITECTURE.md` before touching code.

## What this is

**Ages of Humanity** is a 2D side-view simulation game of human civilisation, from the Prehistoric Age to the Galactic Age and beyond. Peoples ("civs") live on a long wrapping strip of land with oceans between continents. The player places elements (rivers, herds, ores…) and triggers events (droughts, plagues, inventors…), and each people reacts according to its age and character. Zooming out bends the strip into a globe, then the solar system, then the galaxy. After the Future Age, "futures" (fates) take over: alien contact, collapse, AGI, the Garden, and more, each with its own ending.

- The **whole game is one file**: `index.html` (~4,100 lines; HTML, CSS and JS inline, no build step, no dependencies except Google Fonts).
- The **published copy** lives as a Claude artifact (see Links). `index.html` here is the latest source.
- The **ticket tracker** is `tickets/tickets.xlsx` (exported from the live tracker sheet).

## Links

| What | Where |
|---|---|
| Source repo (GitHub, private) | https://github.com/knn3/ages-of-humanity — branch `main` |
| Public website (GitHub Pages) | https://knn3.github.io/ages-of-humanity/ — auto-deployed by `.github/workflows/pages.yml` on every push to `main` that changes `index.html`; only `index.html` is published |
| Game (live, private to the owner) | https://claude.ai/artifact/GFVdMcCoxYPrnCGJKF9ihw — artifact slug `7b7f2273-f157-4b5c-be02-fa01dc003a2a` |
| Ticket tracker (live Claude Sheet) | https://claude.ai/artifact/PgA5BkivNH23ZXc4Ezp73S — slug `b7a0a602-065d-4887-b6d5-d498c12aaead`, workbook node `521317ae-02b8` |
| Offline tickets | `tickets/tickets.xlsx` (Tickets + Epics sheets), `tickets/tickets.csv` |

The artifacts belong to the owner's claude.ai account. An agent with the claude-artifacts tools can republish the game with `publish_files` (slug above, mode `patch`, `as: index.html`, base_version from `get_artifact`). The tracker is edited through the Claude Docs connector (`update` with `applyEdits`; see that connector's `topic.sheets`). If you have neither, work on `index.html` here and the xlsx.

## How to run

Open `index.html` in any modern browser (double-click it). Everything else is in the README.

## Repository layout

```
index.html            the game (single file)
CLAUDE.md             this guide
README.md             human-facing overview and controls
docs/ARCHITECTURE.md  code map: sections, state, systems, rendering, saves
docs/GAMEPLAY.md      design: ages, peoples, events, futures, endings, space
docs/TESTING.md       how the headless tests work and how to run them
docs/CHANGELOG.md     what was built, in order, with the user's requests
docs/WORKFLOW.md      how work has been done here (tickets, testing, publishing, user preferences)
tickets/tickets.xlsx  all tickets (live tracker is the source of truth) + epic progress (formulas)
tickets/tickets.csv   same tickets as CSV
narrator/             NAR-01 proxy: Cloudflare Worker that asks Workers AI (free plan, no API key, no dependencies; src/worker.js, wrangler.jsonc, README.md with deploy steps, test/ with a fake AI binding; `npm test`)
tests/                Python + Playwright test scripts and JS summaries (endworld.py, end06.py, end07.py, endnat.py for the END epic; agi01.py…agi06.py, aginat.py for AGI; sv01.py…sv05.py, sum_chronlinks.js, sum_vlog.js, sum_marks.js, sum_dots.js, sv06.py, sum_lights.js, shot_lens.py, sv07.py, sum_sv07.js, shot_sv07.py for Star voyages; we01.py, sum_sun.js, shot_sun.py, we02.py, sum_eng.js, shot_eng.py, we03.py, sum_voy.js, shot_voy.py, we04.py, shot_arr.py for Wandering Earth; asc01.py, asc02.py, asc03.py, sum_asc.js, shot_asc.py, shot_reclaim.py, shot_hold.py for Ascension; gdn01.py, gdn02.py, sum_gdn.js, shot_gdn.py, shot_gdnend.py for the Garden; occ01.py…occ06.py, occnat.py, sum_occ.js, sum_resv.js, sum_occst.js, sum_cli.js, sum_occend.js, occrace.py, shot_occ.py, shot_strange.py, shot_res.py, shot_occst.py, shot_cli.py, shot_end.py for Occupied Earth; sil01.py, sil02.py, sum_sil.js, shot_sil.py for the Great Silence; fc01.py, fc02.py, fcnat.py, shot_fc.py, shot_fc2.py for First contact; imm01.py, imm02.py, immnat.py, shot_imm.py, shot_imm2.py for Immortality; fullnat.py, saveeq.py for whole-game real data; fatecov.py (fate coverage), frames.py (frame time per view, GPU), shot_fnd8.py for FND-08; sim01.py, sim02.py, sim03.py, sim04.py, simnat.py, shot_sim.py, shot_ans.py, shot_glass.py for the Simulation reveal; spe01.py, spe02.py, spenat.py, shot_spe.py, shot_trade.py for Speciation; ngt01.py, ngt02.py, ngtnat.py, shot_ngt.py, shot_arch.py for the Long Night; trv01.py, trv02.py, trv03.py, trvnat.py, trvnat2.py for Travel and exchange; geo01.py, geo02.py, geonat.py, shot_geo.py, shot_snow.py for Geoengineering; nar01.py, narnat.py, narr_common.py, narr_stack.mjs for the Chronicle narrator (real proxy + fake API, no key); stress.py for long-run error hunts; skyspeed.py for the flat map sky; loop.py for the looping flat map)
```

## Status (as of 2026-12-03)

- **Done:** Foundation epic (FND-01…07), Into space (SPC-01…10), Three-Body (TB-01…08), End of the world epic (END-01…07: new cycles, ruins, nuclear winter, runaway warming, engineered plague, supervolcano and asteroid, seed vaults and libraries), AGI takeover epic (AGI-01…06: machine autonomy meter, reactions by character, caretaker ending, war against the machines, the merge, the grey spread), Star voyages epic SV-01…07 (chronicle ship lines or a settled star's dot open a one-ship lens or the world's close-up; ship on its way; voyage log and ship card; named new worlds; events marked on the path; night lights that grow with each colony; big old colonies send ships of their own from star to star), WE-01 the dying Sun (swells and reddens over its countdown, amber sky, extra heat; certain by 40,000 CE), WE-02 planet engines (built only in peace, blue jets; the Long Voyage needs them all), WE-03 the journey (the world leaves its orbit, freezes, peoples live under the ice, the Jupiter pass), WE-04 arrival or loss (A New Sun or Lost in the Dark) — the Wandering Earth epic is complete — and ASC-01 mind upload (cities go dark, data centres), ASC-02 nature reclaims (uploaded land rewilds, dark towns grow over), ASC-03 the holdouts (refusers break away; war or uneasy peace) — the Ascension epic is complete — GDN-01 the Garden path (peoples choose to stay small; towns shrink to gardens) and GDN-02 the Garden ending (its own epilogue) — the Garden epic is complete — SIL-01 discovery of the ruins (dead civilisations marked in the galaxy) and SIL-02 fear or urgency (stances shift other futures) — the Great Silence epic is complete — OCC-01 the landing (Hevari seed towers grow into colony cities; the Landing event), OCC-02 the land turns strange (alien ground spreads, crops fail, can be cleared), OCC-03 the reservation (every people moved onto one walled strip, villages only, patrols overhead), OCC-04 collaborators, rebels and smugglers (stances by character, the Hidden Cache, the Sabotage event), OCC-05 a client species (levies of workers and soldiers sent off-world, human ships under the Hevari banner in violet, Hevari labour worlds, mutinies that tear the banner down), OCC-06 four endings (Liberation, Assimilation into the Halveri, The Zoo, Exodus by a hidden ark) — the Occupied Earth epic is complete — and SIM-01 peoples notice you (the player's acts are counted as signs from nowhere; peoples with records see a pattern, then suspect a hand behind history) and SIM-02 messages to you (peoples that suspect a hand write to you: pleas naming the disaster, thanks for gifts, offerings, questions, threats) and SIM-03 answering (reply to each message: grant, command or refuse; trust earned by granting and kept promises, lost by ignoring, refusing and broken promises; resisting peoples weaken your events and tear out what you place) and SIM-04 breaking out (during the Watcher peoples break for the edge of their world or ask to be kept; endings Beyond the Glass and Remember Us, whose epilogues hand you the world's own code) — the Simulation reveal epic is complete — and SPE-01 new branches of humanity (ocean folk, engineered, uploaded split off peoples; colony peoples become Mars-born or Moon-born; each drawn its own way) and SPE-02 needs and conflicts (energy, data, air and water drive trade, rivalry and wars between branches) — the Speciation epic is complete — and NGT-01 the forecast (a named scholar foretells the dark age; countdown in the panel and header; peoples believe or deny it) and NGT-02 archives (built by believers or placed by you; the survivors set a dark age of 1,000 to 30,000 years, the year jumps by it and archive-keepers begin again in a later age) — the Long Night epic is complete — and GEO-01 dimming the Sun (a reaction to heat, an event and a future: the veil cools the world, monsoons fail, the sky turns pale) and GEO-02 overshoot (stubborn sprayers, ice spreading from the poles that feeds itself, peoples fighting it, Thaw the World, Snowball Earth or a reversal) — the Geoengineering epic is complete — and FC-01 the invitation (a galactic community greets humanity only after a long peace once a people reaches Type I; peoples welcome, hold back or refuse; war breaks it off) and FC-02 probation and uplift (gifts of knowledge to welcoming peoples; any war on probation means Quarantine, a kept probation Among the Stars) — the First contact epic is complete — and IMM-01 life extension (an ageless elite; fewer births and deaths; riots) and IMM-02 stagnation and revolt (progress slows, the young revolt: reform or an ageless empire; the Ageless Empire ending or the Reform) — the Immortality epic is complete — plus many UI requests (see CHANGELOG).
- **Done too:** FND-08 balance and test pass (fate coverage over many natural worlds, Garden / Long Night / Dimming the Sun balance, frame time of every view; see CHANGELOG 113).
- **NAR-01 chronicle narrator** (AI narration epic) is Done in the game and tested end to end against the real proxy code with a fake Workers AI binding. The proxy uses Cloudflare Workers AI on the Free plan (10,000 Neurons a day, about 125 stories with the default Llama 3.3 70B; past that it answers `daily limit` and the game waits for 00:00 UTC; never billed while the account stays on the Free plan). It is **not deployed** yet (needs the owner's Cloudflare account: `npx wrangler login && npx wrangler deploy` in `narrator/`; then put its address in `NARR_URL` or in the Narrator dialog). The narrator is off by default and never sends anything while off.
- **Next:** the Travel and exchange epic (TRV-01…05) is Done: peoples set their own borders by politics and character, travellers cross them with goods, knowledge, culture and trouble, and the player only nudges through events. New work comes from the user. All tickets are in `tickets/tickets.xlsx` with descriptions, "done when" criteria and dependencies.
- Several later epics already have placeholder behaviour: each future starts, has reactions, a countdown and an ending text (see `FATES` and `ENDINGS`). Their tickets replace placeholders with real content, the way TB-01…08 did for the Three-Sun Signal.

## Hard rules and user preferences (keep these)

1. **One file.** Keep the game in `index.html`. No frameworks, no build, no external JS. Fonts: Marcellus (display), IBM Plex Sans Condensed (body), IBM Plex Mono (numbers). Theme: dark obsidian and bronze; futures use violet `#a593f2`.
2. **Do not change the map type.** The user explicitly decided to keep the side-view strip + globe + solar system + galaxy zoom chain as it is.
3. **Info on the map opens with a RIGHT CLICK** (contextmenu), only when zoomed in close (`TIP_ZOOM = 1.3`) — except objects in orbit, which can be right-clicked on the curved globe/orbit views (`orbitTarget`); in the solar-system view a LEFT click on the Sun, the Moon or a planet opens its close-up (`focusBody`) — only on an actual object (building, person, vehicle, animal, tree, ship, element, deposit…). No hover tags. Left click places tools / selects / drags.
4. **City info** is the small **i** button on each city label (click, not hover).
5. **Toolbox and panels:** show only the name, with an **i** button for details (hover or click shows a popover).
6. **Normal cursor** on the map (no grab hand, no crosshair).
7. **British spelling** ("civilisation", "colour"). Plain, readable chronicle text. Real names from the Three-Body Problem / Wandering Earth are NOT used in-game: use original names (e.g. the Hevari of Hevar) and mark tickets "inspired by".
8. **Every saved structure must be sanitised on load** (`sanitizeWorld`, `sanitizeFates`, `sanitizeCustom`). Old saves must keep loading.
9. **Expose new systems on `window.__aoh`** so the headless tests can drive them.
10. After finishing a ticket: test (including **"real data" runs**: natural worlds with nothing forced), publish, set the ticket to Done in the tracker, and report briefly. The user often asks for several tickets in one go ("run the next 5 jobs and test").

## Working loop that has worked well

1. Mark the ticket **In progress** (tracker column E).
2. Read the relevant code section (use the `/* ---------- section ---------- */` markers; `grep -n`).
3. Patch `index.html` with small, exact string replacements (a Python script that asserts each `old` string occurs exactly once is safest; the file is large).
4. Syntax check: `node -e "const s=require('fs').readFileSync('index.html','utf8'); new Function(s.match(/<script>([\s\S]*)<\/script>/)[1])"`.
5. Test: a focused script for the feature, `tests/realrun.py` with a summary JS for natural worlds, then the regression set (`tests/run2.py`, `tests/saves.py`, …). See `docs/TESTING.md`.
6. Look at the result visually once (a composite screenshot) when the change is visual.
7. Publish, update the tracker, report what was built, what the tests showed, and what's next.

## Gotchas

- `W.chron` is capped at 260 entries: counting chronicle lines in long runs undercounts. `W.hist` holds the whole story (oldest first, up to 5,000 lines).
- `#modal` is moved into `#stage` while in full screen (`openModal`), so dialogs show in real full screen.
- The clock runs fast in the Galactic Age (~30 years per sim second), so countdowns read in thousands of years late in the game.
- An epilogue modal can open at any time in long runs and block clicks; tests close it (see `run2.py`).
- Clicking toolbox tabs scrolls the page; tests that click the map should `scrollTo(0,0)` first.
- `STARS` is the backdrop star list; voyage targets are `XSTARS`.
- Futures marked `manual: true` (the Three-Sun Signal) end themselves; the engine does not end them by span.
- Saved years run from −200,000 (the first fire) to 1e6: use `-2e5, 1e6` as the bound for any year you sanitise (a −60,000 bound once moved prehistoric saves forward in time).
- A world keeps running after an ending (and under the machines' care): gate a future's own mechanics on the future being active, not on `!F.ended`, and close futures with `fateHalt` when history stops. `tests/fullnat.py` + `tests/saveeq.py` catch these in natural runs.
- In the solar/galaxy views (`sysK() > .3`) labels, floaters, war badges and orbit clutter are hidden on purpose.
- Plain headless Chromium draws canvas with SwiftShader (software): measure frame time with the GPU flags in `tests/frames.py`, never plain headless.
- `W.ages` (NAR-01) points into the whole story by line number (`histLost` + index). If you change what `eraUp` or `riseAgain` write to the chronicle (era lines, the rise line, the dark years), old saves rebuild their ages from those lines (`agesFromHist`): run `tests/narnat.py`, which compares the two on natural worlds.
- A future that begins after the world's first ending cannot reach its own ending. Natural runs use `Math.random` (a seed fixes only the land): judge balance by counts over many worlds (`tests/fatecov.py`).
