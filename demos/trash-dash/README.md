# Trash Dash

King Hoot has taken Princess Penny and the neighborhood's Lost and Found.
The fox princess left Crumbs a trail of cookies. Follow it to Ember Keep
and find out what an owl wants with all that trash.

Right-click RackNES and choose **Load bundled ROM > Trash Dash**.
Click the screen and press **Enter** to start. Use **A** and **D** to move,
**O** to jump and **P** to run or dash. Press **Right Shift** at the title
to switch player count. You can also load [TrashDash.nes](TrashDash.nes)
directly in an NES emulator.

Choose **Start** for *The Missing Princess*. Every picture waits for you.
Tap **A** to turn a page or **Start** to skip to the action. For a
quick run without the opening or chapter breaks, press **A** at the title
(**O** on the solo keyboard). Both routes include the rescue.

The green raccoon on the title and jukebox screens uses the same round
form you get from a cheeseburger. Watch it hop for a cookie.

Leave the title idle for about eight seconds to watch the selected
raccoon team play Clover Run. **DEMO** replaces the counters during
playback. Press Start or A on controller one for a fresh game, or press
Select to switch player count and return to the title. Other button
presses on either controller return to the title.

Each of the eight worlds has four courses. The opener spans just under
six screens. Later courses span seven to eight screens. Pass a flagged
trash can to save your checkpoint. Reach the tall owl flag to claim the
dumpster and watch the paw flag go up. Every fourth course ends at a
door to a boss arena with its own checkpoint. Each course has a hidden
den and no time limit.

## Jukebox

Press **B** on controller one at the title (**P** on the default RackNES
keyboard). Use **Left** and **Right** to change tracks, **A** to replay
and **B** to return. The jukebox uses the same NES sound driver as the
game. It plays even if you muted the music during play.

The 32 courses share nine sets of music. Meadows, pine woods and
mushroom groves keep the same theme through the flag. In the other
habitats the arrangement changes on a bar line after the checkpoint.
Each boss gets a second theme on its last hit point.

| Location | Opening theme | After the flag |
| --- | --- | --- |
| Quartz Mine | 06 Geode Radio | 07 Prism Lift |
| Honey Keep | 10 Royal Jelly | 11 Waxwork Waltz |
| Bubble Reef | 20 Glass Tides | 21 Sunken Lanterns |
| Frost Hall | 24 Mirror Court | 25 Polar Steps |
| Cinder Pit | 34 Smelter Shift | 35 Copper Wire |
| Ember Keep | 38 Black Iron | 39 Furnace Crown |

The 45 selections also include nine den themes, three Trash Mode
themes, nine short course clears, the title and both endings.

## CV Genie

Load the current bundled Trash Dash. Place Input Genie immediately left
of RackNES and Output Genie immediately right. Both recognize the game.
Click a row to assign any of the eight jacks on that side.

### Sequence The Jukebox

At the title screen, patch a sequencer to **Track**. Try 0, 5 and 10 V
for tracks 1, 23 and 45. For track N send `10 × (N − 1) / 44` volts.
Changes open the jukebox and start the selected song. A steady voltage
lets it play. Track changes during a run or pause leave the game alone.

For clocked changes, hold **Clocked Select** at 5 V, set **Track** and
trigger **Play / Replay** on each downbeat. Repeating the same voltage
restarts that song. **Next Track** and **Previous Track** wrap around
the list. Gate **Hold Jukebox** to freeze playback and trigger
**Exit Jukebox** to return to the title.

**Song Speed** selects 10, 9, 8, 7 or 6 video frames per sixteenth from
0 to 10 V in the player and game. Disconnect it for the score's own
tempo. **Mute Game Music** leaves sound effects and the jukebox audible.

### Play From A Patch

Set **Start Course** from 0 to 10 V for courses 1 through 32 before
triggering **Start / Pause**. Course 5 starts world 2. Course 32 starts
Ember Keep at 8-4. CV starts go straight to the course.
**P1 Jump**, **P2 Jump**, **P1 Action** and **P2 Action** tap A and B. Use RackNES controller gates for holds.
Gates turn on at 2 V. Triggers fire at 2 V and rearm at 0.1 V or less.
Repeated commands on one input before the next game update can merge.

