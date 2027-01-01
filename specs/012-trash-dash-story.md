# Trash Dash After Dark

Give [Trash Dash](../demos/trash-dash/README.md) and
[Trash Dash 3](../demos/trash-dash-3/README.md) a shared villain and
a reason to search every bin. This spec owns the two stories. The original
is the first implementation. [Spec 011](011-trash-dash-3-creative-direction.md)
owns the sequel's city, routes, encounters and hardware targets.

Status: IN PROGRESS

Created: January 1, 2027

## One Animal's Trash

When the humans go to bed, the animals open shop. A cracked sink makes a
garden. A bottle cap makes a crown. A dumpster behind a laundromat makes a
home. Princess Penny, a fox, runs the Great Lost and Found. She knows who
needs a blanket and which bin has a cheeseburger left.

King Hoot, a great horned owl, thinks everything left outside after dark
belongs to him. His idea of cleaning up is moving everybody else's stuff
into his own house. Give him enormous eyes, a tin crown and the worst
possible landing whenever he loses. Telegraph the danger before the joke.

A little can marks a checkpoint. A tall flag over a dumpster marks a
finish. An owl mask says Hoot owns it. A paw says the neighborhood got
it back. Keep doors for dens and guarded passages. Let a player understand
this language without reading the manual.

## Trash Dash / The Missing Princess

Crumbs wakes up just too late for midnight cookies. Hoot carries Penny off,
bag and all. She drops cookies, one at each turn, so the raccoons can
follow. The trail is a guide. Missing a cookie never locks a route.

| World | What the player learns after the fight |
| --- | --- |
| 1 | A torn bag holds a white feather. Follow it to Frost Hall. |
| 2 | Hoot escapes after the first duel. Penny drops a honeycomb. |
| 3 | The royal pantry holds the food missing from every bin. |
| 4 | A cookie on a barge gives away the shipping route. |
| 5 | Crumbs recognizes the neighborhood's things in the stolen Lost and Found. |
| 6 | Penny jams the mill with her crown. |
| 7 | A flag in a tower window gives away her position in Ember Keep. |
| 8 | Defeat the boar, then Hoot. Penny lets him keep one bin. |

### Playable Requirements

-   Start plays three illustrated opening pages, then a chapter after each
    of the first seven worlds. Wait for a fresh press. A turns a page and
    Start skips to play. A at the title starts a quick run. CV starts and
    the live title demo go straight to gameplay. Preserve Select and B.
-   Keep all 32 courses, 32 dens, both controllers and the 45-track score.
    Show the dive at the 24 ordinary finishes. Open the lid, change the
    flag, scatter treasure and let the runners peek out. Keep the results
    readable and preserve the crossing, clock, rewards and skip window.
-   Make the crowned owl at Frost Hall recognizable in the opening, on
    flags and at Ember Keep. Keep the original dive and marked quill.
    In the rematch, mark every pass and add a ground wave at low health.
    Either runner can finish the boar. Give both a fresh arena shield.
-   The boar opens a second checkpoint. A lost life there retries Hoot.
    A world retry starts 8-1. Award one course clear for 8-4 and one Win
    for the campaign. Keep the course clock running across both fights.
-   Hoot dives into a dumpster. The lid shuts. Penny offers Crumbs the
    last burger. Show the den total and crown Crumbs for all 32. Hold the
    result for Start. Keep this ending in quick runs too.
-   Keep the current mapper and all CV addresses. Change the bundled ROM
    identity so old program counters cannot resume in new code. Recognize
    earlier ROM checksums and retain the 32-course voltage range.

### Acceptance

- [x] Review the opening, transitions, checkpoint, both flags, dive,
    final fight, lid gag and both rescue variants on the NES renderer.
- [x] Run the 32-course sprint, solo and co-op scripts without losing a
    team life. Require nine boss entries, 32 clears and Hoot at zero HP.
- [x] Check page skip, carry between worlds, retry, den count, quick start,
    CV launch, jukebox, attract mode, older patches and current snapshots.
- [x] Match two builds byte for byte and pass the plugin and headless checks.

## Trash Dash 3 / The Midnight Pickup

Status: PLANNED

Weeks later Crumbs has barely left his bin. Lint lobs a wet red sock at
him. He climbs out to throw it back. A claw grabs the whole dumpster.
Above the rooftops a fleet of flying garbage trucks crosses the moon.
Every truck bears the same pair of eyes. Hoot & Co. Sanitation promises
spotless streets by sunrise. Somebody forgot to ask who lives there.

Pop Top and Zip Tie arrive on a runaway shopping cart. Pop Top, the
high-jumping fox, recognizes Penny's stolen property. Zip Tie, the fast
fox, wants the truck apart before it lands. Lint floats across the gaps
to keep the crew together. Crumbs just wants to go home. Let Penny run
the recovery operation. She has names for every item on those trucks.

### District Beats

Keep Crumbs as narrator with every lineup. Fit each thought into the
existing 28-character map lines. Reveal a personal discovery after the
first street brings back color. Give each captain's truck a visible load.

