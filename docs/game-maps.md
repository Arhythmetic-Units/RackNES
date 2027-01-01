# CV Genie Mapping Sources

The shipped catalog is in [GameMaps.hpp](../src/GameMaps.hpp). The first ten
maps were reviewed on 2026-09-30. The next 90 were reviewed on 2026-12-28.
See the [initial catalog](../specs/archive/003-cv-genie-game-catalog.md) and
[100-map expansion](../specs/archive/010-cv-genie-100.md) for validation and
limitations. Map 100 is the original [Orbit 16](../demos/orbit-16/README.md)
synth bundled with RackNES. Its [cartridge source](../demos/orbit-16/main.s)
defines the input bytes at `$60-$67` and output bytes at `$70-$77`.
Map 101 is [Pulse Bay](../demos/pulse-bay/README.md#cv-genie). Its
[cartridge source](../demos/pulse-bay/main.s) uses the same address ranges
with different controls. The earlier standalone build (`3383B928`) lacks
this interface. Load the bundled version for CV Genie support.

Map 102 is [Breakbeat Bandit](../demos/breakbeat-bandit/README.md#cv-genie).
Its [cartridge source](../demos/breakbeat-bandit/main.s) reads controls at
`$60-$67` and publishes step, slice and trigger data at `$70-$77`.

Map 103 is [Radio 1985](../demos/radio-1985/README.md#cv-genie).
The [receiver](../demos/radio-1985/main.s) reads `$60-$67` and publishes
tuning, signal and audio state at `$70-$77`.

Map 104 is [Raster Dreams](../demos/raster-dreams/README.md#cv-genie).
The [cartridge](../demos/raster-dreams/main.s) reads `$60-$67` and publishes
motion, phase and gates at `$70-$77`. The sonar game adds discovery outputs
at `$79-$7C`. The original visualizer leaves these at zero.

Map 105 is [Chaos Cartridge](../demos/chaos-cartridge/README.md#cv-genie).
The [simulation](../demos/chaos-cartridge/main.s) reads controls at
`$60-$6F` and publishes values, gates and counters at `$70-$82`.

Map 106 is [Bit Crusher](../demos/bit-crusher/README.md#cv-genie).
The [sequencer](../demos/bit-crusher/main.s) reads controls at
`$60-$6C` and publishes drum gates, accent, step, bar, clock and generator
state at `$70-$7A`. The original build lacks the last two entries on each side.

Map 107 is [Noise Department](../demos/noise-department/README.md#cv-genie).
The [cartridge](../demos/noise-department/main.s) consumes controls at
`$60-$67` and publishes pitch, levels and performance state at `$70-$77`.

Map 108 is [Trash Dash](../demos/trash-dash/README.md#cv-genie).
The [cartridge](../demos/trash-dash/genie.s) consumes inputs at
`$600-$60E`, reserves `$610-$61F` for its own copies, counts events at
`$620-$642` and publishes state at `$650-$65B`. Jukebox, Lives, Cookies
and Dens read `$48B`, `$05`, `$07` and `$78` directly. Each event counter
change, including wraparound, triggers a 1 ms pulse.

Start Course and Course use 1 through 32. Dens uses 0 through 32.
The rescue campaign sends Enter Boss for the boar and again for King Hoot
in 8-4. Only the second fight clears the course. Recognized nine-course
ROMs retain their original voltage ranges.

Map 109 is [Trash Dash 3](../demos/trash-dash-3/README.md#cv-genie).
It shares the original mailbox and counter layout. Track spans 1 to 112
and Start Course spans 1 to 99. District reads `$48F` and Dock reads
`$65E`. Board Ship and Rescue use counters at `$65C` and `$65D`.
The Start / Pause trigger at the title bypasses the opening story. The last truck
awards one clear after the escape. Win fires once when the ending
begins, regardless of how long the player spends on each page.

Both games keep the previous Mushroom and Star Shot assignments as Burger
and Bubble Shot. Soda and Feather use positions appended to each output
list at addresses `$641` and `$642`. Trash Dash 3 adds Sock and Magnet at
`$643` and `$644`. The new triggers require the updated cartridges.

## Automatic Map Selection

RackNES computes CRC-32 over the declared PRG ROM followed by CHR ROM.
The iNES header, trailing bytes, and filename do not enter the checksum.
For CHR RAM cartridges, only the PRG ROM contributes. Compare against the
headerless `.unh` entries in the [No-Intro NES catalog](https://github.com/libretro/libretro-database/blob/master/metadat/no-intro/Nintendo%20-%20Nintendo%20Entertainment%20System.dat).
A checksum for the entire `.nes` file includes the header and will differ.

| Map | Release | CRC-32 |
| --- | --- | --- |
| Bit Crusher | Bundled drum machine, original | `9452BA0C`, `724B47C1` |
| Breakbeat Bandit | Bundled sampler, original | `4CD04D58`, `8096F1A8` |
| Chaos Cartridge | Bundled modulation source | `79D675C6` |
| Radio 1985 | Bundled receiver | `66DCBAC3` |
| Noise Department | Bundled sound effects | `29938247` |
| Trash Dash | Bundled platformer and jukebox | `94F04AEB`, `62BB44C7`, `932CA6D4`, `CAD077BE`, `69150F9F`, `3205B738`, `A89DACD2`, `BE2AD410`, `A2C45C4D`, `A17412B2`, `391BF40E`, `7FB2C1E3`, `FC8F9D21` |
| Trash Dash 3 | Bundled platformer and jukebox | `1233DE14`, `EA0F3429`, `E9365A3A`, `4B83DDF5`, `966DAA34`, `CD72C84D`, `E89C169D`, `3132E27A`, `B47F9DA8`, `2874CEFE`, `E804BAD9`, `15C6D254`, `26A36523`, `809CA90A`, `0646AC5A` |
| Orbit 16 | Bundled synth | `B976907C` |
| Pulse Bay | Bundled synth | `3CB3E1C7` |
| Raster Dreams | Ambient score, sonar game, original visualizer | `5C3AC50C`, `E1D03BE8`, `65258BA5` |
| Super Mario Bros. | World | `D445F698` |
| The Legend of Zelda | USA, USA Rev 1 | `3FE272FB`, `EAF7ED72` |
| Mega Man | USA | `6EE4BB0A` |
| Mega Man 2 | USA | `0FCFC04D` |
| Castlevania | USA, USA Rev 1 | `0AC1AA8F`, `B668C7FC` |
| Castlevania II: Simon's Quest | USA | `C471E42D` |
| Contra | USA | `F6035030` |
| Metroid | USA | `70080810` |
| Ninja Gaiden | USA | `7C4A72D8` |
| Tetris (Nintendo) | USA | `1394F57E` |

The checksum selects a candidate map. Verify the RAM layout separately when
adding a revision. Keep `gameForCRC` in [GameMaps.hpp](../src/GameMaps.hpp),
the tables here, and the [selection checks](../tests/cv_genie.cpp) in sync.
Reuse the existing game ID for revisions with the same layout. Never infer
a match from a filename, mapper number, or similar title.

## Selection And Quality Bar

The first ten maps targeted familiar action franchises and Nintendo Tetris
on mappers 0--3. The expansion also uses mappers 4, 7 and 9. The target for new maps is the original
North American NES cartridge. Sources often omit exact PRG revisions, so that
is a target scope, not an independently verified ROM fingerprint. Regional
versions, FDS games, multicarts, and hacks are not covered by the same promise.
See the separate benchmark below for the 100-map catalog.

Genie writes an entire byte to internal RAM, $0001--$07FF. Address zero is an
empty-message sentinel; cartridge RAM, ROM patches, and memory-mapped I/O
cannot be used. New controls avoid pointers, packed decimal, sparse enums,
and multi-byte state. Full-byte coordinate/timer ranges describe storage,
not safety in every scene. Even valid coordinates can cause collision glitches;
holding a timer can prevent a transition or sustain sound indefinitely.

New source-derived names are concise project labels; source descriptions and
code are not imported wholesale. The legacy maps retain their original
attribution and every saved assignment, including experimental controls that
would not meet the narrower admission criteria for new maps.

## Source And Range Decisions

### Existing Maps: IDs 0--1

Lejandra Matos-Rodríguez (System Delexandra,
[@anlexmatos](https://github.com/anlexmatos)) implemented the original
Super Mario Bros. and The Legend of Zelda maps as part of CV Genie.

Super Mario Bros. and The Legend of Zelda retain all 53 and 55 entries,
respectively, with unchanged order, names, byte endpoints, and trigger modes.
Their inherited catalog does not identify precise ROM revisions. Sources:
[SMB RAM map](https://datacrystal.tcrf.net/wiki/Super_Mario_Bros./RAM_map),
[Zelda RAM map](https://datacrystal.tcrf.net/wiki/The_Legend_of_Zelda/RAM_map),
and the [SMB enemy-direction disassembly](https://6502disassembly.com/nes-smb/SuperMarioBros.html#SymEnemy_MovingDir).
This expansion does not re-audit or silently revise those controls.

### Mega Man: ID 2, Mapper 2

The [RAM map](https://datacrystal.tcrf.net/wiki/Mega_Man/RAM_map) identifies
health at $006A, weapon energy at $006B--$0071 (0--28), lives at $00A6
(0--99; avoid the game-over high bit), and the damage timer at $0055
(0--111). Each energy byte has its own assignment. No weapon-unlock bitfield
or score digits are exposed. [NESdev's UxROM reference](https://www.nesdev.org/wiki/UxROM)
identifies this cartridge family, also used by Castlevania and Contra.

### Mega Man 2: ID 3, Mapper 1

The [RAM map](https://datacrystal.tcrf.net/wiki/Mega_Man_2/RAM_map) supplies
position $0460/$04A0, health $06C0, tanks $00A7, lives $00A8, damage timer
$004B, and palette delay $0355. Health is limited to 28; tanks to 4 to avoid
invalid passwords; lives to 99. Coordinates and timers use 0--255. Zero
palette delay disables cycling; its effect depends on the stage. The
[NESMaps memory-code reference](https://mail.nesmaps.com/maps/MegaMan2/MegaMan2.html)
corroborates full health as $1C at $06C0. The
[cartridge entry](https://datacrystal.tcrf.net/wiki/Mega_Man_2) identifies MMC1.

### Castlevania: ID 4, Mapper 2

The [RAM map](https://datacrystal.tcrf.net/wiki/Castlevania_%28NES%2C_Famicom_Disk_System%29/RAM_map)
identifies Simon as object slot zero: position $038C/$0354; damage timer
$005B; stun timer $0047. These use byte ranges. Lives $002A use 1--99:
one is the last life, unlike Contra's zero-based spare-life count. Sparse
subweapon IDs and multi-byte timer/score fields are omitted. Only the NES
cartridge is targeted, despite the source page also mentioning FDS.

### Castlevania II: Simon's Quest: ID 5, Mapper 1

The [RAM map](https://datacrystal.tcrf.net/wiki/Castlevania_II%3A_Simon%27s_Quest/RAM_map)
defines object fields as $0300 + property * 18 + slot, with **decimal** 18.
Simon is slot zero: X property 4 gives $0348; Y property 2 gives $0324;
facing property 16 gives $0420; damage timer property 28 gives $04F8.
Position/timer use byte ranges; facing toggles 0/1. Whip $0434 is the dense
0--4 enumeration. Health and packed counters are omitted. The
[US board record](https://nescartdb.com/profile/view/1126/castlevania-ii-simons-quest)
identifies mapper 1.

### Contra: ID 6, Mapper 2

The [RAM map](https://datacrystal.tcrf.net/wiki/Contra_%28NES%29/RAM_map) and
[US disassembly RAM symbols](https://github.com/vermiceli/nes-contra-us/blob/main/src/ram.asm)
identify player X at $0334/$0335, Y at $031A/$031B, spare lives at $32/$33,
weapons at $AA/$AB, and barrier timers at $B0/$B1. Positions use byte ranges.
Lives are intentionally capped at 9; zero means the final active life.
Weapons use only 0--4, explicitly clearing the rapid-fire flag. Timers use
0--128, the ordinary barrier duration (the source also notes 144 in level 7).
Player 2 controls require active two-player play. The Japanese cartridge's
VRC2 hardware and Probotector variants are outside this map's target.

### Metroid: ID 7, Mapper 1

The [US disassembly](https://6502disassembly.com/nes-metroid/Metroid_USA.html)
defines ObjectX/$030E and ObjectY/$030D as room coordinates, not screen
coordinates. MissileToggle/$010E is 0/1 and grants no ammunition. The four
music frame counters at $0640--$0643 control per-channel progression; they
use 0--255. Holding a counter can stall that channel; disconnect to release.
Health is packed and missile inventory is at $6879 outside Genie's writable
RAM, so both are omitted. The [cartridge entry](https://datacrystal.tcrf.net/wiki/Metroid)
identifies MMC1. The Japanese FDS version is excluded.

### Ninja Gaiden: ID 8, Mapper 1

The [RAM map](https://datacrystal.tcrf.net/wiki/Ninja_Gaiden/RAM_map)
defines whole-pixel position $86/$8A, health $65 (0--16), lives $76, and
$62 as the 60-frame countdown that decrements the stage timer. Lives are
conservatively capped at 9; the countdown uses 0--60. Holding it can stop
stage-time progression. Do not substitute $66 for enemy health: it is only
the displayed boss bar. The [cartridge entry](https://datacrystal.tcrf.net/wiki/Ninja_Gaiden)
identifies MMC1. No claim is made for Shadow Warriors or mapper-conversion hacks.

### Tetris (Nintendo): ID 9, Mapper 1

The [RAM map](https://datacrystal.tcrf.net/wiki/Tetris_%28NES%2C_Nintendo%29/RAM_map)
identifies falling-piece column/row $40/$41, fall timer $45, horizontal
repeat timer $46, and music choice $C2 (0--3). Columns are limited to 0--9
and rows to 0--19 for the 10-by-20 board; this does not account for piece
shape or occupied cells. Timers use byte ranges. The game may apply music
selection only when its sound routine next reads it. Score/line BCD, speed
lookup indices, and next-piece orientation IDs are omitted. The
[cartridge entry](https://datacrystal.tcrf.net/wiki/Tetris_%28NES%29)
identifies MMC1. This is not Tengen Tetris.

## Additional Cartridges And RAM Sources

The 90 additions use named RAM locations from the linked Libretro NES
records. Each cartridge link points to its source file. Match by address
in the file, using hexadecimal before the colon and hexadecimal values
after it. Ignore encoded ROM patches. BurgerTime instead gives decimal
addresses 90 and 92. Galaga lives come from [Gym Retro][galaga].
The CRC column uses the [headerless catalog][dat]. The mapper comes from
the matching CRC in [Nestopia][boards]. A target checksum identifies the
intended cartridge, not proof of range safety or board compatibility.
For Golf and Ice Climber the region labels differ between databases.
Use the CRC shown here, not an inferred regional match.

The linked records often document a single forced value. **Treat these
maps as experimental.** Ranges in the header are engineering choices for
CV sweeps. They do not establish that a game accepts every intermediate
value or that a variable is active in every scene. Start with Output Genie
and a snapshot. Input writes to counters can stall events or alter progress,
including progress saved by a battery-backed game.

-   Use 1--255 for audio countdowns, avoiding the zero boundary. In
    [Super Mario Bros. 3][smb3], count bytes from $04D0 for the five rests,
    two pulse lengths and sound pause. Suit IDs run from 0 to 6 and the
    P meter tops out at $7F. In [Super Mario Bros. 2][smb2], use the current
    note lengths, not their initial values or stream offsets. In
    [Mega Man 3][mm3], the four remaining lengths start at $0738.
    Mega Man 6 exposes the raw tempo byte, with no BPM calibration.
-   For timers, speeds, ammunition and power, use the documented example
    as a working upper bound where available. Use the full byte for raw
    speed and timer fields documented at $FF. Limit enemy and scroll speed
    to 0--7 where the record identifies a speed but gives only zero.
    Life Force ship speed uses a smaller 0--4 window. R.C. Pro-Am applies
    the player's 128 limit to all four cars. Jump boosts are experimental
    raw magnitudes. Avoid interpreting motion fields as physical units.
-   Use a single decimal digit for individual digits and short clock
    windows, never a packed multi-digit sweep. Cap strikes and outs at
    two, balls at three, volleyball points at fourteen, and strokes at
    nine. Use positive lower bounds on lives and health to avoid forcing
    a loss. Small inventories and health use the example count or a
    smaller window. Dr. Mario uses the 0--20 starting levels and 1--4
    remaining viruses. Ice Climber uses the 32 title selections. Tetris 2
    uses three speed settings. Toggles assume a clear byte of zero and an
    active byte of one. They issue one write per edge, not a held lock.

[galaga]: https://github.com/openai/retro/blob/094531b16221d9199c2e9b7913259ba448c57e37/retro/data/stable/GalagaDemonsOfDeath-Nes/data.json
[dat]: https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/metadat/no-intro/Nintendo%20-%20Nintendo%20Entertainment%20System.dat
[boards]: https://github.com/0ldsk00l/nestopia/blob/7b5c87d8dc3c817211545449683d1fcd897324ca/NstDatabase.xml
[smb3]: https://github.com/captainsouthbird/smb3/blob/09b1bd81a788de8ceec664a34094e84ddb463117/smb3.asm
[smb2]: https://github.com/Xkeeper0/smb2/blob/b73415e1953d7fdffd4957d5fb43fa7a13844c1c/src/ram.asm
[mm3]: https://github.com/lsmmega/mm3/blob/8ecd0a9247ed17709e8cd9cc692c38288daa2bc5/ram/ram.asm

| ID | Map | Target cartridge and RAM record | Mapper | CRC-32 | NESplay rank |
| --- | --- | --- | --- | --- | --- |
| 10 | Super Mario Bros. 3 | [Super Mario Bros. 3 (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Super%20Mario%20Bros.%203%20%28USA%29.cht) | 4 | `A0B0B742` | 1 |
| 11 | Golf | [Golf (USA, Asia) (En)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Golf%20%28USA%29.cht) | 0 | `E7D2C49D` | 2 |
| 12 | Tecmo Super Bowl | [Tecmo Super Bowl (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Tecmo%20Super%20Bowl%20%28USA%29.cht) | 4 | `179A0D57` | 4 |
| 13 | DuckTales | [DuckTales (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/DuckTales%20%28USA%29.cht) | 2 | `EFB09075` | 7 |
| 14 | Dr. Mario | [Dr. Mario (Japan, USA) (En)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Dr.%20Mario%20%28Japan%2C%20USA%29.cht) | 1 | `198C2F41` | 8 |
| 15 | Wario's Woods | [Wario's Woods (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Wario%27s%20Woods%20%28USA%29.cht) | 4 | `F79A75D7` | 9 |
| 16 | Bad News Baseball | [Bad News Baseball (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Bad%20News%20Baseball%20%28USA%29.cht) | 1 | `40DAFCBA` | 13 |
| 17 | Excitebike | [Excitebike (Japan, USA) (En)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Excitebike%20%28Japan%2C%20USA%29.cht) | 0 | `49AEB3A6` | 11 |
| 18 | Battletoads | [Battletoads (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Battletoads%20%28USA%29.cht) | 7 | `279710DC` | 15 |
| 19 | Donkey Kong | [Donkey Kong (World) (Rev 1)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Donkey%20Kong%20%28World%29%20%28Rev%201%29.cht) | 0 | `6F97C721` | 14 |
| 20 | Spy Hunter | [Spy Hunter (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Spy%20Hunter%20%28USA%29.cht) | 3 | `C7197FB1` | 17 |
| 21 | Little League Baseball | [Little League Baseball - Championship Series (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Little%20League%20Baseball%20-%20Championship%20Series%20%28USA%29.cht) | 1 | `859C65E1` | 18 |
| 22 | Paperboy | [Paperboy (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Paperboy%20%28USA%29.cht) | 3 | `32086826` | 19 |
| 23 | Tecmo Bowl | [Tecmo Bowl (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Tecmo%20Bowl%20%28USA%29.cht) | 1 | `CE00022D` | 22 |
| 24 | R.C. Pro-Am | [R.C. Pro-Am (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/R.C.%20Pro-Am%20%28USA%29.cht) | 7 | `DD062F9C` | 23 |
| 25 | Mario Bros. | [Mario Bros. (World)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Mario%20Bros.%20%28World%29.cht) | 0 | `C4C3949A` | 24 |
| 26 | Ice Climber | [Ice Climber (USA, Europe, Asia) (En)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Ice%20Climber%20%28USA%2C%20Europe%2C%20Korea%29.cht) | 0 | `FB98D46E` | 27 |
| 27 | Double Dragon | [Double Dragon (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Double%20Dragon%20%28USA%29.cht) | 1 | `0F1CC048` | 26 |
| 28 | Super Mario Bros. 2 | [Super Mario Bros. 2 (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Super%20Mario%20Bros.%202%20%28USA%29.cht) | 4 | `57AC67AF` | 21 |
| 29 | Xenophobe | [Xenophobe (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Xenophobe%20%28USA%29.cht) | 1 | `711896B8` | 28 |
| 30 | Galaga | [Galaga - Demons of Death (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Galaga%20-%20Demons%20of%20Death%20%28USA%29.cht) | 0 | `1DB07C0D` | 29 |
| 31 | Pac-Man (Namco) | [Pac-Man (USA) (Namco)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Pac-Man%20%28USA%29%20%28Namco%29.cht) | 0 | `9E4E9CC2` | 32 |
| 32 | Final Fantasy | [Final Fantasy (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Final%20Fantasy%20%28USA%29.cht) | 1 | `CEBD2A31` | 31 |
| 33 | BurgerTime | [BurgerTime (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/BurgerTime%20%28USA%29.cht) | 0 | `DAF9D7E3` | 35 |
| 34 | Jaws | [Jaws (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Jaws%20%28USA%29.cht) | 3 | `27D14A54` | 38 |
| 35 | 1942 | [1942 (Japan, USA) (En)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/1942%20%28Japan%2C%20USA%29.cht) | 0 | `171251E3` | 37 |
| 36 | Volleyball | [Volleyball (USA, Europe)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Volleyball%20%28USA%2C%20Europe%29.cht) | 0 | `27777635` | 39 |
| 37 | Zelda II: The Adventure of Link | [Zelda II - The Adventure of Link (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Zelda%20II%20-%20The%20Adventure%20of%20Link%20%28USA%29.cht) | 1 | `BA322865` | 40 |
| 38 | 10-Yard Fight | [10-Yard Fight (USA, Europe)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/10-Yard%20Fight%20%28USA%2C%20Europe%29.cht) | 0 | `3D564757` | 43 |
| 39 | Baseball Simulator 1.000 | [Baseball Simulator 1.000 (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Baseball%20Simulator%201.000%20%28USA%29.cht) | 1 | `1F6EA423` | 46 |
| 40 | The Blue Marlin | [Blue Marlin, The (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Blue%20Marlin%2C%20The%20%28USA%29.cht) | 4 | `F37BEFD5` | 44 |
| 41 | Baseball | [Baseball (USA, Europe)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Baseball%20%28USA%2C%20Europe%29.cht) | 0 | `AFDCBD24` | 45 |
| 42 | Teenage Mutant Ninja Turtles | [Teenage Mutant Ninja Turtles (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Teenage%20Mutant%20Ninja%20Turtles%20%28USA%29.cht) | 1 | `EE921D8E` | 42 |
| 43 | Pro Wrestling | [Pro Wrestling (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Pro%20Wrestling%20%28USA%29.cht) | 2 | `E6F08E93` | 47 |
| 44 | Dragon Warrior II | [Dragon Warrior II (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Dragon%20Warrior%20II%20%28USA%29.cht) | 1 | `8C5A784E` | 50 |
| 45 | Bomberman II | [Bomberman II (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Bomberman%20II%20%28USA%29.cht) | 1 | `1EBB5B42` | 36 |
| 46 | Hydlide | [Hydlide (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Hydlide%20%28USA%29.cht) | 0 | `77BF8B23` | 49 |
| 47 | Tecmo NBA Basketball | [Tecmo NBA Basketball (USA) (NES-BK)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Tecmo%20NBA%20Basketball%20%28USA%29%20%28NES-BK%29.cht) | 4 | `2651F227` | 48 |
| 48 | Mega Man 3 | [Mega Man 3 (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Mega%20Man%203%20%28USA%29.cht) | 4 | `603AAA57` | - |
| 49 | Mega Man 4 | [Mega Man 4 (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Mega%20Man%204%20%28USA%29.cht) | 4 | `2BC67AA8` | - |
| 50 | Mega Man 5 | [Mega Man 5 (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Mega%20Man%205%20%28USA%29.cht) | 4 | `3EDCF7E8` | - |
| 51 | Mega Man 6 | [Mega Man 6 (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Mega%20Man%206%20%28USA%29.cht) | 4 | `988798A8` | - |
| 52 | Mike Tyson's Punch-Out!! | [Mike Tyson's Punch-Out!! (Japan, USA) (En)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Mike%20Tyson%27s%20Punch-Out%21%21%20%28Japan%2C%20USA%29.cht) | 9 | `92A2185C` | - |
| 53 | Kirby's Adventure | [Kirby's Adventure (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Kirby%27s%20Adventure%20%28USA%29.cht) | 4 | `D7794AFC` | - |
| 54 | Ninja Gaiden II | [Ninja Gaiden II - The Dark Sword of Chaos (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Ninja%20Gaiden%20II%20-%20The%20Dark%20Sword%20of%20Chaos%20%28USA%29.cht) | 4 | `B780521C` | - |
| 55 | Ninja Gaiden III | [Ninja Gaiden III - The Ancient Ship of Doom (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Ninja%20Gaiden%20III%20-%20The%20Ancient%20Ship%20of%20Doom%20%28USA%29.cht) | 4 | `902E3168` | - |
| 56 | Super C | [Super C (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Super%20C%20%28USA%29.cht) | 4 | `305B4E62` | - |
| 57 | Adventure Island | [Adventure Island (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Adventure%20Island%20%28USA%29.cht) | 3 | `F8A713BE` | - |
| 58 | Adventure Island II | [Adventure Island II (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Adventure%20Island%20II%20%28USA%29.cht) | 4 | `771C8855` | - |
| 59 | Adventure Island 3 | [Adventure Island 3 (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Adventure%20Island%203%20%28USA%29.cht) | 4 | `BFBFD25D` | - |
| 60 | Batman: The Video Game | [Batman - The Video Game (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Batman%20-%20The%20Video%20Game%20%28USA%29.cht) | 4 | `13C6617E` | - |
| 61 | Batman Returns | [Batman Returns (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Batman%20Returns%20%28USA%29.cht) | 4 | `C247A23D` | - |
| 62 | Bionic Commando | [Bionic Commando (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Bionic%20Commando%20%28USA%29.cht) | 1 | `D2574720` | - |
| 63 | Blaster Master | [Blaster Master (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Blaster%20Master%20%28USA%29.cht) | 1 | `3F0FD764` | - |
| 64 | Bomberman | [Bomberman (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Bomberman%20%28USA%29.cht) | 0 | `DB9DCF89` | - |
| 65 | Bubble Bobble | [Bubble Bobble (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Bubble%20Bobble%20%28USA%29.cht) | 1 | `5E900522` | - |
| 66 | Chip 'n Dale: Rescue Rangers | [Chip 'n Dale - Rescue Rangers (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Chip%20%27n%20Dale%20-%20Rescue%20Rangers%20%28USA%29.cht) | 1 | `8BF29CB6` | - |
| 67 | Chip 'n Dale: Rescue Rangers 2 | [Chip 'n Dale - Rescue Rangers 2 (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Chip%20%27n%20Dale%20-%20Rescue%20Rangers%202%20%28USA%29.cht) | 1 | `FC5783A7` | - |
| 68 | Double Dragon II | [Double Dragon II - The Revenge (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Double%20Dragon%20II%20-%20The%20Revenge%20%28USA%29.cht) | 4 | `13C774DD` | - |
| 69 | Double Dragon III | [Double Dragon III - The Sacred Stones (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Double%20Dragon%20III%20-%20The%20Sacred%20Stones%20%28USA%29.cht) | 4 | `50FD0CC6` | - |
| 70 | Dragon Warrior | [Dragon Warrior (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Dragon%20Warrior%20%28USA%29.cht) | 1 | `3B3F88F0` | - |
| 71 | DuckTales 2 | [DuckTales 2 (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/DuckTales%202%20%28USA%29.cht) | 2 | `73C7FCF4` | - |
| 72 | Galaxy 5000 | [Galaxy 5000 - Racing in the 51st Century (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Galaxy%205000%20-%20Racing%20in%20the%2051st%20Century%20%28USA%29.cht) | 4 | `1D20A5C6` | - |
| 73 | Gradius | [Gradius (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Gradius%20%28USA%29.cht) | 3 | `350D835E` | - |
| 74 | Gun.Smoke | [Gun.Smoke (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Gun.Smoke%20%28USA%29.cht) | 2 | `A8784932` | - |
| 75 | Jackal | [Jackal (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Jackal%20%28USA%29.cht) | 2 | `1D5B03A5` | - |
| 76 | Kid Icarus | [Kid Icarus (USA, Europe)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Kid%20Icarus%20%28USA%2C%20Europe%29.cht) | 1 | `D9F0749F` | - |
| 77 | Kung Fu | [Kung Fu (Japan, USA) (En)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Kung%20Fu%20%28Japan%2C%20USA%29.cht) | 0 | `D5C64257` | - |
| 78 | Life Force | [Life Force (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Life%20Force%20%28USA%29.cht) | 2 | `C4BC85A2` | - |
| 79 | Marble Madness | [Marble Madness (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Marble%20Madness%20%28USA%29.cht) | 7 | `09874777` | - |
| 80 | Metal Gear | [Metal Gear (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Metal%20Gear%20%28USA%29.cht) | 2 | `817431EC` | - |
| 81 | Phantom Fighter | [Phantom Fighter (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Phantom%20Fighter%20%28USA%29.cht) | 1 | `CC37094C` | - |
| 82 | Rad Racer | [Rad Racer (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Rad%20Racer%20%28USA%29.cht) | 1 | `8B9D3E9C` | - |
| 83 | RoadBlasters | [RoadBlasters (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/RoadBlasters%20%28USA%29.cht) | 1 | `8ADA3497` | - |
| 84 | RoboCop | [RoboCop (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/RoboCop%20%28USA%29.cht) | 4 | `192D546F` | - |
| 85 | Rockin' Kats | [Rockin' Kats (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Rockin%27%20Kats%20%28USA%29.cht) | 4 | `8927FD4C` | - |
| 86 | Rygar | [Rygar (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Rygar%20%28USA%29.cht) | 2 | `B3783F2A` | - |
| 87 | Shatterhand | [Shatterhand (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Shatterhand%20%28USA%29.cht) | 4 | `AA20F73D` | - |
| 88 | Slalom | [Slalom (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Slalom%20%28USA%29.cht) | 0 | `86670C93` | - |
| 89 | Snake Rattle n Roll | [Snake Rattle n Roll (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Snake%20Rattle%20n%20Roll%20%28USA%29.cht) | 1 | `FDF4569B` | - |
| 90 | StarTropics | [StarTropics (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/StarTropics%20%28USA%29.cht) | 4 | `889129CB` | - |
| 91 | Tecmo World Wrestling | [Tecmo World Wrestling (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Tecmo%20World%20Wrestling%20%28USA%29.cht) | 1 | `7FF76219` | - |
| 92 | Tetris 2 | [Tetris 2 (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Tetris%202%20%28USA%29.cht) | 4 | `9C537919` | - |
| 93 | Track & Field | [Track & Field (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Track%20_%20Field%20%28USA%29.cht) | 3 | `9C9F3571` | - |
| 94 | Track & Field II | [Track & Field II (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Track%20_%20Field%20II%20%28USA%29.cht) | 1 | `09C083B7` | - |
| 95 | Xexyz | [Xexyz (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Xexyz%20%28USA%29.cht) | 1 | `B1612FE6` | - |
| 96 | StarTropics II: Zoda's Revenge | [Zoda's Revenge - StarTropics II (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Zoda%27s%20Revenge%20-%20StarTropics%20II%20%28USA%29.cht) | 4 | `D054FFB0` | - |
| 97 | R.C. Pro-Am II | [R.C. Pro-Am II (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/R.C.%20Pro-Am%20II%20%28USA%29.cht) | 7 | `9EDD2159` | - |
| 98 | Balloon Fight | [Balloon Fight (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Balloon%20Fight%20%28USA%29.cht) | 0 | `401349A8` | - |
| 99 | The Rocketeer | [Rocketeer, The (USA)](https://github.com/libretro/libretro-database/blob/ebd053693daaf0b355afad39ef9a0d4d0c892f2f/cht/Nintendo%20-%20Nintendo%20Entertainment%20System/Rocketeer%2C%20The%20%28USA%29.cht) | 1 | `1D6DECCC` | - |

## Popularity Benchmark

On 2026-12-28, **46 of 50 titles (92%)** in the [NESplay Top 50][ranking]
had a map. Count one per title, regardless of play count. The original maps
cover Super Mario Bros. (5), Zelda (6), Contra (10), Ninja Gaiden (12),
Mega Man 2 (20), Metroid (33), Castlevania (34) and Mega Man (41).
The table above records the other 38 matches. Four titles remain outside
the catalog, including both unsupported mapper 206 games.

| Rank | Missing game | Reason |
| --- | --- | --- |
| 3 | R.B.I. Baseball | Mapper 206 |
| 16 | Monopoly | No suitable internal RAM control identified |
| 25 | R.B.I. Baseball 3 | Mapper 206 |
| 30 | Tetris (Tengen) | Different game from the mapped Nintendo release |

This measures title coverage for one site's changing play ranking. It
does not estimate worldwide usage, share of plays, ROM revisions, or
the percentage of controls verified in gameplay.

[ranking]: https://nesplay.com/section/top50.html

## Maintenance And Validation

Append game IDs and location indices; saved Rack patches store integers.
Add a source and explain every range choice, especially any intentionally
restricted subset. Require clear evidence before adding another control.
Do not scrape every numeric-looking RAM-map row into a continuous input.

After editing the catalog, run from the repository root:

```shell
python3 tools/update_game_list.py
python3 tools/update_game_list.py --check
make -j2
make -C tests -j2
make -C manual
```

The generator needs only Python's standard library and no network. CI checks
that the committed manual list matches the catalog. SDK-backed tests cover
byte writes, indices, persistence, disconnects, and catalog integrity. They
do not execute these commercial games or establish the source documents'
accuracy. For gameplay reports, record ROM region/revision, game/element,
scene, voltage, expected behavior, and observed behavior. Test during active
play, disconnect before restoring snapshots, and try controls individually.
