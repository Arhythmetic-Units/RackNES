# Trash Dash 3 Encounter Key

Use these behavior contracts with the [course ledger](courses.md).
The reference supplies counts. The names, combat rules, state machines and
timings below are proposals for Trash Dash 3. Each key needs a distinct
playable response, even if several keys share one routine.

## Evidence And Counting Rules

On the local NES copy of Super Mario Bros. 3, SHA-256
`6ea0777ca520ba7ad7b0ea0f6452140d59aa0b1dffe5045cb1e8020dde10c267`,
I counted the enemy and item tables using Foundry's
[room offsets][rooms], [ID descriptions][ids] and [record format][format].
The supplied ROM is the only game data source. No reference files are
needed to build the sequel. The ledger keeps counts without coordinates,
spawn order, level geometry, program bytes, artwork or sound.

| District | Streets | P | R | M | H | Total threats | Variants | Boss records | Traversal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Washday | 6 | 50 | 4 | 21 | 17 | 92 | 24 | 2 | 17 |
| Market | 5 | 52 | 38 | 29 | 14 | 133 | 26 | 2 | 2 |
| Beach | 9 | 53 | 16 | 80 | 19 | 168 | 40 | 3 | 21 |
| Borough | 6 | 61 | 40 | 23 | 32 | 156 | 39 | 3 | 3 |
| Heights | 9 | 82 | 35 | 53 | 34 | 204 | 42 | 3 | 29 |
| Pier | 10 | 54 | 32 | 57 | 22 | 165 | 43 | 4 | 41 |
| Exchange | 9 | 63 | 60 | 57 | 11 | 191 | 38 | 3 | 11 |
| Dump | 2 | 34 | 18 | 76 | 122 | 250 | 50 | 6 | 1 |
| **All** | **56** | **449** | **243** | **396** | **271** | **1,359** | **105** | **26** | **125** |

There are 1,088 creature placements in the first three columns of behavior
counts. Weapons and repeating sources account for another 271. Among the
56 numbered streets alone the split is 363/124/242/36, or 765 threats.
Variants are unique within each scope. The 105 include direction, size and
attack differences across 73 creature and 32 weapon keys. They do not imply
105 independent species. The two final boss records represent alternate
approaches to one fight. The first sweeper ends with a regular elite.

### Repeat The Census

1.  Verify the full file digest above. Read the comma-separated room list
    at the pinned revision. For worlds 1 through 8 start at field four
    (one-based, hexadecimal file offset including the iNES header). Stop
    at ID `FF` on a record boundary. Count byte zero of each three-byte
    record. Fail on truncation or a missing terminator.
2.  Group by world and leading level number, including bonus, entrance,
    alternate and ending rooms. Group Dungeon by number (default 1), Ship
    with its boss, and all Tower parts as Lift. Group all Hammer Bros
    entries including hidden ones as Patrol. Treat individual room entries
    as authored slots even where the backing data repeats.
3.  Group Coin Ship as Bonus, Quicksand as Spill, Pyramid as Heap, plant
    gates as G, tanks as T1/T2, battleship as Barge, hand traps as H1-H3,
    the last airship as Jet, both Bowser entries as Final and Hidden Level
    as Cut. Count the hidden data separately from the required route.
    Exclude map, pipe transit, end castle and Anchors Away entries.
4.  Sum the keys below. Of 1,719 records, 1,510 are classified including
    bosses and devices. The remaining IDs are
    `00 07 08 25 41 52 94 98 99 9A AA AB B6 B8 BA BB D3 D4 D6`.
    Keep `D3` as a scroll hint only. Exclude unknowns such as `AB`.
    Record a discrepancy if a different revision produces other IDs.

This is a static estimate. Conditional rooms, unused data, generators,
terrain hazards, respawns and despawn rules change what a player meets.
Class assignments infer design complexity from ID descriptions. No full
campaign trace or disassembly established exact AI states, reachability,
timing or peak concurrency. Check the [two scales in 4-6][scale], the
[quiet fortress][quiet] and [three ambushes][traps] when reviewing outliers.
The new campaign makes ambushes optional and the hidden stage playable.

## Behavior Dictionary

