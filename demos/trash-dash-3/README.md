# Trash Dash 3 / The Midnight Pickup

Crumbs spent weeks in his bin behind the laundromat. Lint finally got
him out with a wet sock. Then a claw grabbed their whole house.

King Hoot promises spotless streets by sunrise. His flying garbage trucks
are hauling away everything the neighborhood owns. Princess Penny has
the list. Cork and Bolt have a shopping cart. Go get it all back.

Load [TrashDash3.nes](TrashDash3.nes) in an NTSC MMC3 emulator or drop
it on RackNES. Click the screen. In solo play, press **Enter** for the
story. Tap **O** to turn each page or **Enter** to skip to the lineup.
Pages wait for you. For a quick run, press **O** at the title, **Enter**
to accept the lineup and **O** to enter Sock Hop. **P** opens the jukebox.

## Play

| Action | NES | RackNES default |
| --- | --- | --- |
| Read the story, skip a sequence or pause | Start | Enter |
| Change player count at the title | Select | Right Shift |
| Select a runner | D-pad | WASD |
| Accept the lineup | Start | Enter |
| Walk to an adjacent open stop | D-pad | WASD |
| Cycle unlocked districts | Select | Right Shift |
| Quick run, next page, enter a road or jump | A | O |
| Run, fire or air dash | B | P |

### Select Runner

Crumbs and Lint are raccoons. Look for Lint’s daisy above her mask.
Cork and Bolt are foxes with white-tipped tails. Cork wears
a bottle cap between his ears. Bolt has a lightning streak.

| Runner | Specialty | How they play |
| --- | --- | --- |
| Crumbs | Balanced | Steady handling and a predictable stop. |
| Cork | High jump | Reaches the highest ledges. Leave extra room to brake. |
| Lint | Float | Hold A while falling to drift across a gap. |
| Bolt | Fastest run | Sprints fastest and stops quickly. Jumps lowest. |

Press Select on the lineup screen for
**Bin Shield**. The switch lights up when enabled.
Each bar gives unprotected runners a burger. With Bin Shield on, a
protected runner can spend one hit to bounce out of a pit.
Leave the setting off for the normal challenge.

For two players, select **Keyboard > Two players** in RackNES and press
Right Shift at the title to mark **Co-op**. Use WASD and F/G for player one,
arrows and K/L for player two. Choose independently. Either press Start
to accept both choices or confirm with A on both pads and press Start.
The gold flag tracks player one and the pink flag tracks player two.
A checkmark means ready. Moving your flag clears your checkmark.

Hold A for height. Hold B to run, release and tap again in the air to
dash. In water hold A to rise and Down to dive. Every 50 points earns
a life up to nine.

### Speedrunning

The counters show lives, cookies and your district and street. Look for
the street marker from the map. A crown marks the captain’s truck. At the pole,
the cookie bonus appears below your finish time. In co-op the panel
moves to leave both runners in view.

