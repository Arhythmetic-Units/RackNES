# Trash Dash

Right-click RackNES and choose **Load bundled ROM > Trash Dash**.
Click the screen and press **Enter** to start. Use **A** and **D** to move,
**O** to jump and **P** to run or dash. Press **Right Shift** at the title
to switch player count. You can also load [TrashDash.nes](TrashDash.nes)
directly in an NES emulator.

The green raccoon on the title and jukebox screens uses the same round
form you get from a rainbow mushroom. Watch it hop for a cookie.

Leave the title idle for about eight seconds to watch the selected
raccoon team play Clover Run. **DEMO** replaces the counters during
playback. Press Start or A on controller one for a fresh game, or press
Select to switch player count and return to the title. Other button
presses on either controller return to the title.

Take a raccoon through three worlds of three courses each. Follow the
cookies to the glowing exit. The opener spans just under six screens.
Later courses span seven to eight screens. Each has a checkpoint flag,
a hidden den and no time limit. The third course in each
world ends in a boss arena with its own checkpoint.

## Jukebox

Press **B** on controller one at the title (**P** on the default RackNES
keyboard). Use **Left** and **Right** to change tracks, **A** to replay
and **B** to return. The jukebox uses the same NES sound driver as the
game. It plays even if you muted the music during play.

Clover Run, Moon Pines and Spore Leap keep their original themes.
Elsewhere the arrangement changes on a bar line after the checkpoint.
Each boss gets a second theme on its last hit point.

| Location | Opening theme | After the flag |
| --- | --- | --- |
| Quartz Mine | 06 Geode Radio | 07 Prism Lift |
| Honey Keep | 10 Royal Jelly | 11 Waxwork Waltz |
| Bubble Reef | 20 Glass Tides | 21 Sunken Lanterns |
| Frost Hall | 24 Mirror Court | 25 Polar Steps |
| Cinder Pit | 34 Smelter Shift | 35 Copper Wire |
| Ember Keep | 38 Black Iron | 39 Furnace Crown |

The 45 selections also include nine secret dens, three Trash Mode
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

Set **Start Course** from 0 to 10 V for courses 1 through 9 before
triggering **Start / Pause**. **P1 Jump**, **P2 Jump**, **P1 Action**
and **P2 Action** tap A and B. Use RackNES controller gates for holds.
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
    Mushroom, Trash Pickup, Life Lost, Checkpoint, Enter Den, Enter Boss,
    Boss Hit, Course Clear, Win, Game Over, Star Shot, Block Break and
    Boss Attack.
-   Playing and Trash Mode are gates. Course, Lives, Cookies, Dens and
    Boss HP report progress as 0–10 V.

## Three Worlds

-   **World 1.** Learn the jumps in Clover Run. Follow the crystals
    through low tunnels in Quartz Mine or climb the upper boards for
    cookies. Cross Honey Keep to face the beetle.
-   **World 2.** Ride the springs in Moon Pines, swim between the kelp
    and jellyfish of Bubble Reef, then challenge the owl in Frost Hall.
    The icy floor carries you forward after you let go. Press back to brake.
-   **World 3.** Chain spring jumps in Spore Leap. Watch for rising
    embers in the pits of Cinder Pit and Ember Keep. Jump past them
    instead of trying to bounce on them. The boar guards the last gate.

## Play Together

In RackNES choose **Keyboard > Two players**, click the screen, then press
**Right Shift** until two little raccoons appear beside START. Press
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
-   **Bubble Reef.** Hold A to swim up, release to sink or hold Down
    to dive faster. Hold B to swim forward faster. Swimming replaces
    the air dash and double jump. There is no oxygen timer. Settle on
    the star board and hold Down to enter a dry den. A partner can
    rejoin in open water.
-   While paused, press B on controller one to toggle music.
    Sound effects stay on. In solo play, press A to retry with the lives
    and cookies you had at the checkpoint. Select on controller one
    returns to the title. Press Start after the game ends.

On RackNES, give A a sustained gate for long jumps and keep B high
for the run-up. A brief trigger can miss a poll.

## Secrets And Power-Ups

-   **Hidden den.** Before the first flag, look for an amber block marked
    with a star and a bouncing arrow below it. Stand on it and hold Down. Reach the
    den's exit for an extra life and a shortcut to the first flag. Pause
    to see your den count. Complete all nine for a crown on the win screen.
-   **Rainbow mushroom.** Your raccoon gets a big round belly and a second
    jump. One hit shrinks you back to normal. The extra fluff leaves your
    speed and hitbox unchanged. In solo play you turn green. In co-op
    you keep your color and get a green star. Each raccoon keeps its own
    mushroom form through doors, secret dens and course clears. A retry
    or lost team life resets the form. Boss arenas always grant a shield.
    Tap A again in midair or tap B on the ground to fire a star.
