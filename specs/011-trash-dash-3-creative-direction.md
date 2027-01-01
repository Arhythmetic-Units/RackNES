# Trash Dash 3 Creative Direction

Give two raccoons and two foxes a city to raid before garbage day. Choose a
route across the rooftops, chase the flying garbage trucks and bring
color back to eight districts before dawn.

Status: IN PROGRESS

Created: December 31, 2026

## Goal

Make the leap from [Trash Dash](../demos/trash-dash/README.md) to a map
the players can change. The first game has nine courses, three bosses and
45 jukebox selections. For the sequel, let players see the boss ship from
the start, decide how to board it and hear which route they took.

**The Midnight Pickup** follows Crumbs on his first night out in
weeks. Lint starts a fight with a red sock. A passing truck swallows
it. The two friends raid the market, share a green apple in silence
and steal a sink full of violets. By the last district Crumbs is the
one knocking on Lint's bin. There is no countdown.

## Title Cookie Chase

January 1, 2027. Both titles use the same 128-frame cookie chase in
[snack.s](../demos/trash-dash/snack.s). Cork, Lint and Bolt cheer below
Crumbs on the sequel's title screen. Earlier bundled snapshots open at
the title because the menu code and sprite banks moved.

Rebuilt both games with their README commands. The original ROM stayed
byte-identical. Reviewed the chase, bite, hop and floating heart in
headless RackNES. The Solo and Co-op checks in `make -C tests` cover
the whole loop and the eight-sprite scanline limit.

## In-Game Counters And Results

January 1, 2027. Carry the menu lettering and button labels into both
games. Back the counters with dark tiles and match the sequel's street
markers to the map. Stack the clear check, clock and Select prompt.
Move the sequel's results and prize between three positions so both
runners remain visible. Game over shows the next available actions.

Rebuilt both ROMs with the commands in their READMEs. Matched the
bundled CRCs `3205B738` (32-course campaign) and `3132E27A` (sequel).
Reviewed emulator captures of both HUDs, finishes and game over screens.
The solo sprint cleared 32 courses in 21,521 video frames. Shifted one
sequence of co-op inputs a frame earlier on course 91. The sequel's
55-course sprint finished in 44,818 frames with 43,113 movement updates.
Both `make -j4` and `make -C tests -j2` passed, including checks for the
clock digits, game over sprites and all three co-op panel positions.
No physical console or interactive Rack session was used.

## Title Screens And Menus

January 1, 2027. Share the map alphabet, button labels and divider lines
across both titles, jukeboxes and the runner picker. Keep the moving
mascots and mark Solo and Co-op in place. Use a spare 1 KiB sprite page
in each game for the pause menu. Each action fits eight sprites on one
scanline. Show Retry only for solo play. Select returns to the original
title or the sequel's city map.

Rebuilt with `python3.11 demos/trash-dash/build.py` and
`python3.11 demos/trash-dash-3/build.py`. Repeat builds matched each
other. The headerless CRCs are `A89DACD2` and `B47F9DA8`. Older bundled
snapshots restart at the title. Reviewed emulator captures of the titles,
jukeboxes, lineup and pause controls. Compared both animation frames of
all eight maps against the previous build. The solo and co-op sprints
finished in 6,684 and 44,818 frames. Both `make -j4` and
`make -C tests -j2` passed, including the pause sprite and mute checks.
No physical console or interactive Rack session was used.

## Map Captions And Classic Prompts

January 1, 2027. Give all eight districts a mixed-case pixel alphabet,
separate status and controller rows, and numbered markers for stops such
as F1 and F2. A closed road names the destination and its requirement.
Draw a lit rail at the jump limit on truck decks, including The Hamper.
Raising the limit changed the timing of the sprint. Keep the jump arcs.

Share the two-line prompts with the original game. Place two power-ups
per course with at least one screen between them, down from 35 to 18
overall. The original now teaches Burger and Feather in Clover Run and
Soda and Trash in Quartz Mine.

Built both cartridges with Python 3.11 and ca65. Headerless CRCs are
`BE2AD410` for Trash Dash and `2874CEFE` for Trash Dash 3. Older bundled
snapshots restart at the title. Checked all nine original entrances and
four pickup prompts on each pad in the emulator. Both original replay
routes finished with four lives. Verified 220 open and 196 blocked road
directions across the eight maps. The solo and co-op sprint scripts
finished in 6,684 and 44,818 video frames respectively. The Rack build
(`make -j4`) and regressions (`make -C tests -j2`) passed. Checks were
headless, with no physical console or manual Rack session.

## Den And Pickup Hints

January 1, 2027. A pulsing star and the existing arrow mark the den.
Use the same position and landing checks for the two-line prompt and
the door. Either runner can trigger it. Give Select priority for the
clock and age pickup hints during gameplay so they cannot outlast
Trash Mode when the clock is up.

Cut the 99 streets from 200 form pickups and 104 bags to 100 forms
and 42 bags. Keep both Tin Roof practice spots and allow at most one
bag per street. Verify at build time that any two pickups have at
least a screen between them. Boss protection and Bin Shield still
follow their existing rules.