Release B in the air, hold Down and tap B to dive. Tap A just before
touchdown to chain another jump, even on a moving platform. Save your
air dash for a level crossing if the landing is too far away. Hold
Select on pad one to check the [course clock](../trash-dash/README.md#speedrunning)
or keep a finish time on screen. Release Select and tap Start after
the first quarter second to skip the rest of the celebration.

The [two-player sprint](sprint.txt) takes Bolt and Cork through
55 courses in 44,993 video frames from boot without Bin Shield or a
team retry. Try beating **00:08:42** on Sock Hop before tackling the city.
To check the run on macOS from the repository root with Rack two
directories above it, run

```shell
make -C tests BUILD=.build/audio SANITIZERS= .build/audio/racknes
DYLD_LIBRARY_PATH=../.. tests/.build/audio/racknes --sprint \
    demos/trash-dash-3/TrashDash3.nes demos/trash-dash-3/sprint.txt
```

### Full Solo Run

The [unassisted replay](solo.txt) takes Cork through all 99 streets
with Bin Shield off. He collects 297 stars, exits 16 dens and raises
all eight flags before the final truck. The two boss retries cost a
life each. Two return trips through Big Bin Borough end at the pole,
so the clock records 101 finishes. The [assisted replay](completion.txt)
uses the same runner with Bin Shield on.

For all 297 stars, take the long way through each dock street first.
Its hidden door skips the middle star. Come back
after the clear, take the door and reach the den exit. Pause and press
Select to return to the map. The rescue and the stars stay collected.

```shell
DYLD_LIBRARY_PATH=../.. tests/.build/audio/racknes --solo-completion \
    demos/trash-dash-3/TrashDash3.nes demos/trash-dash-3/solo.txt
DYLD_LIBRARY_PATH=../.. tests/.build/audio/racknes --completion \
    demos/trash-dash-3/TrashDash3.nes demos/trash-dash-3/completion.txt
```

### Power-Ups

Watch the top of the screen when you pick up a new form. Its name
and a control hint briefly replace the counters. Each street offers
one form except Tin Roof, which offers two. Some streets also have a
single trash bag. Hold Select to see your time instead.

| Pickup | How To Use It |
| --- | --- |
| Cheeseburger | Grow a round belly. Tap Down in midair to flatten foes or smash cracked boards. |
| Soda | Tap B on the ground to fire a bouncing bubble. |
| Feather | Tap A again in the air to double jump. Hold A to drift down. |
| Red sock | Press toward a wall to slide down it. Tap A to kick away. |
| Magnet | Pull in nearby cookies. Hold Up against the underside of an uncracked platform to cling. Release to drop. |
| Trash bag | Both runners can plow through enemies and attract cookies for four seconds at normal speed. Watch out for pits. |

Try the magnet on Tin Roof just before the long overhead boards.
After the flag, pick up the sock and jump against the side of a roof.
In Lint Trap, grab the feather near the start to steer between springs.

Each runner keeps their own specialty. Soda, Feather, Sock and Magnet
replace one another. A hit knocks you back to the burger form, then
the next hit takes away the belly. Picking up a burger keeps your
upgrade. Trash Mode leaves both players' forms intact. Boss arenas
start both runners with burgers.

## Roads And Rescues

The map shows your current stop above the open directions and star count.
Press A to run the course, Start to change your crew or Select to cycle
districts. Numbered forts and side roads have their own labels, such as
**F1** and **F2**.

Tap A while walking to start the street as soon as you arrive.
Tap B during the walk to cancel the request.

Follow **solid roads**. The arrows beside **Open** show which directions
you can take from your stop. A dotted road with an **X** is closed.
Tap toward it to see the destination and how to open it. Try another
direction immediately or press B to return to the usual caption.
While a hint is visible, A also dismisses it and B leaves the dock alone.

Finish Sock Hop to open the first junction. You land on Tin Roof.
Walk left to the junction, then down to Lint Trap or left to Lost Socks.
Either 2 or 3 opens Steam Press. To reach 4 (Button Box), finish a den
in 2 or 3 by holding Down on the amber star board before the checkpoint
and reaching the den exit. Return to 1 and press Up. You can skip 4
on the way to the truck.

Sock Hop's three stars are reachable with walking and jumping alone.
Follow the short cookie trails and tap A for a short hop between ledges.
Tin Roof links staircases across the roofs. Lint Trap uses springs
to reach the upper route.

Watch the terrain for changes in movement. In Syrup Slick, jump off
the sticky road to recover speed. Follow the arrows above the roofs
in Paper Planes and Thin Air. Keep low in Headwind. Cross Draft
pushes low jumps back and high jumps forward. In Pollination, hold
jump to let the pollen carry any runner down slowly.

Locks mark stops you cannot enter yet. A crown marks each clear.
Crumbs tells the story below the street name, whoever you play.
Clear the first street to bring back color. Look for the missing cargo
on each truck and check the line again when you board.
It changes again when you return to a district after beating its captain.

Pass the little can to raise the checkpoint pennant from gray to red.
Jump high at the dumpster to earn five cookies and replace Hoot’s
flag with a paw print. A middle crossing pays three and a low one pays
one. Beating a boss pays five.
The first runner across sets the team reward.

Look above ledges and at the far ends of jumps for cookies. Sock Hop
has seven. Each street also hides three gold stars. Both players
share the stars. They survive retries and revisits in the same game.
The third star adds a life up to the nine-life cap. Finish with all
three to put a star beside the payout and replace the map crown.

On a fork either branch can open the next stop. Win
both dock routes to switch H/L with B on the map. H starts you on the
upper boarding platform. Try H on Cold Storage. Run toward the first
gap and tap A about two blocks before the edge to land on the first star.
If you miss it from the low dock, climb onto the right ledge and
jump back. On Oil Drum, stay on the drum tops and air dash to the
second star. Start on the map returns to runner selection.

Look for a pulsing star above a bouncing arrow. Stand on the star
until **DEN / HOLD DOWN** appears, then hold Down to enter. Each dock
has its own den. Run along the floor for a quick rescue or chase the
eight cookies. In Pearl Divers, drop below the piers to find the low
trail. In Breakwater, ride the springs to the highest ledge.

Reach the exit in either den to gain a life (up to nine) and return
to the checkpoint with a glider. Hold A as you descend to glide.
One rescue per district opens its flag route. The map shows **D** for
the rescue and **F** for the flag. Flags from districts 1 through 7
open False Dawn east of Searchlights in Daybreak Dump.

| District | First Den | Second Den | Flag |
|---|---|---|---|
| Washday Row | Tin Roof | Lint Trap | Button Box |
| Neon Market | Odd Change | Dog Credit | Cart Stack |
| Bottle Beach | Pearl Divers | Breakwater | One Big Bite |
| Big Bin Borough | Air Pocket | Tin Alley | Double Vision |
| Paper Heights | Headwind | Last Edition | Forgery |
| Freezer Pier | Snow Day | Defrost | Under Ice |
| Garden Exchange | Overgrowth | Hedge Maze | Ten Bells |
| Daybreak Dump | Searchlights | Sunrise | Fly Tip |

On truck decks, the lit rail above the counters marks the top of your
jump. Release A early for a shorter hop between high platforms.

Stomp a boss as you descend. Stay clear of the warning mark. On the
captain ships you can also land on the gold pad to counter.
It moves after each hit. The captain takes three hits.

In The Last Pickup, run along the lower deck for a trash bag just
past the starting balcony. Use the rush to cross the first rotor line.
For the first star, try the high dock and tap A before the gap.
The magnet waits just beyond the checkpoint on either route.

At the Dump, board the **Hootermatic 3000**. Dodge the marked claw
and land on the moving gold pad three times to crack the cab. The pad
disappears. Catch King Hoot low on his dive and stomp him twice.
Sprint right as the deck falls away. Jump from the edge of the first
gap and hold A to clear both breaks. Either runner can reach safety.
A lost life restarts the current phase with fresh burgers. Leaving for
the map resets the encounter. All three phases share one course time.

Turn the pages with A at sunrise. For Penny’s feast, raise all eight
district flags before beating the last truck. You can do this on your
first trip. If you already saw First Light, press Start on the crew
screen to return to the map, collect the missing flags and beat the
last truck again.

In co-op, look for a narrower captain and a single gold pad. When
runners cross the counters the HUD can briefly hide. On crowded rows
the game gives runners priority. Tails, effects and occasionally parts
of enemies can flicker. A palette flash signals temporary protection.

Press Start to pause or resume. While paused, press B to toggle music,
A in solo play to retry,
Select for the map or Down and Select for the title. After game over, press
Start to return to the map. Use RackNES SAVE or save the patch to resume later.
The cartridge has no battery save.

## Jukebox

Press B at the title. Use Left and Right for one track, Up and Down for
ten, A to restart and B to leave. The 112 cues play through the same
NES sound driver in the jukebox and in the game.

| Tracks | Music |
| --- | --- |
| 1-16 | Before and after rescue in each district |
| 17-72 | The 56 numbered streets |
| 73-80 | Fleet |
| 81-88 | Duels |
| 89-96 | Dens |
| 97-104 | Works |
| 105-112 | Title, lineup, Trash Mode, clear, homecoming, continue and endings |

Try 17 for house, 23 for two-step, 28 for liquid drum and bass, 37 for
dubstep, 62 for juke and 71 for jungle. Patch DMC separately for the
kick and clap samples, TRI for sub bass and NOI for hats. The pulse
channels double the bass with slight detuning, play short chord stabs
and share time with game effects.

## CV Genie

Use the plugin build containing map 109. The ROM plays standalone on
earlier RackNES builds that support this MMC3 layout. Automatic mapping
requires the new checksum. Keep Input Genie left and Output Genie right.

At the title send `10 * (track - 1) / 111` volts to Track. Gate Clocked
Select and trigger Play / Replay to cue on a downbeat. Start Course
selects 1 through 99 in [manifest order](streets.txt) when you press
Start to accept a new lineup. Disconnect it for normal map progression.

Try Burger, Soda, Feather, Sock, Magnet or Trash Pickup as drum triggers.
Bubble Shot fires when either runner shoots. Patch Board Ship and Rescue
to trigger percussion. Dock reports 0 V
before a choice, 5 V for high and 10 V for low. District spans 0 to 10 V.
The original [Trash Dash controls](../trash-dash/README.md#cv-genie)
also cover music transport, button triggers and event pulse lengths.

## Build And Replay

Run from the repository root with Python 3.11, Pillow 11.3.0 and cc65 tools
`ca65` and `ld65` on PATH. Keep the neighboring Trash Dash source tree.
No commercial ROM or external music files are needed.

```shell
python3 demos/trash-dash-3/build.py
```

The generator checks the encounter census and uniqueness of the 112
encoded arrangements. See [album.py](album.py) for voicing and grooves,
[percussion.py](percussion.py) for sample synthesis and
[studio.py](studio.py) for CHR artwork. [sleeve.py](sleeve.py) draws
Crumbs on the rooftops with the red sock. His mask comes from
[the original game](../trash-dash/art.py). [lineup.py](lineup.py) draws the runner
portraits, flags and ready prompts. [band.py](band.py) packs the
runner animation pages. [borough.py](borough.py) builds the
district maps. [midnight.py](midnight.py) draws the story pages and
[midnight.s](midnight.s) handles reading controls. [hoot.py](hoot.py)
and [hoot.s](hoot.s) supply the last ship’s art and behavior.
[neighbors.py](neighbors.py) draws
the enemy poses and [encore.s](encore.s) handles stars and rewards.
[layouts.py](layouts.py) packs hand-authored terrain and checks that the
99 streets and the 16 rooms in [dens.py](dens.py) have distinct layouts.
The opening fork lives in the packer. The
remaining streets are in [coast.py](coast.py), [heights.py](heights.py)
and [finale.py](finale.py), in Start Course order. Find a hint for every
street in `build/trash-dash-3/courses.txt` alongside the linker map,
symbols and track list.

On macOS with the prepared Rack tree two directories above the checkout,
replay [Washday Row](washday.txt) from the title to Neon Market.

```shell
make -C tests BUILD=.build/audio SANITIZERS= .build/audio/racknes
mkdir -p build/trash-dash-3
DYLD_LIBRARY_PATH=../.. tests/.build/audio/racknes --replay \
    demos/trash-dash-3/TrashDash3.nes build/trash-dash-3/wash 48000 4440 \
    demos/trash-dash-3/washday.txt
```

For a shorter replay, watch Crumbs take all three stars and finish Sock
Hop without running, dashing or Bin Shield.

```shell
DYLD_LIBRARY_PATH=../.. tests/.build/audio/racknes --replay \
    demos/trash-dash-3/TrashDash3.nes build/trash-dash-3/perfect 48000 1140 \
    demos/trash-dash-3/sock-hop.txt
```

The [Tin Roof replay](den.txt) stops on the star board at frame 900
and enters the den with Down.

```shell
DYLD_LIBRARY_PATH=../.. tests/.build/audio/racknes --replay \
    demos/trash-dash-3/TrashDash3.nes build/trash-dash-3/den 48000 1020 \
    demos/trash-dash-3/den.txt
```

### Two-Player Course Checks

The [two-player runner](../../tests/td3.hpp) uses Start Course at the
lineup. Both pilots play through the normal controller ports with
Bin Shield off. It checks the course number and clear event. Each
invocation takes a ROM, course number, runner index, jump timing and
second controller pattern. Pattern 0 mirrors the leader, 1 jumps
independently and 2 periodically reverses.

```shell
for course in $(seq 1 99); do
    partner=1
    case "$course" in
        5|7|16|17|19|23|26|30|31|40|41|53|55|70|84|90|91|96|97) runner=1; rhythm=5 ;;
        13|18|50) runner=2; rhythm=35 ;;
        56) runner=1; rhythm=21 ;;
        68|95) runner=1; rhythm=33 ;;
        24|69) runner=3; rhythm=5; partner=2 ;;
        98) runner=3; rhythm=20; partner=2 ;;
        6|81|87) runner=1; rhythm=17; partner=2 ;;
        83) runner=0; rhythm=27; partner=2 ;;
        *) runner=0; rhythm=0 ;;
    esac
    DYLD_LIBRARY_PATH=../.. tests/.build/audio/racknes --td3-pair \
        demos/trash-dash-3/TrashDash3.nes "$course" "$runner" "$rhythm" "$partner" || exit 1
done
```

The [RackNES cartridge license](../../docs/licenses/LicenseRef-RackNES-Cartridge.txt)
covers this game, its source, artwork and score.
