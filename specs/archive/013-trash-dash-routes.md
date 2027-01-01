# Trash Dash routes and completion runs

Status: COMPLETE

Created: January 1, 2027

## Goal

Give the player a reason to change pace or take another path. Keep
the existing stories, artwork, controls, district connections and save
format. Leave the openings in the original intact so returning players
can find the amber boards.

## Play and acceptance criteria

-   Give all 32 courses a different choice after the checkpoint. Quartz
    Mine offers a high crossing above the low steps. Cold Tide leaves
    three tiles to turn and surface between the shelf and the wall.
-   Keep a safe way through each den. Give each of the original 32 and
    the sequel's 16 docks its own terrain. Reject duplicate den layouts
    at build time, ignoring scenery and pickup positions.
-   Break up repeated sequences of ledges, gaps and lifts in the sequel.
    In Sock Exchange, change lines above the rolling socks. In Breakwater,
    take three springs to the upper trail.
-   Check the normal endings with the existing sprint rules. Reach the
    crown through 32 different den exits and nine fights. Reach Penny's
    feast after clearing all 99 streets, collecting all 297 stars,
    visiting both dens in each district and raising all eight flags.
    Require all three final ship phases. Use controller input from boot
    for each campaign. Count permanent progress and distinct den exits.
    Cookies replenish and there is no permanent cookie checklist.
-   Keep two-player clears possible without Bin Shield. Test every
    street independently as well as the shorter co-op campaign.
    Keep existing game maps usable and retire the previous bundled
    identities so suspended games cannot load against different terrain.

## Validation

Run from the repository root with cc65 on PATH, Pillow available to
Python and RACK_DIR pointing to the Rack SDK. These commands use macOS.

```shell
export DYLD_LIBRARY_PATH="$RACK_DIR"
python3.11 demos/trash-dash/build.py
python3.11 demos/trash-dash-3/build.py
make -j4
make -C tests BUILD=.build/funfinal -j3 \
    SANITIZERS="-g0 -fsanitize=address,undefined -fno-sanitize-recover=all"
make -C tests BUILD=.build/pickrun SANITIZERS="-g0 -O3" .build/pickrun/racknes
runner=tests/.build/pickrun/racknes
for run in clear coop sprint; do
    "$runner" --sprint demos/trash-dash/TrashDash.nes "demos/trash-dash/$run.txt"
done
"$runner" --completion demos/trash-dash/TrashDash.nes demos/trash-dash/completion.txt
"$runner" --sprint demos/trash-dash-3/TrashDash3.nes demos/trash-dash-3/sprint.txt
"$runner" --completion demos/trash-dash-3/TrashDash3.nes demos/trash-dash-3/completion.txt
git diff --check
```

Use the [two-player course checks](../../demos/trash-dash-3/README.md#two-player-course-checks)
for the per-street pilot settings. These checks start each course at
lineup. Only the campaign scripts test the journey between courses.

## Results on January 1, 2027

Rebuilding produced byte-identical cartridges with headerless CRCs
`94F04AEB` and `966DAA34`. The original changes 32 checkpoint runs
and 31 den layouts, keeping Clover Run's tutorial den. The sequel
changes 28 streets and replaces one shared room with 16. Selecting
the room by district and dock keeps both routes worth exploring even
though the flag gate requires just one rescue per district.

| Controller route | Frames from boot | Result |
| --- | ---: | --- |
| Original solo | 28,037 | 32 clears |
| Original co-op | 27,083 | 32 clears |
| Original sprint | 22,491 | Rescue without dens |
| Original completion | 24,522 | Crown after 32 den exits |
| Sequel co-op sprint | 44,993 | First Light after 55 clears |
| Sequel completion | 103,497 | After Rain with all 297 stars and eight flags |

The shorter checks stop at Win. The completion times include turning the
ending pages. Separate captures confirmed the two original rescue scenes
and both city skylines. All six routes ended without losing a team life.
The original title demos kept the same controller inputs.

Cork used Bin Shield on the sequel completion route. It saved ten
falls in the solver run. Each dock street was cleared for stars first
and revisited for the den. The runner returned to the map from the
checkpoint. The last truck was beaten once, with every flag already up.
In the independent two-player checks with Bin Shield off, 62 streets
cleared on the first try and 37 needed one to four retries.

A separate solo diagnostic with Bin Shield off reached 32 clears and
98 stars before the pilot stalled in course 32. The follow-up below
resolved the stall.

The macOS Rack build, AddressSanitizer and UndefinedBehaviorSanitizer
regressions, CV Genie and audio checks passed. These are headless
simulations. No manual Rack session, hardware run or human playtest
was performed.

## Solo Without Bin Shield, January 1, 2027

The [solo replay](../../demos/trash-dash-3/solo.txt) finishes After Rain
on frame 96,704 with the lower deck fix (`EA0F3429`) and again with
the combined cookie title and gameplay build (`1233DE14`). Cork starts
from the title, clears 99 distinct streets, takes all 297 stars,
returns from 16 dens, raises all eight flags and beats the three ship
phases. Two boss retries cost two lives. Repeating streets 37 and 38
after den visits accounts for 101 clear events.

Glass Bottom's checkpoint exposed a pilot error. Six idle frames let
the glider drop onto a turret. Holding A across the transition worked.
In The Last Pickup, the single trash bag moved from column 49 to
column 9 on the lower deck. The upper route keeps the original jumping
challenge and the magnet stays after the checkpoint.

A separate FCEUmm check started each runner at the low dock without
Bin Shield. Hold Right and B. Start jumping at columns 4 through 13,
hold A for 3, 6, 9, 12, 16, 22 or 30 frames and wait 0, 7 or 14 frames
between jumps. Count attempts reaching column 36 within 240 frames.
The original placement passed 0 of 840 attempts. The new one passed
133 for Crumbs, 124 for Cork, 106 for Lint and 154 for Bolt, out of
210 each. These are input patterns, not human success rates.

With the runner and environment above, run both checks.

```shell
"$runner" --solo-completion demos/trash-dash-3/TrashDash3.nes demos/trash-dash-3/solo.txt
"$runner" --td3-pair demos/trash-dash-3/TrashDash3.nes 98 3 20 2
```

Both checks passed. The solo check rejects second-controller input
and the assisted script. The assisted replay and co-op sprint still
pass their own checks. The Rack build, sanitized regressions and audio
checks passed with the updated title sprite expectations.