### Patch Events And Motion

Event outputs send **10 V for 1 ms** automatically. Try **Cookie** into
a bell, **P1 Jump** into a kick and **P2 Jump** into a snare. The title
demo plays real inputs, so it can drive a patch on its own.

-   Music events include Cue Start, Sixteenth, Quarter Note, Bar, Kick
    and Snare. Step rises across the 16 steps of a bar. Track uses the
    same scale as the input. Check the Jukebox gate to distinguish
    track 1 from a closed player.
-   Each player has Jump, Dash, Land, Shield Hit and Knockout triggers,
    X and Y position voltages and a Plump gate.
-   Shared triggers include Spring, Cookie, Enemy Defeated, Stomp,
    Burger, Soda, Feather, Trash Pickup, Life Lost, Checkpoint, Enter Den,
    Enter Boss, Boss Hit, Course Clear, Win, Game Over, Bubble Shot,
    Block Break and Boss Attack.
-   Playing and Trash Mode are gates. Course, Lives, Cookies, Dens and
    Boss HP report progress as 0–10 V.

## Eight Worlds

| World | First course | Second | Third | Fourth | Guardian |
| --- | --- | --- | --- | --- | --- |
| 1 | Clover Run | Quartz Mine | Kite Hill | Honey Keep | Beetle |
| 2 | Moon Pines | Bubble Reef | Star Trail | Frost Hall | King Hoot |
| 3 | Cap Grove | Briar Path | Root Cellar | Hive Tower | Honey frog |
| 4 | Tide Pool | Salt Mines | Eel Bay | Pearl Hall | Pearl crab |
| 5 | Dusk Ridge | Cloud Caps | Bat Parade | Moon Keep | Moon bat |
| 6 | Ore Shaft | Coal Run | Gem Chasm | Brass Keep | Brass dragon |
| 7 | Ice Steps | Cold Tide | Sky Garden | Snow Spire | Frost porcupine |
| 8 | Spore Leap | Cinder Pit | Ash Falls | Ember Keep | Boar, then King Hoot |

In 4-1, swim straight up through the narrow shaft to find the den.
On ice, press back to brake. In the last world, chain spring jumps and
watch the rising embers. Jump past them instead of trying to bounce on them.

## Play Together

In RackNES choose **Keyboard > Two players**, click the screen, then press
**Right Shift** until two little raccoons flank **Co-op**. Press
**Enter**. In a standalone emulator, use two NES controllers and press
Select on controller one before Start.

| Raccoon | Move | Jump | Run or dash | Select | Start |
| --- | --- | --- | --- | --- | --- |
| Gray | WASD | F | G | Right Shift | Enter |
| Cinnamon | Arrows | K | L | Left Shift | Space |

Either player can lead the camera, take the team through a door, enter a
den or stomp a boss. Each has a separate jump, dash, shield and shot.
Cookies, lives, checkpoints and Trash Mode are shared. A player left
behind catches up for free. A knocked-out player returns after a short
delay when their partner has solid footing. If both are out, the team
spends one life and restarts at the checkpoint.

## Controls

-   On controller one, press Select at the title to switch between one
    and two players. Press Start to play, pause or resume.
-   Move with Left and Right. Hold B to run. The camera limits how far
    you can backtrack.
-   Tap A for a short hop or hold it to jump higher. Bounce off ladybugs
    and wasps. Hold A as you land on one to bounce higher. Avoid the
    prickly hedgehogs.
-   Tap B in midair to dash once before landing. If you are holding B
    to run, release it and press again.
-   **Swimming.** Hold A to swim up, release to sink or hold Down
    to dive faster. Hold B to swim forward faster. Swimming replaces
    the air dash, belly flop and double jump. There is no oxygen timer. Settle on
    the star board and hold Down to enter a dry den. A partner can
    rejoin in open water.
-   Press Start to pause or resume. The pause menu shows your course,
    den count and available controls. Press B to mute or unmute music.
    Sound effects stay on. In solo play, press A to retry with the lives
    and cookies you had at the checkpoint. Select on controller one
    returns to the title.
-   At **GAME OVER**, press A on controller one to retry the world with
    four lives and no cookies. Dens from earlier worlds still count.
    Start returns to the title. After Hoot's last dive in 8-4, **YOU WIN**
    stays on screen with your den total until you press Start.