Rebuilt with `python3.11 demos/trash-dash-3/build.py` (headerless CRC
`E804BAD9`). Earlier bundled saves restart at the title. Checked all
16 entrances and all six pickup prompts on both pads by positioning
runners in the emulator, then sending controller input. Reviewed the
rendered captions. The [controller replays](../demos/trash-dash-3/README.md#build-and-replay)
show the Tin Roof prompt at frame 900 and the den at 1,020, all three
Sock Hop stars at 1,140 and Neon Market by 4,440.

The [individual checks](../demos/trash-dash-3/README.md#two-player-course-checks)
cleared all 99 streets with Bin Shield off. The first full replay
caught a frame boundary between publishing the win and entering the
ending. Moved the win event after the mode change. This was the sole
ROM change after the course sweep. The final [sprint](../demos/trash-dash-3/README.md#speedrunning)
passed with 55 clears in 44,818 frames and no team retry. Rechecked
the den replay and both pads on the final ROM. The Washday 1,500-frame
save and restore, `make -j4` and `make -C tests -j2` passed. Rebuilding
the original with `python3.11 demos/trash-dash/build.py` produced the
same bytes. Testing was headless, with no Rack UI or phone session.

## Road Visibility

January 1, 2027. The runner could hide the lock above Sock Hop.
Use solid roads and repeat open directions below each map. Mark a
closed stretch with dots and an X. Pressing toward it now shows
the stop and the requirement while keeping the cursor in place.
Read the same campaign gates for hints, movement and map drawing.
Keep the original unlock rules and the H/L dock selection.

Rebuilt with `python3.11 demos/trash-dash-3/build.py` (headerless CRC
`15C6D254`). The previous bundled cartridge restarts at the title.
Both `make -j4` and `make -C tests -j2` passed. The permanent Washday
regression reads rendered captions and checks the barrier before and
after a den rescue. Inspected the junction and Button Box hint in
RackNES captures. A separate local emulator sweep set progress flags
and sent D-pad input across all eight districts. It checked 220 open
directions and 196 blocked approaches for barriers and hint captions.

The [Washday replay](../demos/trash-dash-3/README.md#build-and-replay)
reached Neon Market by frame 4,440 and the 1,500-frame save and restore
passed. The [co-op sprint](../demos/trash-dash-3/README.md#speedrunning)
still finished 55 courses in 44,999 frames with the same inputs.
Checks were headless. No phone, physical console or Rack UI session.

## Speedrunning Pass

January 1, 2027. Give both games a faster diagonal dive that spends
the air dash. A late jump can chain off the landing. The course clock
counts one tick per team movement update, carries through retries and
stops on clear. Players can inspect the split or skip the celebration.

Randomized solo and co-op play exposed a signed overflow at high speed,
a lost jump on moving pads and missed Start presses in the first game.
After the fixes, 252 short FCEUmm trials across both games recorded
7,602 dives with no observed reverse steps or lingering dashes. Seeds
were 100 times the course number plus trial 1–6 in the original or
1–2 in the sequel. Only 85 trials finished within 1,100 frames.
All 80 single-frame Start taps on frames 11 through 90 registered.

Rebuilt with `python3.11 demos/trash-dash/build.py` and
`python3.11 demos/trash-dash-3/build.py`. Headerless CRCs are
`A2C45C4D` and `26A36523`. Older bundled saves restart at the title.
The Rack build (`make -j4`) and sanitizer suite (`make -C tests -j2`)
passed. Checked the following in headless RackNES.

-   The [solo sprint](../demos/trash-dash/README.md#speedrunning)
    cleared nine courses in 6,684 video frames from boot versus 8,509
    with `clear.txt` on the same ROM. Active ticks fell from 7,569 to
    6,486. Skipping results also saved time.
-   The [co-op sprint](../demos/trash-dash-3/README.md#speedrunning)
    cleared 55 courses in 44,999 frames from boot with Bolt and
    Cork. Neither sprint lost a team life.
-   All 99 [individual course checks](../demos/trash-dash-3/README.md#two-player-course-checks)
    cleared with Bin Shield off. Changed the runner and jump timing
    for courses 41 and 98. These checks allow retries.
-   Replayed the original solo, co-op and den scripts, Washday Row and
    Sock Hop. The 1,500-frame Washday save and restore passed. Inspected
    rendered splits and the Neon Market transition. No interactive
    Rack session or physical console test.

## Street Power-Ups

January 1, 2027 UTC. The [original game](../demos/trash-dash/README.md#secrets-and-power-ups)
and [the sequel](../demos/trash-dash-3/README.md#power-ups) split the
mushroom abilities between a burger, soda and feather. Give the burger a
belly flop and reserve the shared four-second rush for trash bags. Tin
Roof introduces ceiling grip and wall jumps. The runners keep their own
handling. A hit costs the equipped upgrade before it costs the belly.

Rebuilt with `python3.11 demos/trash-dash/build.py` and
`python3.11 demos/trash-dash-3/build.py`. Headerless CRCs are `A17412B2`
and `809CA90A`, respectively. The new bundled identifiers start earlier
patches at the title screen to avoid resuming at obsolete program
addresses. Existing Genie assignments keep their indices.

All 99 [two-player course checks](../demos/trash-dash-3/README.md#two-player-course-checks)
cleared in RackNES with retries and Bin Shield off. The old Washday
inputs stalled at Steam Press after the burger lost the double jump.
The updated [controller replay](../demos/trash-dash-3/washday.txt)
reached Neon Market by frame 4,440. The 1,500-frame save and restore
passed. Sock Hop still awards all three stars and an extra life in
1,140 frames. Both 8,580-frame original game replays reached the ending
and the den replay earned its fifth life. The macOS plugin build
(`make -j4`), sanitizer checks (`make -C tests -j2`) and `git diff --check`
passed. Coverage includes both players breaking boards in one frame.
Reviewed emulator captures. No manual Rack session or physical NES test.

## Mixed Lineup

January 1, 2027 UTC. Built the character preview with
`python3.11 demos/trash-dash-3/build.py` against the Rooftop Chase
sources. Headerless CRC `DC2FC917`. The selection portraits double the
same 16-pixel faces used by the runners. Verified all 16 ordered pairs
with and without Bin Shield in FCEUmm. Automated co-op runs cleared
all 99 courses with retries. The only differences outside CHR were
in the character selection nametable. No physical NES test.

## Rooftop Chase

January 1, 2027 UTC. Headerless CRC `0646AC5A`. The title, lineup and
street sprites use the [original raccoon](../demos/trash-dash/art.py).
Each player gets a round belly with a mushroom or during Trash Mode.
Both sizes use six body sprites and the same collision probes.

The streets now hold 527 cookies, down from 1,655. Sock Hop has seven.
Stars and enemy placements are unchanged. A short pennant rises and
turns red on the first crossing. Both states sit above the crowded
ground row. A high jump at the tall flag still pays five. The winning
runner slides down the pole during a 64-frame payout. Keep the partner
on their own platform and leave the four-raccoon lineup for the endings.

On macOS, `python3.11 demos/trash-dash-3/build.py`, `make -j4` and
`make -C tests -j2 BUILD=.build/audio SANITIZERS=` passed. The new
two-player test initially caught the low pennant being culled beside a
walker and mushroom. Verified both positions after raising it, both
powered bodies on the pole, the shared payout and the map return.
The [controller replays][replay] passed, including a 1,500-frame save
and restore. Reviewed captures of the title, lineup, checkpoint and
finish. All 99 individual co-op clears passed with retries in RackNES
and FCEUmm. A continuous two-player FCEUmm run reached First Light
after 55 clears at frame 63,400. No physical NES or interactive Rack
session was tested.

## After Rain

January 1, 2027 UTC. The preceding build had headerless CRC
`D23C0FC9`. Crumbs narrates for every playable raccoon. Each district
gets three lines, on arrival, after the first clear and at the truck.
That first clear lifts the blue tint from the streets. Stars replace
notes and optional flags unlock After Rain. Keep the score and jukebox
independent of the story.

The macOS build and regression suite passed with `make -j4` and
`make -C tests -j2 BUILD=.build/audio SANITIZERS=`. Two runs of
`python3.11 demos/trash-dash-3/build.py` produced identical ROMs.
All 114,688 bytes of track data match the previous build. The RackNES
Sock Hop replay collected all three stars. Washday reached four clears
and the 1,500-frame save and restore replay passed.

Local controller harnesses cleared all 99 courses individually in
co-op with retries in RackNES and FCEUmm. A continuous FCEUmm run
reached First Light after 55 clears at frame 60,055. Reviewed title,
map and ending captures. For After Rain, the harness set all eight
flags before beating the final captain. No physical NES or interactive
Rack session was tested.

## Final Cartridge Review

January 1, 2027 UTC. The earlier build had headerless CRC
`6F6CF592`. Its 512 KiB PRG and 256 KiB CHR use NTSC MMC3. A second
build produced identical bytes. Music banks and drum samples match
`2edf2ae`.

-   Each district now identifies a missing instrument and gives clues
    during the chase, boarding and return. The Collector joins the
    parade on a bin drum. Reworked the jukebox, pause prompts and both
    endings. Reproduced the split faces at the bell and reserved page
    91 for all four complete dancers. The regression checks both poses.
-   Reviewed the opening, escalation and landing of challenges using
    [Mark Brown's level design analysis](https://wnhub.io/news/game-design/item-11856).
    Checked all 99 layouts and 297 note placements. Moved 17 notes on
    13 courses and widened three Root Canal passages to two tiles.
-   Replaced gameplay status polling with an NMI frame latch. Paired
    sprite writes preserve capacity for the visible runners. Controller
    reads compare adjacent samples and fall back to the previous input
    if four polls disagree. See [controller reads](https://www.nesdev.org/wiki/Controller_reading_code)
    and [sprite evaluation](https://www.nesdev.org/wiki/PPU_sprite_evaluation).

### Final Validation

Ran `python3.11 demos/trash-dash-3/build.py`, `make -j4`,
`make -C tests -j2 BUILD=.build/audio SANITIZERS=` and `git diff --check`
on macOS. The [replays][replay] cleared Sock Hop with three notes,
reached Neon Market with four clears and passed a 1,500-frame
`--replay-roundtrip` with `washday.txt`. Checked the opening with all
four solo choices and all 16 ordered pairs.

The [two-player checks](../demos/trash-dash-3/README.md#two-player-course-checks)
cleared all 99 courses with Beat Shield off. Each run used Start Course
at selection, then controller inputs. Eleven courses needed different
input patterns from the previous script. The README records the working
patterns. A local FCEUmm build (`dac51b8`) independently cleared all 99.
In a separate controller-only FCEUmm run, Crumbs and Cork reached
First Light through all eight districts and 55 clears, including retries
and continues. Tested Full Parade by setting all eight float flags
before the ending transition after beating The Last Pickup.

Local RackNES diagnostics recorded 94,405 uninterrupted gameplay
updates across the successful co-op routes. Rendering resumed during
blanking in all sampled updates. The maximum from the DMA callback to
render enable was 1,564 CPU cycles. There were 88 intervals longer
than 40,000 cycles, including 35 on Street Sweeper. A separate test
injected 2,449 extra serial reads across courses 1, 39, 76 and 99 with
no wrong pad values at the input handoff. These were emulator probes.
No physical NES, interactive Rack session or continuous full-secret
playthrough was tested. The historical design checklist below includes
optional checks outside this pass.

## The Midnight Crew

January 1, 2027 UTC. Cartridge `8DB27BCE` shows movement abilities
and a float control hint in place of the musical roles and instruments.
Repeated the build and regression commands below successfully. Checked
solo and co-op replays through the lineup, including both flags on Lint.
The co-op replay reached the map at frame 300.

January 1, 2027 UTC. The **SELECT RACCOON** backdrop in `2127A5CB`
looks across Washday Row. A shooting star travels above the flags.
Repeated the build and regression commands below successfully. Checked
12 solo and co-op replay frames, including two flags on the same row.
All stayed within eight sprites per scanline. The map at frame 300
matched the previous build pixel for pixel.

January 1, 2027 UTC. Renamed the lineup heading to **SELECT RACCOON**
in cartridge `0DDE06AB`. Repeated the build and regression commands
below successfully. In a two-player replay, only the heading changed
at frames 60, 120, 180 and 240. The map matched at frame 300.

January 1, 2027 UTC. The [cartridge][play] has headerless CRC
`7C4F7EA5`. The four existing slots now belong to Crumbs, Cork,
Lint and Bolt. The lineup shows each musician’s instrument and
specialty. Six [paired sprite pages](../demos/trash-dash-3/band.py)
cover both player orders and duplicates. Faces and feet animate
independently. Shields use an overhead sparkle in solo and co-op.
Compared the score, DPCM samples, terrain and map tables with the
previous crew build byte for byte. All matched.

Ran `python3.11 demos/trash-dash-3/build.py`, `make -j4` and
`make -C tests -j2 BUILD=.build/audio SANITIZERS=` on macOS. All passed.
Used [controller replays][replay] in Sock Hop for four solo choices
and 16 ordered pairs. Checked the selected slots and six body tiles
per runner at frames 120, 180 and 240. Co-op captures stayed within
eight sprites per line. The 3,720-frame replay reached Neon Market
and the 1,500-frame restore check passed. The two-player runner cleared
courses 1, 21, 39 and 99 without retries. No full campaign rerun,
interactive Rack session or physical NES test for this artwork pass.

## Crew Selection Pass

January 1, 2027 UTC. The [cartridge][play] has headerless CRC
`DD5A4D67`. The [lineup](../demos/trash-dash-3/lineup.py) shows all
four portraits and specialties at once. Opposing flags let two players
choose the same runner. When only one player has confirmed, the footer
identifies the pad that still needs to press A. Two spare graphics pages
hold the prompts, flags, Beat Shield switch and music-driven meters.

Ran `python3.11 demos/trash-dash-3/build.py`, `make -j4` and
`make -C tests -j2 BUILD=.build/audio SANITIZERS=` on macOS. All passed.
Checked filtered solo and duet captures through map entry. Regression
checks cover both players on Gray, the eight-sprite scanline limit and
changing a confirmed choice. The [replays][replay] reached Neon Market,
passed the restore check and cleared Sock Hop in two-player mode at
frame 667. Level and score data matched the title build byte for byte.
No interactive Rack or physical NES test for this pass.

## Title Screen Pass

January 1, 2027 UTC. The [cartridge][play] now has headerless CRC
`0F48F6E4`. The [title artwork](../demos/trash-dash-3/sleeve.py)
pairs the Arhythmetic Units patch points and waveforms with Gray
scratching two cookies. The music clock drives the meters, paws and
head bob. Gray winks at the end of the phrase. A title-only sprite
bank holds both expressions and the player count lamps. The level,
score, sample and district map data matched v5 byte for byte.

Ran `python3.11 demos/trash-dash-3/build.py`, `make -j4` and
`make -C tests -j2 BUILD=.build/audio SANITIZERS=` on macOS.
The suite passed, including the mask rows and both player selections.
Checked filtered title captures at frames 60, 300 and 892 with idle
input. Each used at most eight sprites per scanline. The [replays][replay]
reached Neon Market at frame 3,720 and passed the 1,500-frame restore
check. The two-player Sock Hop run cleared at frame 667 without a retry.
No interactive Rack session or physical NES test for this pass.

## Fifth Cartridge Pass

January 1, 2027 UTC. The [fifth cartridge][play] has headerless CRC
`2CC94456`. CV Genie still recognizes all four earlier builds. Compared
the score banks, DPCM samples and map screen tables to v4 byte for byte.
All matched. No changes to RackNES emulation.

-   Retained the first three streets and authored the other 96 in Start
    Course order. Each plan sets the ground, platforms, enemy positions,
    cookie trails and optional springs and bags. A one-line hint describes
    its central challenge. The compiler checks unique collision layouts
    independently of decorations and enemies, keeps encounter counts,
    checks spring clearance and places three notes per street.
-   Introduced sticky pavement, upper-lane winds, opposing currents and a
    pollen-assisted descent. District platforms include market awnings,
    paper envelopes, ice, leaves and striped deck plates.
-   Ran the [build and replay commands][replay] on macOS with Python 3.11.
    `make -j4`, `make -C tests -j2 BUILD=.build/audio SANITIZERS=` and
    `git diff --check` passed. The 3,720-frame replay reached Neon Market
    with four clears. Sock Hop collected all three notes in the 1,140-frame
    replay. The 1,500-frame `--replay-roundtrip` check passed.
-   Ran the [two-player checks](../demos/trash-dash-3/README.md#two-player-course-checks)
    in parallel with separate emulator instances. All 99 cleared without
    Beat Shield, 83 on their first attempt. The others used 20 retries in
    total. A local instrumented run matched all 99 clear frames. Sampled
    83,618 gameplay frames with no over-budget PPU rows or player-body
    culls. In 195 frames the scheduler omitted at least one tile outside
    the usual effects and accessories. Occasional flicker remains possible.
    Reviewed a capture sheet of all streets. These runs cover individual
    clears, not every route, note or crew combination. No physical NES or
    interactive Rack session.

## Fourth Cartridge Pass

January 1, 2027 UTC. The [play candidate][play] has headerless CRC
`D2FDB2B2`. CV Genie retains the three earlier IDs. Compared the 14
score banks and DPCM sample area byte for byte against the third build.
Both matched. No emulation changes.

### Design And Rendering

-   [The SMB3 opening](https://www.mariowiki.com/World_1-1_(Super_Mario_Bros._3))
    builds toward flight. [Game Maker's Toolkit](https://www.youtube.com/watch?v=dBmIkEvEBtA)
    analyzes how platformers introduce and develop a mechanic. Sock Hop
    now introduces jump height with short cookie arcs, four walkers and
    a continuous floor. Tin Roof and Lint Trap teach staircases and
    springs separately. The 23 displaced encounters moved to optional
    routes. This supersedes the original per-course count target for
    those streets while retaining the campaign totals.
-   Reduced cookie density, kept recovery space near flags and staggered
    the busiest waves across decks. In the heaviest streets the spring
    clearance used to force multiple enemies onto the same ground row.
-   The [NES technical FAQ](https://www.nesdev.org/NESTechFAQ.htm)
    describes flicker under the eight-sprite limit. Following the
    [NESdev discussion of cycling](https://forums.nesdev.org/viewtopic.php?t=25819),
    rotate which street column gets priority without reordering contacts.
    [The scheduler](../demos/trash-dash-3/scanlines.s) checks each row
    before DMA. It reserves player poses first and yields HUD space when
    a runner or projectile crosses the counters. Two runners, a three-tile
    captain and a one-tile counter pad can share a row. Solo keeps the
    larger captain. Temporary protection flashes colors.

### Validation

On macOS, ran the [build and two replays][replay], `make -j4`,
`make -C tests -j2 BUILD=.build/audio SANITIZERS=` and `git diff --check`.
The regression suite includes a PPU snapshot with both runners and a
saturated row. The 1,140-frame replay earned three notes, a sixth life
and a clear using only Right and A during play. Washday reached Neon
Market with four clears at frame 4,020. State restoration passed with

```shell
DYLD_LIBRARY_PATH=../.. tests/.build/audio/racknes --replay-roundtrip \
    demos/trash-dash-3/TrashDash3.nes build/trash-dash-3/rcround 48000 1500 \
    demos/trash-dash-3/washday.txt
```

A local headless RackNES harness selected individual courses via Start
Course and sampled the PPU sprite table at completed frames during play.
The full stress harness and captures are local build evidence. The two
controller replays above and the focused regression are tracked.

-   All 99 solo courses cleared without Beat Shield, including retries
    with different runners. Reviewed the contact sheet for all 99.
-   Tested courses 1, 29, 39, 42, 45, 46, 55, 56, 63, 80, 84, 86, 88,
    90, 91 and 95 through 99 in co-op. Used synchronized inputs,
    staggered jumps and a second runner reversing direction. With Beat
    Shield all 60 runs cleared. The previous ROM exceeded eight sprites
    on at least one visible row in 6,021 of 55,190 frames including
    the HUD. The candidate did so in zero of 56,413 frames.
-   Without Beat Shield, 32 of 40 co-op runs cleared. Another 12 of 18
    runs cleared on courses 55, 56 and 91 using different runners and
    timings. Every selected course had at least one unassisted clear.
    No over-budget rows or scheduled player-body omissions appeared in
    the combined 138,289 co-op frames. Sprite pressure still caused
    occasional enemy and effect omissions. A clean scanline count alone
    cannot prove that every object stays visible or every frame runs at
    full speed. No interactive Rack session or physical NES test.

## Third Cartridge Pass

January 1, 2027 UTC. The [third cartridge][play] has headerless CRC
`61A6BFF6`. CV Genie retains the earlier IDs. All 112 arrangements and
the DPCM drum samples match the second cartridge byte for byte.

-   Replaced the truck with eight neighborhood landmarks. Animated plants,
    ducks, laundry, footbridges and riverbanks give the routes local detail.
    Enemy poses emphasize eyes, silhouette and visible hazards.
-   Added three shared gold notes per course, with progress that survives
    retries. Remixed high routes, springs and terraces. Added recovery bags
    in Incinerator after repeated losses on the approach.
-   Jump to ring the bell for one, three or five cookies. The crew dances
    at the finish. Finding all three notes earns a life up to the cap.

Checked on macOS with the Rack tree and cc65 tools available.

```shell
python3.11 demos/trash-dash-3/build.py
make -j4
make -C tests -j2 BUILD=.build/audio SANITIZERS=
DYLD_LIBRARY_PATH=../.. tests/.build/audio/racknes --replay \
    demos/trash-dash-3/TrashDash3.nes build/trash-dash-3/wash 48000 4020 \
    demos/trash-dash-3/washday.txt
git diff --check
```

Build and regression checks passed, including simultaneous note pickup,
the high bell reward and a 1,500-frame state round trip. The Washday replay
reached Neon Market with four clears. A local headless RackNES controller
harness cleared all 99 courses individually using Start Course without
Beat Shield, with retries and different runners. A separate continuous run
with Beat Shield reached First Light at frame 57,422. Reviewed captures
from all eight maps and all 99 courses.

In a sample of 106,712 gameplay frames, 116 exceeded the eight sprites
per scanline budget below the HUD even when discounting cosmetic effects.
Occasional clipping remains possible. No physical console or interactive
Rack session, exhaustive co-op run or full 297-note run was performed.

## Second Cartridge Pass

January 1, 2027 UTC. The [revised game][play] has headerless CRC
`8F69B866`. CV Genie recognizes both builds. The ROM uses the same MMC3
board and the RackNES emulation core is unchanged.

-   Stationary cookies use background tiles. Collection and magnet pickup
    queue tile removal for vertical blank. Compact shield poses and late
    tails give enemies priority. Reworked the opening jumps, spring
    clearance, checkpoint landings and lanes for dense waves.
-   New animated DJ cover and eight street maps. Walk between open stops
    with the D-pad. Select cycles unlocked districts. Clues change with
    clears. The generator checks connectivity and direction conflicts.
-   Revoiced 112 cues around a detuned bass pair, short stabs and stronger
    percussion. Auditioned samples from the title and Sock Hop.
-   A local headless RackNES controller harness selected all 99 Start
    Course entries independently at 48 kHz. Each reached its clear event
    without Beat Shield. Runs used different crew and jump timings and
    included retries. Captured 1,787 frames and inspected a contact
    sheet covering every entry. A separate pad-only Gray run with Beat
    Shield reached First Light at frame 56,383.
-   During 98,375 sampled gameplay frames, a diagnostic counted sprite
    slots below the HUD on each scanline and inspected the most crowded
    line per frame. Only sparkles exceeded eight slots on that line in
    Sock Hop. Across the campaign 178 frames had overflow beyond tails,
    crowns and particles on that line. This is a clipping risk indicator,
    not a count of actual visible glitches. Physical NES, interactive
    Rack, full co-op coverage and the alternate ending remain unchecked.
-   On macOS, `make -j4` and `make -C tests -j2 BUILD=.build/audio SANITIZERS=`
    passed. The [3,900-frame replay][replay] reached Neon Market with
    four clears. Replacing `--replay` with `--replay-roundtrip` also
    passed the snapshot checks. Rebuilding reproduced SHA-256
    `122407dc24dd52e55947a0b5345c68c38bfa526a92ddfbecb4d3823179e8769d`.

## First Cartridge Evidence

December 31, 2026. The [standalone ROM and controls][play] target NTSC
MMC3 with 512 KiB PRG and 256 KiB CHR. The headerless CRC is `F833F9A1`.
Use [the build and replay commands][replay] for the current implementation.
The design below records the original targets.

-   The [manifest](../demos/trash-dash-3/streets.txt) covers 99 entries
    across eight districts. A local headless controller harness selected
    each entry via Start Course and observed its course-clear counter.
    A separate run using only pad inputs reached First Light at frame
    57,134. Both used Gray with the optional Beat Shield enabled.
-   On macOS, `make -j4`, `make -C tests -j2 BUILD=.build/audio SANITIZERS=`
    and `make -C manual` passed. Checked the changed manual pages. The
    48 kHz Washday replay reached Neon Market and a 1,500-frame replay
    with `--replay-roundtrip` passed. Two builds produced the same SHA-256.
-   The score uses house, two-step, liquid drum and bass, dubstep, breaks,
    deep house, juke and jungle. The build checks 112 distinct sequences.
    Rack tests step through all 112 selections and verify the cue and
    page offset. The optional Beat Shield ties protection to bar timing.
-   The game uses generated terrain, grouped enemy routines, a shared
    den layout, three boss movement patterns and moving counter pads.
    Some variants share behavior. The shipped levels do not reproduce
    every proposed machine, bespoke puzzle or enemy state transition.
    The sky uses a single MMC3 IRQ split. Additional raster experiments,
    hardware timing traces, physical NTSC testing, the full co-op matrix
    and the all-floats ending remain unverified. No interactive Rack
    session was run.

[play]: ../demos/trash-dash-3/README.md
[replay]: ../demos/trash-dash-3/README.md#build-and-replay

## Implementation Handoff

1.  Read the [course ledger](011-trash-dash-3/courses.md) for eight maps,
    56 numbered streets, 14 fortresses and every special encounter.
2.  Use the [encounter key](011-trash-dash-3/encounters.md) for the ROM
    census, behavior requirements and per-course counting rules.
3.  Prove the [hardware plan](011-trash-dash-3/hardware.md) in a small
    stress scene before producing all eight sets of art.
4.  Deliver Washday Row first. Then prove swimming in 3-1, scale changes
    in 4-6, the vertical Lift in 5, ice in 6-2, the maze in 7-9 and the
    barrage in 8-T1. Reuse those systems across the remaining streets.

Use a separate `demos/trash-dash-3/` tree with Python generators and ca65
assembly. Keep immutable course IDs independent of menu order. Store room,
exits, checkpoint, biome, music, scroll mode, terrain and keyed placements
in each source manifest. Generate a route graph, per-bank size report and
encounter audit alongside the ROM. Keep the build independent of the study.

## Reference Playthroughs

The supplied copies gave these results in the RackNES headless runner at
48 kHz. Sizes come from the iNES headers and match the file lengths.
Observations cover the opening 1,260 frames only.

| Supplied ROM | Mapper | PRG / CHR (KiB) | What the opening teaches |
| --- | --- | --- | --- |
| Super Mario Bros. | 0 | 32 / 8 | An open stretch of ground gives the player room to learn the jump. |
| The Lost Levels | 0 | 32 / 8 | A familiar starting silhouette leads straight to a raised obstacle and enemy. |
| Super Mario Bros. 2 | 4 | 128 / 128 | The first decision is who to play. A vertical drop introduces the stage. |
| Super Mario Bros. 3 | 4 | 256 / 128 | The map shows forks, obstacles and a destination together. The lower status strip survives entry into the course. |

Borrow the rhythm of the third game's campaign. Give the player a moment
to plan, a short burst of platforming and a visible consequence back on
the map. Keep the first game's immediate run-up inside each new district.
Save harder remixes for optional streets. Use the drop into a new space
for a first glimpse of the city from above.

## Select Runner

[Nintendo's series history][history] places the four-hero team in the
second game. [The third game][third] centers on Mario and Luigi. Combine
the second game's roster choice with the third game's map and Trash Dash's
simultaneous play. Support one or two controllers and four selectable
runners. Crumbs and Lint share the original raccoon mask and ringed
tail. Cork and Bolt have pointed ears, white cheeks and a solid
white tail tip. Keep those markings visible through the power-up poses.

Use [the original physics](../demos/trash-dash/physics.s) as the baseline.
These are proposed starting values. Horizontal caps use 32nds of a pixel
per tick and vertical impulses use sixteenths. Negative values launch up.

| Runner | Readable silhouette | Run cap / jump | Advantage and cost |
| --- | --- | --- | --- |
| Crumbs | Rounded ears and white cheeks | 96 / -90 | Balanced reference. Keep the original five-unit release brake. |
| Cork | Upright ears and bottle cap | 96 / -100 | Clear high shelves. Brake by three units on release and allow extra landing room. |
| Lint | Flower clip, fan tail | 88 / -90 | Hold A on descent to fan the tail for 30 ticks at most, capping fall speed at 12. Slower run. |
| Bolt | Swept ears and lightning streak | 104 / -86 | Brake by eight units. Lowest jump. |

Select player count at the title. At the lineup each pad moves its own
cursor and confirms with A. B returns to the previous screen. Default to Crumbs and
Cork. Allow duplicates with separate player flags. Press Start to
accept untouched picks or confirm both pads with A first. Start
at a safe map stop reopens the lineup without changing team progress.
Keep powers on player slots. Record both choices in checkpoints and demos.

Use one collision box, six-tick jump buffer, shared swim rules and one air
dash for all. A fresh mushroom jump takes priority over a held glide.
A newspaper replaces Lint's float. Dashing ends either until landing.
Reset float time only on solid ground. Test every mandatory jump with
Bolt's height and Lint's speed, without a power-up, then replay all
four solos and ten unordered pairs. Swap leaders at doors and during
revival. A character shortcut must reconnect before the next checkpoint.

[history]: https://www.nintendo.com/my/super-mario-bros-40th/index.html
[third]: https://www.nintendo.com/en-gb/Games/NES/Super-Mario-Bros-3-279558.html

## Opening Sequence

Crumbs steals the red sock and runs along a roof between two laundry
lines. Windows blink in the apartments behind him. Start opens Select
Runner.

1.  Enter **Sock Hop** from Washday Row. Follow the cookie arcs.
2.  Clear the street to bring up the lights and find out what Lint did.
3.  Choose **Tin Roof** or **Lint Trap**. Both lead to Steam Press.
4.  Reach **The Hamper** to learn where the sock went.

## Map Rules

Each district fits on one screen. Draw streets as stitched seams in a
patchwork quilt. A button marks an open course, a sewn cross marks a
clear and a loose thread leads to a secret. Keep the district emblem,
lives and cookie count in the same lower strip during play.

```text
                   Tin Roof (high)
                  /               \
Home -- Sock Hop                    Steam Press -- The Hamper
                  \               /
                   Lint Trap (low)

Either branch -- hidden den -- Button Box -- Sock Exchange -- Peg Leg
```

-   Controller one moves one stop per D-pad press. A enters or replays.
    B previews hazards. Either player can lead in the street.
-   The first dock branch cleared sets the boarding route. After both,
    use Left or Right at the ship to choose. The ship circles until its
    gates clear. Waiting never changes access. Show open locks on the map.
-   Clear the den to unlock a flag route. Raise all eight flags to see
    After Rain. No collectible gates the next district.
-   A wipe spends one life and returns to the last flag. At zero lives,
    continue from home with cleared roads, flags and docks intact. A new
    game resets the map. Allow travel back to cleared districts.

## Captains

Each truck marks a turn in the story. The third map line appears when
the players reach it. Props in the story need no inventory slots.
Show every machine working safely once before
the captain takes control. Require three successful counters. Give each
hit one exposed window, lock out duplicate co-op hits and restore the
machine on a miss. The last column specifies the second and third phases.

| District and ship | Story | First counter | Escalation |
| --- | --- | --- | --- |
| Washday Row, The Hamper | Red sock | Bait the gull into a clothespin. | Slide the line, then obscure the bird behind a sheet. |
| Neon Market, Price Chopper | Crate of oranges | Lure a ferret cart under the stamp. | Reverse the belt, then telegraph a false stamp with an empty outline. |
| Bottle Beach, Glass Bottom | Yellow boot | Float a cork under a crab claw. | Drain one side, then alternate claws as water rises. |
| Big Bin Borough, Wide Load | Green apple | Stand on the seesaw opposite the possum and drop a tin. | Move the pivot, then catch a falling tin on the short arm. |
| Paper Heights, Late Edition | Blue envelope | Reverse a vent to blow the moth off its lamp. | Switch lamps, then blow through a moving page gap. |
| Freezer Pier, Cold Storage | Purple sled | Slide a tin into the seal's fan. | Tilt the deck, then brake the tin at a thawed patch. |
| Garden Exchange, Hanging Gardens | Violets | Lead the mantis shears into a vine loop. | Raise the loop, then water it before the next strike. |
| Daybreak Dump, The Last Pickup | Last raid | Switch polarity when the magpie lowers its magnet. | Shed armor onto the floor, then attract the plates back through the exposed coil. |

### Boarding The Hamper

Show the ship at three scales. A tiny bag cluster crosses the map. A
full hull eclipses the rooftops during the approach. On deck, laundry
slides past in the foreground while the same rooftops drift below.

The high dock drops the team on a moving line above the first fan. The
low dock starts beside the fan switch in the hold. Give both paths a
stationary landing before scrolling starts. Stop at the flag before the
cab. A retry here starts with the boss ready and the deck still.

The gull sights a player with a dotted line, snaps its wings shut and
dives. Stand beside an open pin and dash away as the wings close. The
pin traps the beak long enough for one stomp. On the second pass the
line moves. On the third, a sheet hides the gull but leaves the sight
line visible. A miss resets the pin. One player can do every step.

## Feel And Art Direction

Keep variable jumps, B to run, a fresh B press to air dash, rainbow
mushrooms, Trash Mode and shared cookies. Keep simultaneous co-op, free
catch-up and partner revival. Never require two switches at once.

Try one new move in the first district. Hold A on the way down with a
newspaper to unfold a glider. Release to fall normally. Dashing folds
the paper until landing. Put a free paper beside a vent in Button Box.
The lower path always works without it. A fresh A press still triggers
the mushroom jump. Hold through its apex to glide unless a dash has
already folded the paper.

-   Build the city from discarded objects. Stitch hems on roofs, use
    pull tabs for door handles and give every truck a different load
    silhouette. Repeat one landmark at map, street and deck scale.
-   Start with indigo roofs, peach windows and cream laundry. Use dark
    outlines and a bright top edge on solid ground. Give distant props
    less contrast. Reserve sharp flashes for threats and pickups.
-   Animate idle tails, sagging lines and bags that strain against their
    knots. Spend background tiles on the hull. Keep both runners, safe
    footing and attack warnings readable if decorative sprites disappear.
-   Review at native 256 by 240 and through RackNES's NTSC filter. Check
    both players against every backdrop with music muted and in grayscale.

## Music And Rack Performance

Keep the existing dance score. Let the map arrangements change after
a rescue. Use color and text to tell the story even with audio muted.

| Jukebox group | Selections |
| --- | ---: |
| Eight maps, each before and after rescue | 16 |
| One arrangement per numbered street | 56 |
| Eight boarding themes and eight captain themes | 16 |
| Eight hidden den themes and eight fortress suites | 16 |
| Title, prologue, Trash Mode, street clear, rescue, continue and two endings | 8 |
| **Total** | **112** |

| District | Before rescue | Returning part and visual response |
| --- | --- | --- |
| Washday Row | Clipped pulse chords leave an empty downbeat. | Noise crash snaps every sheet taut. |
| Neon Market | A dry bass walks under muted signs. | Short pulse bells light the till windows in sequence. |
| Bottle Beach | A high pulse echoes across the water. | Triangle answers from below as the bottles bob. |
| Big Bin Borough | Sparse ticks mark giant footsteps. | Short DMC thumps make the cans flex. |
| Paper Heights | Staccato pulses pass a phrase between rooftops. | A brushed noise roll unfolds the map corners. |
| Freezer Pier | Long high notes leave gaps over the ice. | Pitch-bent triangle fills wake the harbor cranes. |
| Garden Exchange | Two short calls trade places over a seed rattle. | A sustained pulse reply opens the flowers. |
| Daybreak Dump | The convoy engine masks the missing pickup. | Two pulse voices reunite above the sleeping city. |

Use playback events for map decoration alone. Trade voices between parts
in the ending to fit the five base channels. Compose original DMC
hits and give urgent gameplay cues priority over musical accents.

Give each fortress in a district its own variation on the suite. Score
special stages with district arrangements. Reserve tracks 1 through 112
in table order, then district and street order within each group. Scale
Track as `10 * (track - 1) / 111` volts. Keep stable selection at both
endpoints. Never repurpose the original game's 45-position selector.

For Washday Row, use clipped pulse chords for clothespins, triangle for
the swaying line and short noise bursts for flapping sheets. Let the high
dock bring in the upper pulse first and the low dock start with bass.
Join the same arrangement at the flag. Count both intros as one jukebox
entry with a selectable entrance. Save the long noise crash for rescue.

Keep gameplay cues audible over the score. Test a jump and pickup during
a rescue transition. Music mute and Song Speed must leave hazard timing
unchanged. Retain the title jukebox, clocked selection, replay, hold and
beat outputs. Give the sequel a separate CV Genie map. Add District,
Dock, Board Ship and Rescue so a patch can follow the journey. For
example, use Board Ship to open a noise channel and Rescue to close it.

## Production Boundaries

Target NTSC MMC3 with 512 KiB PRG and 256 KiB CHR. Gate each visual effect
on measured timing and readable play. Record the linked sizes, worst frame
and fallback decision in this spec after the first district.

Use original art, layouts, characters, text and compositions throughout.
Keep reference files and captures out of the build and distribution.
Follow the [cartridge terms](../LICENSING.md#original-cartridges).
Preserve the existing cartridge, jukebox numbering, saved patches and
Genie indices. No new mapper, expansion audio, battery save, Rack module
or changes to the original game are planned. This spec adds no ROM.

## First Playable Acceptance Criteria

Build Washday Row end to end before expanding the campaign.

- [ ] Record solo and simultaneous co-op runs from title to rescue.
    Demonstrate both docks, a missed dive, all three hits and a flag retry.
- [ ] Clear both branches in either order. Verify the dock choice, den
    unlock, optional float, return visit and zero-life continue.
- [ ] Finish without a newspaper or mushroom. Show that glide, double
    jump and dash each work independently in the optional course.
- [ ] In a muted run, identify the next street, both entrances and every
    dive warning. Check the filtered deck with both players overlapping.
- [ ] Hear both boarding intros converge at the flag and the cymbals
    return on a bar boundary. Replay the cues from the jukebox. Verify
    one Board Ship pulse per entry and one Rescue pulse per first clear.
- [ ] Restore a snapshot at the fork and during a dive. Replay identical
    inputs and compare map state, boss phase and music position. Reopen
    an original Trash Dash patch and check its track assignments.

## Campaign Acceptance

- [ ] Traverse every route and special stage in the ledger. Check all
    eight rescues, both endings, every continue point and return road.
- [ ] Pass the per-key audit and record variant replays. Verify counts
    against the ledger without requiring a reference ROM in CI.
- [ ] Run the roster matrix, hardware stress scenes and snapshot restores.
    Record timings and captures with build revision, emulator and hardware.
- [ ] Audition all 112 tracks. Sweep CV selection and verify the original
    cartridge still resolves to its own patches and event assignments.

## Validation

For this planning change, run from the repository root with Git. Review
the spec and index together and follow their relative links.

```shell
git diff --check
git diff -- specs/README.md
cat specs/011-trash-dash-3-creative-direction.md specs/011-trash-dash-3/*.md
```

To repeat the opening study on macOS, use a prepared Rack tree two
directories above this checkout and the [replay runner](../tests/README.md).
From the repository root, set `ROM_DIR` to the directory containing the
four supplied files. Captures include local paths. Keep them under
ignored `build/`.

```shell
make -C tests BUILD=.build/audio SANITIZERS= .build/audio/racknes
mkdir -p build/td3-study
printf '900 16 0\n950 0 0\n990 1 0\n995 0 0\n' | \
    cat tests/replay-input.txt - > build/td3-study/input.txt
for suffix in '' -lost-levels -2 -3; do
    DYLD_LIBRARY_PATH=../.. tests/.build/audio/racknes --replay \
        "$ROM_DIR/super-mario-bros$suffix.nes" \
        "build/td3-study/game$suffix" 48000 1260 build/td3-study/input.txt
done
```

Compare frames 240, 660, 960 and 1260. This study does not exercise later
ships or validate the proposed game. Add the sequel's own build and replay
commands here when the first playable exists.