Read codes and variants in matching order within each row. Reuse a state
machine with parameters only when the player can see the difference.
All times are proposed NTSC simulation frames at normal speed. Freeze
simulation on pause. Use game ticks independently of the audio clock.

### P - Patrol And Periodic Motion

Advance by a fixed path, resolve a surface or phase change and repeat.
Start walkers at 0.5 pixels per tick. Show one full safe cycle before a
forced crossing. A normal stomp bounces the player unless marked spiny.

| Keys | Family | Required variations and response |
| --- | --- | --- |
| 33 39 | Burr | Rooted snap or walking snap. Both spiny. Cross during retraction. |
| 3B 42 43 | Sardine | Skim, three rising skips or two sinking skips. Bounce from above. |
| 53 9E | Cinder | Stray arc or vertical vent. Glow for 24 ticks. Avoid either. |
| 6C 6D 6E 6F 80 | Tin jay | Walk off edges, reverse at edges, hop, bob vertically or fly level. Stomp strips the tin into a kickable can. |
| 70 71 72 77 | Street pests | Armored roller resists shots, spiny burr resists stomps, sock runs straight, minnow swims in a lane. |
| 7A 7B 7C 7E | Oversized pests | Large cliff walker, edge guard, runner or hopper. Two bounces shrink then clear. |
| 9F | Mailbird | Carry a rider for 48 ticks, dip, then recover. Side contact hurts. |

### R - Reactive And Gated Motion

Wait for facing, distance or phase, signal for at least 18 ticks, commit,
then recover for at least 24. Once committed, keep the attack direction.
Test both approaching and deliberately withholding the trigger.

| Keys | Family | Required variations and response |
| --- | --- | --- |
| 2F 30 | Shy thief | Follow unseen in air or on foot. Stop when either nearby player faces it. |
| 31 32 | Barnacle | Extend along a ceiling or floor seam. Step into the vacated half. |
| 56 57 | Side jaw | Left or right strike. A tight spring predicts reach. |
| 59 | Fuse | Chase the last footfall in delayed segments. Jump across its trailing gap. |
| 68 69 6B | Ambusher | Fall and roll, fall spines first or jump from a shaking carton. Sidestep the marked landing. |
| 7D 7F | Giant peg | Pause near players or close regardless of proximity. Shadow spans two tiles. |
| 8A 8B 8C 8F | Ram | Fall, sweep left, sweep right or dive diagonally left. Cross during retraction. |
| A0 A1 A2 A3 | Snap peg | Floor and ceiling proximity stops followed by floor and ceiling fixed cycles. Run past the hinge. |

### M - Multi-State Actors

Require a tell, a committed action, an interrupt or evasion opportunity
and a recovery. Use 24 ticks of warning and 36 of recovery as starting
values. Capture the nearest living target at windup, breaking ties toward
player one. Children use bounded slots. If full, hold the parent in its
harmless tell until a slot opens. Test interruption, miss and re-entry.

| Keys | Family | Required variations and response |
| --- | --- | --- |
| 29 2A 3D 46 | Juggler | Wind up and lob, balance overhead, walk while juggling or pop from a chute. Steal the ball on a low bounce. |
| 2B 2D | Rider | Eject a spring stamp on stomp or breach from a moving shadow and retreat on a missed bite. |
| 3F 40 | Salvager | Crumple and rebuild after 96 ticks or pick up and throw a loose tin. Remove the tin to interrupt. |
| 50 55 58 | Hot parcel | Spawn lit, ignite on contact or shed a burning tail before bursting. Kick during the blink. |
| 61 62 63 64 | Swimmers | Escort a brood, pulse toward a swimmer, launch returning young or leap on approach. Slip behind during the turn. |
| 67 6A | Nursery | Fan out seeds then close, or release circling young then regroup. Dive through the opening. |
| 73 74 | Kite | Lose wings and run, or drop hitchhikers first. Shake them off with a jump. |
| 81 82 83 86 87 | Collectors | Lob high, throw a returning lid, shadow and drop, slam with a ground wave or fire a low pair. Attack the recovery. |
| 89 | Guard dog | Strain, lunge to the chalk line, recoil. Jump the tether on return. |
| A4 A5 A6 A7 | Spitter | Floor or ceiling with proximity pause, then floor or ceiling without pause. Lock aim when the bud opens. |
| AD AF BE | Spotters | Hatch thrower that stays down, spotlight that circles then dives, or hatch thrower that resurfaces. Cross after commitment. |