-   **Trash bag.** A crown, orbiting stars and a TRASH countdown mark
    four seconds of Trash Mode at normal speed. Run through enemies and
    pull nearby cookies toward you. Pits still knock you out.
-   **Cookies.** Collect cookies and defeat enemies for an extra life
    every 50 points, up to nine lives.

## Woodland Creatures

-   Ladybugs patrol the turf and wasps bob in the air. Hedgehogs always
    have their spikes out. Dash through them or fire a star.
-   Wait for a frog to land or run under it mid-hop. A crayfish holds
    its claws up at the ends of its run, then bolts across the trail.
-   Watch the bats swoop and pass underneath as they climb. Look down
    into the gaps for puffers before you leap. Both make good bounce pads.
-   A thorn bulb flashes gold just before its spikes open. Stomp the
    flower while it's soft or dash through the spikes.

## Bosses

Watch for the exclamation mark before an attack. The number beside BOSS
shows hits remaining. Each boss changes its next attack after a hit.

-   **Beetle.** Jump the charge, then watch for a hop at center stage.
    On its last charge it brakes in the middle before lunging again.
-   **Snow owl.** Stomp at the bottom of the dive. Later it hovers longer
    and marks a raccoon's position with a second exclamation mark. Step
    away from that spot before the feather drops.
-   **Boar.** Wait for the spikes to go down after the final landing.
    Jump over the ground wave. Later it hops twice and eventually sends
    a wave from both landings.

## Build And Replay

Run from the repository root with Python 3.10 or newer, Pillow and the
cc65 tools `ca65` and `ld65` on PATH. No reference ROMs are required.

```shell
python3 demos/trash-dash/build.py
```

The [generator](build.py) combines [courses](courses.py), [instruments](score.py),
[arrangements](soundtrack.py), [jukebox](jukebox.s),
[art](art.py), [scenery](habitats.py), [title artwork](marquee.py),
[additional graphics](visuals.py) and [tile and font helpers](tiles.py).
The [6502 program](main.s) and [linker layout](cartridge.cfg) target
NTSC MMC3 with 256 KiB of program ROM and 64 KiB of graphics ROM.

The [solo replay](clear.txt) and [co-op replay](coop.txt) both reach
YOU WIN in world 3. The generator also packs the opening run from each
replay into the [title demo](title.s). The
[den replay](den.txt) visits the first secret and returns with five lives.
All use the replay format described in the repository's `tests/README.md`.
To capture them on macOS, run these commands in a full RackNES checkout
with a prepared Rack tree two directories above the plugin.

```shell
make -C tests BUILD=.build/audio SANITIZERS= .build/audio/racknes
mkdir -p build/trash-dash
DYLD_LIBRARY_PATH=../.. tests/.build/audio/racknes --replay \
    demos/trash-dash/TrashDash.nes build/trash-dash/run 48000 8580 \
    demos/trash-dash/clear.txt
DYLD_LIBRARY_PATH=../.. tests/.build/audio/racknes --replay \
    demos/trash-dash/TrashDash.nes build/trash-dash/coop 48000 8580 \
    demos/trash-dash/coop.txt
DYLD_LIBRARY_PATH=../.. tests/.build/audio/racknes --replay \
    demos/trash-dash/TrashDash.nes build/trash-dash/den 48000 540 \
    demos/trash-dash/den.txt
```

Older bundled patches reopen with their original terrain. The
[alternating version](TrashDashClassic.nes) is from commit `9893508`
and the [earlier co-op version](TrashDashCoop.nes) is from `f81161f`.
The [first den counter version](TrashDashDens.nes) is from `6c37247`.
The [guardian update](TrashDashWild.nes) is from `4fcc464`.
The [animated title version](TrashDashShowtime.nes) is from `1d2213e`.
The [first swimming version](TrashDashWorlds.nes) is from `307b959`.
The [original jukebox version](TrashDashJukebox.nes) is from `9b95dd9`.
The [first masked mascot version](TrashDashMask.nes) is from `5af4eea`.
The [first CV Genie version](TrashDashCV.nes) is from `3fb8f6e`.
Load Trash Dash from the menu for the latest version.

## License

The [RackNES cartridge license](../../docs/licenses/LicenseRef-RackNES-Cartridge.txt)
covers this cartridge, its source, artwork and music. You may sell your
own performances and recordings under its musical output terms. Earlier
[license grants](../../LICENSING.md#original-cartridges) remain valid.