| District | What comes home | Example map line |
| --- | --- | --- |
| Washday | The first load of laundry | Our house was in the air |
| Market | Food for the alley | Pop Top stole an orange |
| Beach | A pair of boots | The other boot is on deck |
| Borough | Displaced neighbors | We split a green apple |
| Heights | Undelivered letters | I slipped the sock inside |
| Pier | A sled for the whole crew | Four tails on one sled |
| Exchange | A garden in a broken sink | We stole the sink too |
| Dump | The laundromat dumpster | Tonight I knocked on her bin |

At the Dump, board the **Hootermatic 3000**. Dodge its claws and use
the moving gold pad to wreck the compactor. When the cab breaks, bait
Hoot's familiar marked dive. Escape across the falling deck. The machine
spits out a very square owl.

The regular ending returns the bin at sunrise. Raising all eight district
flags and raiding the final truck again restores everyone's belongings.
Penny hosts a feast. Crumbs knocks on Lint's bin and throws the sock first.
Keep the existing last lines about the nights he stays in.

### Sequel Acceptance

- [ ] Show the theft, the foxes joining and Penny organizing the recovery.
    Review all eight districts with a raccoon, a fox and a mixed pair.
- [ ] Keep the 1/3/5 cookie finish heights, optional roads, den rescues,
    Bin Shield, gold pad, course clocks and independent runner selection.
- [ ] Demonstrate the three final phases, retry from the ship, sunrise
    ending and eight-flag homecoming. Keep the 55-clear co-op replay
    reproducible and verify the 112 tracks and CV map.
- [ ] Review text clipping, controller skips, sprite priority and readable
    warnings in crowded two-player scenes before accepting the sequel.

## Non-Goals

No countdown, mandatory collectibles, mid-jump dialogue, new controller
buttons, character locks, external game assets or changes to Rack IDs.
The original keeps its own scoring. Height bonuses belong to the sequel.
This branch leaves the sequel's ROM, soundtrack and routes alone.

## Validation

From the repository root with the [Rack SDK](../CONTRIBUTING.md#configure-the-rack-sdk),
cc65 on PATH, Python 3.11 and Pillow 11.3.0 on macOS arm64, run the
original checks below. The build directory is ignored.

```shell
mkdir -p build/story
python3.11 demos/trash-dash/build.py
cp demos/trash-dash/TrashDash.nes build/story/first.nes
python3.11 demos/trash-dash/build.py
cmp build/story/first.nes demos/trash-dash/TrashDash.nes
make -j4
make -C tests -j3
make -C tests BUILD=.build/audio SANITIZERS= .build/audio/racknes
export DYLD_LIBRARY_PATH="$RACK_DIR"
for run in sprint clear coop; do
    tests/.build/audio/racknes --sprint demos/trash-dash/TrashDash.nes "demos/trash-dash/$run.txt"
done
tests/.build/audio/racknes --replay demos/trash-dash/TrashDash.nes build/story/solo 48000 27900 demos/trash-dash/clear.txt
```

For the planned sequel pass, use the same SDK and runner and follow the
[encounter checks](011-trash-dash-3/encounters.md).

```shell
python3.11 demos/trash-dash-3/build.py
make -j4
make -C tests -j3
DYLD_LIBRARY_PATH="$RACK_DIR" tests/.build/audio/racknes --sprint demos/trash-dash-3/TrashDash3.nes demos/trash-dash-3/sprint.txt
```

## Original Game Results

January 1, 2027. The original campaign is complete. The shared spec stays
open for the sequel. Two Python 3.11 builds with Pillow 11.3.0 matched
byte for byte. The headerless CRC is `CAD077BE`. The MMC3 board uses
512 KiB PRG and 256 KiB CHR. The previous bundled identity opens at the
new title. Keep the original build to resume an earlier snapshot.

On macOS arm64 the local Rack library stalled at load time. Used the
checksum-verified Rack 2.6.3 SDK from the CI configuration. The debugger
symbol writer also stalled, so the checks kept both sanitizers and
disabled debug symbols. These commands passed with that SDK on PATH
and `RACK_DIR` set as above.

```shell
make -j4
make -C tests BUILD=.build/finalpenny SANITIZERS="-g0 -fsanitize=address,undefined -fno-sanitize-recover=all" -j3
make -C manual/RackNES
git diff --check
```

The optimized headless runner used `--sprint` at 48 kHz. Each run cleared
32 courses and nine encounters without a team life lost.

| Replay | Video frames to Win | Movement updates |
| --- | ---: | ---: |
| Sprint | 22,125 | 21,478 |
| Solo | 27,648 | 24,465 |
| Co-op | 26,946 | 23,763 |

Before the reading controls changed, replayed 30,000 frames with Start and the solo inputs delayed for
the illustrated pages. All three opening pages, seven chapter breaks,
both lid gag frames and the regular rescue appeared in the captures.
The first den replay finished with five lives and one den. Checked the
crown variant by setting the den total to 32 before the ending. This
was not a full 32-den run. Reviewed the rendered manual and emulator
captures. No interactive Rack session or physical NES was used.

### Reading Controls

January 1, 2027. The opening advanced before a reader could finish. Removed
the countdown on all illustrated pages, including the chapter breaks and
last dive. A advances once per press and Start skips. The title's quick
run, CV start, clear celebration and race clock keep their original timing.

The new CRC is `932CA6D4`. Rebuilt twice with identical output. The plugin
build, sanitizer and audio commands above passed. The campaign test waited
five seconds on the first page, then held A for another five seconds on the
second. All three quick runs matched the frame counts in the table.