On RackNES, give A a sustained gate for long jumps and keep B high
for the run-up. A brief trigger can miss a poll.

## Speedrunning

Try to beat **00:05:44** on Clover Run. Run up to a ledge, jump and
release B. Hold Down and tap B in midair to dive forward. Tap A just
before landing to jump straight back out. On the default solo keyboard,
hold **S**, tap **P**, then tap **O**. The dive travels seven pixels
forward and four down per update for up to eight updates. It spends your
air dash. Save the level dash for long gaps. Down alone still triggers
the burger belly flop. Swimming replaces both dashes.

Read team lives, cookies and the course number from left to right.
Hold Select on controller one to replace them with the race clock.
Every clear shows your time. Hold Select to keep it there,
or tap Start after the first quarter second to skip the rest of the
fanfare. Release Select before pressing Start.

Read the digits as minutes, seconds and ticks. Sixty team movement
updates count as one second, even if you change the Rack clock. Pauses,
loading and results cost no ticks. Checkpoint retries keep the time
already spent on the course. Starting a new course resets the clock.

The [solo sprint](sprint.txt) clears all 32 courses and nine fights in
22,491 video frames from boot in RackNES, including menus and transitions.
The course times total 21,844 movement ticks. To check the run on macOS
from the repository root with Rack two directories above it, run

```shell
make -C tests BUILD=.build/audio SANITIZERS= .build/audio/racknes
DYLD_LIBRARY_PATH=../.. tests/.build/audio/racknes --sprint \
    demos/trash-dash/TrashDash.nes demos/trash-dash/sprint.txt
```

The [crown run](completion.txt) takes every hidden door. Each den has
a safe floor. Follow the cookies up the timber or use the springs to
skip a climb. After the checkpoint, try the upper crossing in Quartz
Mine or take the shorter jumps below it.

```shell
DYLD_LIBRARY_PATH=../.. tests/.build/audio/racknes --completion \
    demos/trash-dash/TrashDash.nes demos/trash-dash/completion.txt
```

## Secrets And Power-Ups

Each course has two power-ups, at least a screen apart. Clover Run
introduces the burger and feather. Quartz Mine has soda and a trash bag.
When you change form, the counters show the pickup and the buttons to
press for up to four seconds at normal speed. Pausing, checking the clock
with Select or standing on a den board saves the remaining hint time.
Losing the form also clears its hint. A heart with **−1** means the team
lost a life.

-   **Hidden den.** Before the first flag, look for an amber block marked
    with a star and a bouncing arrow below it. Stand on the board to see
    a star and a Down arrow. Hold Down to enter. Reach the
    den's exit for an extra life and a shortcut to the first flag. Pause
    to see your den count. Complete all 32 for a crown on the win screen.
-   **Cheeseburger.** Get a big round belly without changing your speed
    or hitbox. Tap Down in midair to belly-flop onto enemies or smash
    cracked boards. Try a flop beside the first den in Clover Run.
-   **Soda.** Tap B on the ground to fire a bouncing bubble at enemies.
    Wait for it to pop before firing again. B in the air still dashes.
-   **Feather.** Tap A again in midair for a second jump. Hold A on the
    way down to slow your fall.
-   **Trash bag.** A bag, a star and a countdown show how many seconds
    of Trash Mode remain. You get four seconds at normal speed. Run through
    enemies and pull nearby cookies toward you. Pits still knock you out.
-   **Cookies.** Collect cookies and defeat enemies for an extra life
    every 50 points, up to nine lives.

Each raccoon keeps one form through doors, dens and course clears.
Soda and Feather replace each other. Both keep the round belly and
add a badge. A burger leaves either upgrade in place. One hit strips
the upgrade, leaving the burger. Another shrinks you to normal.
A retry or lost team life resets the form. Boss arenas start both
players with burgers. Trash Mode protects both players for its duration
and leaves their forms intact.

## Woodland Creatures

-   Ladybugs patrol the turf and wasps bob in the air. Hedgehogs always
    have their spikes out. Dash through them or fire a soda bubble.
-   Wait for a frog to land or run under it mid-hop. A crayfish holds
    its claws up at the ends of its run, then bolts across the trail.
