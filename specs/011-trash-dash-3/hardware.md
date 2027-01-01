# Trash Dash 3 Hardware And Motion Plan

Prove the visual ideas for [spec 011](../011-trash-dash-3-creative-direction.md)
on NTSC MMC3B/C. Keep the game playable on a stock console. These are
prototype budgets and rejection criteria. None are measured results.

## Cartridge Layout

Use the [RackNES mapper](../../src/nes/mappers/mapper4_MMC3.hpp) and
[NESdev's MMC3 programming notes][irq] as implementation references.
Validate the high bank bits with an original test pattern before art
production. Use the same binary for RackNES and hardware captures.

| Space | Starting allocation | Guard |
| --- | --- | --- |
| 512 KiB PRG ROM | 64 banks of 8 KiB. Reserve 62 and 63 for shared code, interrupts, vectors and DMC. Budget 24 banks for rooms, 16 for music, 12 for actor and scene code, 10 spare. | Keep DMC fetches in the fixed tail below the vectors. Assert sample alignment, end address and bank boundaries. |
| 256 KiB CHR ROM | Eight 24 KiB district sets plus 64 KiB shared across cast, type, props and effects. | Report tile occupancy for each live 4 KiB pattern table as well as total size. |
| 2 KiB internal RAM | 256 bytes zero page, 256 stack, 256 shadow OAM, 512 actors, 256 audio, 256 upload queue, 256 scratch. | Check stack watermark and queue bounds under nested interrupts. |
| 8 KiB cartridge RAM | 4 KiB room and collision cache, 2 KiB map and checkpoints, 2 KiB scratch. | Initialize explicitly, no battery assumption. Include all live data in snapshot tests. |

Use fixed PRG at `$C000-$FFFF`. Stream room data through one switchable
window and swap logic or music through the other. Stage the next audio
row before the interrupt. Never read an arbitrary main-thread bank in an
interrupt. Keep a shadow of the bank selector. Restore it around any
interrupt that can split a main-thread select/data pair. Give each CHR
register one owner per rendering phase. Test forced interruptions between
writes, including DMC activity and a snapshot just before the split.

## Raster Prototypes

Start with background patterns low and 8 by 8 sprite patterns high for
predictable A12 transitions. Test 8 by 16 separately with controlled tile
parity and empty slots. Use the [PPU implementation](../../src/nes/ppu.cpp)
and [existing tests](../../tests/README.md) to investigate disagreement.
Never rely on undefined reads, disabling sprite limits or an emulator-only
palette. Keep collision in world coordinates.

| Scene | Prototype | Fallback if timing or readability fails |
| --- | --- | --- |
| Washday rooftops | Latch scroll at sky, chimneys, roof and HUD boundaries. Advance the sky at one eighth camera speed and chimneys at one half. Hide transitions in roof trim. | Bake distant motion into CHR animation. Retain a single HUD split. |
| Bottle Beach | In a reflection-only strip, offset four horizontal bands by a signed wave table of up to two pixels. Animate glints by swapping a background page. | Cycle pre-shifted glint tiles. Leave waterline and collisions fixed. |
| Big Bin Borough | Draw a room-sized walking truck as background tiles. Swap silhouette pages for footfalls. Use sprites for eyes, debris and the vulnerable latch. | Reduce footfall frames and omit debris. Keep the latch. |
| Spiral Post | Precompute narrowing print bands and swap CHR pages as the lift turns. Change nametable mirroring behind closed shutters between horizontal and vertical rooms. | Use a straight vertical shaft with rotating printed arrows. |
| Freezer Pier | Alternate perspective bands in the distant deck and animate the horizon. Move physical trays by the same signed step used for rider transport. | Keep the horizon still and move only the trays. |
| The Last Pickup | Synchronize opposing conveyor strips with the magnet pulse. Swap a bank of plated tiles for exposed coils after each hit. | Animate only the coil and warning lane. |

Prototype the split schedule with colored bars. Measure IRQ entry and the
last scroll write for every band. Have fixed-cycle handlers acknowledge
and rearm the mapper, preserve the PPU write toggle and restore the next
frame's scroll in NMI. Keep variable work out of the split. Use horizontal
scroll changes only where the vertical origin stays constant. Test a
separate HUD nametable switch. Do not assume arbitrary mid-frame vertical
writes work. Restore palette and address state before rendering resumes.

## Dynamics And Visibility

-   Keep subpixel positions and sweep collision one pixel at a time.
    Move a rider by platform delta before voluntary motion. Resolve a
    blocked rider against the previous safe edge. A descending platform
    cannot push a player through a floor. Record both riders separately.
-   Model a clothesline as eight precomputed sag profiles indexed by total
    load and nearest support. Ease one profile step per tick. Sample the
    same curve for feet and art. Rebound on release with a capped impulse.
    Simulate fan gusts from a repeating signed table with a ribbon warning.
-   Give the trailing player a safe camera margin. Suppress camera shake
    during precision landings. Cap impact shake at two pixels for six
    ticks. Freeze only the struck actor for a hit accent. Keep the other
    player, music and engine clock moving. Shorten the tail pose before
    losing the head or feet. Make telegraphs readable without flashes.
-   Pack for 64 OAM entries and eight sprites per scanline. Preflight each
    row of every metasprite. Aim for two sprite columns per raccoon, two
    for the active threat and two for essential projectiles on a crowded
    line. Reserve warnings in background tiles where possible. Cull
    decoration first. Recompose a room if critical sprites would drop.
    Never let an invisible attack retain collision.
-   Start with eight active enemies, six projectile slots and four moving
    surfaces. Stage the next wave at the preceding safe landing. Use a
    bounded room index and stable spawn IDs. Never scan the campaign on a
    frame. A screen edge must not rearm a defeated actor or a spent trap.

## Measurement Gates

1.  Target one simulation update per video frame. Initially budget 27,000
    CPU cycles per complete NTSC frame including interrupts, stalls and
    DMA. Keep NMI through final PPU restore below 2,000 cycles including
    OAM DMA. Instrument a development build and verify the trace against
    release code. Reject late writes even below the nominal budgets.
2.  Run 3,600 consecutive frames per stress scene with two overlapping
    players, both shot streams, densest permitted spawns, music, DMC and
    a scrolling seam. Log peak cycles, queue high-water mark, dropped
    decorative sprites, missed updates and IRQ positions. Require zero
    late writes, missing critical sprites, missed updates and torn seams.
3.  Repeat with music muted and DMC off. Restore immediately before a
    bank switch, a rider transfer and an IRQ. Compare inputs, collision,
    frame hashes and channel output against uninterrupted runs in the
    same emulator. Watch for lost controller bits with DMC enabled.
4.  Inspect raw and filtered captures in RackNES, an independent accurate
    emulator and an NTSC console with a compatible cartridge. Test Rack
    at 44.1, 48 and 96 kHz, clock extremes, both Genies and channel/MIX
    routing. Record unavailable platforms explicitly. Keep hardware
    claims provisional until the physical run passes.

## Build And Replay Contract

The implementation agent should provide the following commands from the
repository root. They are future acceptance targets. They require Python
3.10+, Pillow, ca65, ld65 and a prepared Rack tree at `../..` on macOS.
The build must fail on any route, encounter or bank audit error. Provide
a 3,600-frame stress input for the deck with the first playable.

```shell
python3 demos/trash-dash-3/build.py
make -C tests BUILD=.build/audio SANITIZERS= .build/audio/racknes
mkdir -p build/trash-dash-3
DYLD_LIBRARY_PATH=../.. tests/.build/audio/racknes --replay-roundtrip \
    demos/trash-dash-3/TrashDash3.nes build/trash-dash-3/deck 48000 3600 \
    demos/trash-dash-3/deck.txt
```

The existing roundtrip runner tests a fixed restore point. Add targeted
save points in dedicated fixtures for the cases above. Use a cycle trace
for timing. Frame capture alone cannot establish the CPU margins.

[irq]: https://www.nesdev.org/wiki/Programming_MMC3