### H - Weapons And Generators

Mark the source before firing. Start with a 96-tick period, 24-tick tell
and one live volley per source. Use authored phase offsets. Stop emission
outside the active room. Count the source once regardless of output.

| Keys | Family | Required variations and response |
| --- | --- | --- |
| 51 5A 5B 5E 5F 60 | Rotor | Paired reverse, single forward, single reverse, opposed horizontal, opposed vertical or paired forward. Mark the hub and duck the sweep. |
| 75 9D AC B1 B2 | Exhaust | Traveling flare or fixed up, left, right or down jet. Pass on the cooling puff. |
| B4 B5 BC BD BF | Dispenser | Leaping school, spiny school, straight bolt, single course correction or four-way burst. Bait before crossing. |
| C0 C1 CE CF | Chute | Runners left/right or lit parcels left/right. Leave a safe ledge above the discharge. |
| C2 C3 CD | Riveter | Left, large left or large right. Signal large shots with a double flash. |
| C4 C5 C6 C7 | Peg gun | Up-left, up-right, down-left or down-right. Cross below or above its fixed line. |
| C8 C9 CA CB | Twin gun | Same directions in order, second shot delayed 16 ticks. Wait for both. |
| D0 | Scanner | Mark a lane, pulse, then darken for traversal. Keep the warning visible when muted. |

### T - Traversal And B - Bosses

| Keys | Device or role | Required variations |
| --- | --- | --- |
| 24 2C 26 | Floe | Fast drift, slow drift or rider start. |
| 27 28 37 38 | Tray | Long horizontal, long vertical, short horizontal or short vertical. |
| 2E 36 3A 3C 3E 44 | Lift | Rise, drift then drop, falling chain, follow wire, bob on water or drop on weight. |
| 5D 65 66 | Current | Vortex, updraft or downdraft. Apply to both players independently. |
| 90 91 92 93 AE | Spindle | Rider spin, constant spin, pulse forward, pulse backward or screw travel underfoot. |
| 4B 4C | Foreman | Ground charge or wing dive. Use the room machine to expose the boss, then stomp. Add a feint and a shorter recovery on successive hits. |
| 0E 18 | Captain | District captain or final Collector. Follow the [boss plan](../011-trash-dash-3-creative-direction.md#captains). |

## Encounter Acceptance

Generate an audit from the sequel's source manifests. Split each ledger
key at lowercase `x`, default multiplicity to one and compare the complete
multiset per row before packing. Require exact totals across both paths,
including optional rooms. Report reached rows separately from packed rows.
Never fill a deficit with an unreachable placement, a cosmetic swap or a
second count of the same actor after camera re-entry.

For each variant replay its tell, hit, avoidance and recovery where
applicable. Log spawn, first threat, last threat, despawn and maximum
simultaneous actors and projectiles in the test harness. Test every fork
from each side, both scales of 4-6, all 16 floes of 6-2, the empty approach
of 7-F1 and the 39-source sweeper. Check that 8-Final can trigger only
one victory. Compare solo and co-op traces for starvation, invisible hits,
unavoidable overlaps and lost checkpoint state.

[rooms]: https://github.com/mchlnix/SMB3-Foundry/blob/d907aafd91705737ac1c728c137b2c9c44379a2e/data/levels.dat
[ids]: https://github.com/mchlnix/SMB3-Foundry/blob/d907aafd91705737ac1c728c137b2c9c44379a2e/data/objects.dat
[format]: https://github.com/mchlnix/SMB3-Foundry/blob/d907aafd91705737ac1c728c137b2c9c44379a2e/smb3parse/objects/enemy_item.py
[scale]: https://www.mariowiki.com/World_4-6_(Super_Mario_Bros._3)
[quiet]: https://www.mariowiki.com/World_7-Fortress_1
[traps]: https://www.mariowiki.com/World_8-Hand_Traps