-   Watch the bats swoop and pass underneath as they climb. Look down
    into the gaps for puffers before you leap. Both make good bounce pads.
-   A thorn bulb flashes gold just before its spikes open. Stomp the
    flower while it's soft or dash through the spikes.

## Bosses

An exclamation mark warns you before an attack. The number beside BOSS
shows hits remaining. Watch for changes as the boss loses health.

-   **Beetle.** Jump the charge, then watch for a hop at center stage.
    On its last charge it brakes in the middle before lunging again.
-   **King Hoot.** Stomp at the bottom of the dive. Later it hovers longer
    and marks a raccoon's position with a second exclamation mark. Step
    away from that spot before the feather drops.
-   **Honey frog.** It skips, then leaps high. The order reverses after
    one hit. Watch for four short skips on the last pass.
-   **Pearl crab.** Jump the rolling pearl. The next two shots fly in
    a high arc and then a low one.
-   **Moon bat.** Bait the quill away from the far wall. Stomp during
    the dip at center or catch the landing.
-   **Brass dragon.** Jump the low flame and run under the high one.
    The jumps shorten at half health.
-   **Frost porcupine.** Move away from the quill marker and wait for
    it to uncurl. The last roll includes a hop.
-   **Boar.** Wait for the spikes to go down after the final landing.
    Jump over the ground wave. Later it hops twice and eventually sends
    a wave from both landings.
-   **King Hoot at Ember Keep.** The boar guards a second checkpoint.
    Hoot now marks a target on every pass. With two hits left he sends a
    wave along the floor after diving. Jump it as he lands. Losing a life
    here or retrying from pause takes you back to Hoot. A world retry
    after Game Over takes you back to 8-1.

## Build And Replay

Run from the repository root with Python 3.10 or newer, Pillow and the
cc65 tools `ca65` and `ld65` on PATH. No reference ROMs are required.
The bundled build used Python 3.11 and Pillow 11.3.0. Different Pillow
versions can change the graphics and the CRC that CV Genie recognizes.

```shell
python3 demos/trash-dash/build.py
```

The [generator](build.py) combines [courses](courses.py), [instruments](score.py),
[arrangements](soundtrack.py), [jukebox](jukebox.s),
[art](art.py), [scenery](habitats.py), [landmarks](landmarks.py),
[guardians](guardians.py), [story illustrations](storyart.py),
[dumpsters](goals.py), [title artwork](marquee.py),
[additional graphics](visuals.py) and [tile and font helpers](tiles.py).
The [6502 program](main.s) and [linker layout](cartridge.cfg) target
NTSC MMC3 with 512 KiB of program ROM and 256 KiB of graphics ROM.
The [story player](story.s) uses the same frame loop, controls and sound driver as the courses.

The [solo replay](clear.txt) and [co-op replay](coop.txt) both reach
YOU WIN in world 8. The generator also packs the opening run from each
replay into the [title demo](title.s). The
[den replay](den.txt) visits the first secret and returns with five lives.
All use the replay format described in the repository's `tests/README.md`.
To capture them on macOS, run these commands in a full RackNES checkout
with a prepared Rack tree two directories above the plugin.

```shell
make -C tests BUILD=.build/audio SANITIZERS= .build/audio/racknes
mkdir -p build/trash-dash
DYLD_LIBRARY_PATH=../.. tests/.build/audio/racknes --replay \
    demos/trash-dash/TrashDash.nes build/trash-dash/run 48000 28260 \
    demos/trash-dash/clear.txt
DYLD_LIBRARY_PATH=../.. tests/.build/audio/racknes --replay \
    demos/trash-dash/TrashDash.nes build/trash-dash/coop 48000 27240 \
    demos/trash-dash/coop.txt
DYLD_LIBRARY_PATH=../.. tests/.build/audio/racknes --replay \
    demos/trash-dash/TrashDash.nes build/trash-dash/den 48000 540 \
    demos/trash-dash/den.txt
```

## License

The [RackNES cartridge license](../../docs/licenses/LicenseRef-RackNES-Cartridge.txt)
covers this cartridge, its source, artwork and music. You may sell your
own performances and recordings under its musical output terms. Earlier
[license grants](../../LICENSING.md#original-cartridges) remain valid.
