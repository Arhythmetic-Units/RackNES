### 1.0.0 (2020-06-14)

-   support for the first four cartridge mappers
-   2 player support
-   frame-rate-based clock control
-   clock output based on frame-rate
-   APU that works at all sample rates

### 1.1.0 (2020-06-19)

-   clock controls CPU rate directly
-   OS dialogs shown when ROMs fail to load
-   fix clock to properly output pulses at the frame rate (PW=50%)

### 1.1.1 (2020-06-19)

-   ix issue where backup / restore was freezing the emulation state

### 1.1.2 (2020-06-19)

-   resolve potential memory leak: deallocate emulator and backup state when
    module is removed from the rack

### 1.1.3 (2020-06-20)

-   resolve bug where RackNES would cause a segmentation fault when attempting
    to load a ROM from a JSON state where the ROM file pointed to is invalid

### 1.1.4 (2020-06-21)

-   resolve bug where RackNES would crash when the clock frequency was set to
    absolute minimum value through CV

### 1.1.5 (2020-06-28)

-   fix some aesthetic issues in the plugin.json file

### 1.1.6 (2020-06-30)

-   fix audio crackling / popping (BlipBuffer now runs locked at 768kHz)

### 1.2.0 (2020-07-01)

-   mixer (individual channel outputs + mix output)

### 1.3.0 (2020-07-02)

-   NTSC emulation

### 1.4.0 (2020-07-03)

-   ROM files can be loaded by dropping them onto the module

### 1.4.1 (2020-07-09)

-   improve ROM file loading and storage
-   fix mapper number calculation to include the 4-high bits in the 12-bit
    format
-   fix location of manual

### 1.4.2 (2020-07-11)

-   fix cycle durations to be more accurate

### 1.4.3 (TBD)

-   CV acquisition at _1/16x_ sample rate
-   support for dark mode (the NES display no longer dims)
-   fix logic for changing the sample rate

### 2.0.0 (2022-02-20)

-   support for Rackv2
-   pre-release of CV genie

### 2.1.0 (2022-02-26)

-   theme support
    -   new dark theme

### 2.2.0 (2026-09-30)

-   Add standard MMC3B/C mapper 4 banking, banked CHR RAM, RAM protection,
    four-screen mirroring, filtered PPU A12 IRQs, and validated mapper state.
    Combine mapper/APU IRQ levels at CPU instruction boundaries, prioritize
    latched NMI, correct interrupt stack status, and refresh restored APU IRQs.
    Fix three PPU snapshot flags and handle cartridge-ROM/disabled-RAM OAM
    DMA safely. IRQ-driven software may change behavior; audio synthesis,
    buffer clocks, and the five-channel PCM reference remain unchanged.

-   Add Import SRAM and Export SRAM for explicit, reviewed 8 KiB battery-RAM
    layouts on mappers 0--3. Use bounded generation-checked engine/UI transfers,
    exact-size validation, and temporary-file replacement. Preserve SAVE/LOAD
    snapshots and legacy patch RAM; decline ambiguous or banked save layouts.
    Initialize the APU snapshot wrapper so omitted fields do not serialize
    uninitialized stack bytes.

-   Add mapper 9 (MMC2 / PxROM): bounded PRG/CHR banks, post-read CHR latches,
    mirroring, 8 KiB PRG RAM, validated mapper state, and cartridge clones.
    Reuse fetched pattern bytes for MMC2 rendering and preserve them in
    snapshots. Initialize bus-owned cartridge RAM on ROM replacement; saved
    patch RAM still restores afterward. Document the supported image subset.

-   Restore MMC1 CHR windows from saved registers instead of stale derived
    offsets. Add MMC1 audio, host controls, routing, and game replay regression
    coverage, including CPU/stack preservation during APU reconstruction.

-   Add mapper 7 (AxROM / AOROM): bounded 32 KiB PRG banking, one-screen
    mirroring, 8 KiB CHR RAM, validated JSON restoration, and independent
    cartridge clones. Validate supported image layouts before loading;
    NES 2.0 submapper 2 includes bus conflicts. Preserve base NES audio.
    Safely serialize empty bus RAM and scanline sprite lists during snapshots.

-   Expose MMC1 work RAM without requiring a battery flag, fixing discarded
    cartridge RAM writes needed by Metroid (#26). Preserve the existing
    snapshot format and safely restore legacy empty work RAM. Metroid gameplay
    listening verification remains pending.

-   Mask rendered palette colors to six bits before NTSC conversion, preventing
    out-of-range filter lookups and corrupted frames when palette writes or
    legacy snapshots contain upper bits. Add full-frame regression coverage
    for all 256 palette byte values while investigating issue #45.

-   Fix overlapping sample-buffer copies and undefined negative-value shifts
    in Blip_Buffer. Initialize PPU edge visibility, sprite-hit status, and the
    PPUDATA buffer on reset. Run the five-channel audio fixture in the default
    regression suite, including sanitizers where available.

-   Follow Rack's global light/dark panel preference for RackNES, CV Genie,
    and browser previews, including live theme changes. Replace the Plugin
    Theme menu and stop reading the legacy `RackNES.json` preference. Require
    Rack 2.4 or newer; saved patches remain compatible.

-   Safely serialize empty CHR RAM on NROM, MMC1, and UxROM cartridges without
    changing saved JSON. Correct MMC1's initial CHR-ROM bank pair and 8 KiB bank
    alignment when selecting banks or changing CHR modes.

-   Adapt nes-py's mirroring decoding so battery flags do not alter nametable
    layout, and bound CNROM CHR-bank reads to available graphics banks. Preserve
    PRG mapping, audio scheduling, and existing mapper JSON fields. Four-screen
    rendering is supported by the new MMC3 mapper; CNROM bus conflicts remain
    unsupported.

-   Restore controller button and serial-stream bytes from patch JSON correctly,
    ignoring malformed byte values. Decode high mapper bits only for NES 2.0
    headers, prevent unsupported high mapper IDs from aliasing IDs 0--3, and
    stop patch restoration when cartridge loading rejects an unsupported mapper.

-   Add curated CV Genie maps for Mega Man 1--2, Castlevania 1--2, Contra,
    Metroid, Ninja Gaiden, and Nintendo Tetris. Preserve existing saved map
    indices. Replace manual address tables with a generated supported-game
    list; record mapping sources and cartridge limitations for contributors.

-   Add CV Genie row port names, assignment ranges and trigger modes in menus,
    and full assignment hover help. Clarify RackNES frame-clock and MIX routing
    tooltips.
-   Safely construct RackNES browser previews without a module, and release
    display images on widget deletion and graphics-context teardown.

-   Rebrand RackNES and CV Genie as Arhythmetic Units, including panel and
    manual artwork. Preserve existing plugin and module slugs for saved patches.

-   Make CV Genie unassigned rows and menus safe before game selection, clear
    stale assignments on game changes, and validate restored game/row indices.
-   Clamp continuous Genie CV to 0--10 V, ignore non-finite signals, and toggle
    between each element's actual endpoints. Reset toggles on reassignment and
    preserve their choices in patches, with defaults for older patches.
-   Correct the five Super Mario Bros. Enemy Heading addresses without changing
    saved element indices. Clear unused expander messages and bound RAM writes.
-   Release RackNES snapshots with JSON reference counting, safely serialize an
    empty emulator, and preserve the current display when a ROM load fails.
-   Update the manuals to reflect these fixes and add focused SDK-backed
    regression checks.

### 2.2.1 (2026-10-14)

-   Credit CV Genie developer Lejandra Matos-Rodríguez of System Delexandra
    across the README, manuals, source attribution, and original game maps.
-   Update both CV Genie panel themes with the developer's current name and
    affiliation, and refresh the manual's production screenshot.
-   Add Lejandra as a technical-report coauthor and software contributor in
    the citation metadata. Publish manuscript version 2, dated October 14,
    2026, preserving the report's historical implementation account.
-   Update both manuals to version 2.2.1. Plugin and module identities, saved
    patches, emulation, and CV processing remain unchanged.

### 2.2.2 (2026-12-22)

-   Add Zenodo metadata and link Christian Kauten’s ORCID in the software
    citation. Update manual versions and link the existing technical report
    from the archive metadata. Plugin behavior is unchanged.

### 2.4.0 (2026-12-28)

#### Upgrading From 2.2.2

-   **Breaking placement change.** Move CV Genie (Input) to the left of
    RackNES. Cables and assignments stay with the module. Place the new
    CV Genie (Output) on the right.
-   New RackNES modules use 48 HP with a 384 by 360 display. Existing patches
    retain their 38 HP width and 256 by 240 display.
-   Carry fractional CPU cycles across samples and clock changes. At 48 kHz,
    default CLK now averages 60.10 Hz instead of 61.25 Hz. Existing patches
    may play more slowly, especially at low speed and high sample rates.

#### Launcher And Keyboard

-   Start in a silent launcher with nine bundled cartridges. Browse with
    either controller and press A or Start to play. The module browser
    previews the launcher. Initialize returns to the first title.
-   Play Orbit 16 and Pulse Bay, build beats with Bit Crusher and Breakbeat
    Bandit, or design effects in Noise Department. Tune Radio 1985, explore
    Raster Dreams, or generate modulation with Chaos Cartridge.
-   Play Trash Dash solo or with a second player. Sequence its 45-track
    jukebox and trigger percussion from jumps and cookies.
-   Save bundled cartridge identifiers with the patch and SAVE slot so
    sessions survive plugin moves. External ROMs still use their saved paths.
-   Click the RackNES screen to play either controller with a keyboard.
    Use WASD to move, O for A, P for B, Enter for Start, and Right Shift
    for Select. Press Esc to release focus. Panel buttons and gates stay
    active. The patch saves the player and key assignments. Choose
    Keyboard > Restore defaults to return to Player 1 and the default keys.
    Choose Keyboard > Two players to play both controllers at once.

#### CV Genie

-   Read eight values as voltages, gates or change triggers with Output
    Genie. Use either expander alone or both together. Mirrored panels have
    numbered rows and paired arrows that show connection status.
-   Add maps for all nine bundled titles, bringing the total to 109.
    Cartridge-specific assignments include stepped inputs, pitch outputs
    and event triggers.
-   Support 100 external games and sort both selectors
    alphabetically. Preserve saved game and assignment IDs. Add channel timers
    for Super Mario Bros. 2, Super Mario Bros. 3 and Mega Man 3.
-   Both CV Genie expanders select a map when you attach them or load
    a recognized ROM. Detection uses ROM contents. See
    [recognized revisions](docs/game-maps.md#automatic-map-selection).
    Click the game display to override the choice or select a compatible map
    for an unknown ROM. Patches retain manual choices for the same ROM and
    preserve selections from older patches. Switching maps clears assignments
    and toggles. RackNES discards pending writes from the previous cartridge.

#### Emulation And Patch Restoration

-   Drain each audio voice without allocating a temporary vector. Preserve the
    fixed 768 kHz audio conversion clock and channel routing.
-   Prepare ROMs in the background. Transfer completed cartridges and display
    frames between the engine and UI without sharing mutable buffers.
-   Keep live SAVE and LOAD in memory, including mapper state and cartridge RAM.
    Existing patch JSON keys remain compatible.
-   Validate decoded patch memory sizes and sprite indices before use. Ignore
    stale bank and nametable offsets in favor of the cartridge configuration.
-   Correct nametable and palette mirroring, including the ends of both
    address ranges. Fix buffered PPUDATA reads at the palette boundary and
    wrap CPU video accesses to the 14-bit PPU address space.
-   Implement the undocumented DCP absolute,X instruction ($DF), including
    its seven-cycle timing and compare flags.
-   Check the full ROM header and declared program and graphics data before
    replacing the running game. Reject truncated images, trainers and
    unsupported extended NES 2.0 ROM size encodings. Failed loads preserve
    the current game and SAVE slot.
-   Fix compiler warnings in the panel widgets and APU period table. Use the
    macOS 11 deployment target for Apple Silicon builds with older Rack SDKs.

#### Licensing

-   Document the [cartridge license](LICENSING.md#original-cartridges) for
    original games and instruments. The plugin and launcher remain under
    GPL-3.0-or-later. Earlier GPL grants remain valid.

#### Validation

-   Built the plugin and ran headless regressions on macOS arm64 with Rack
    2.6.0 and on Linux x64 and Windows x64 with the Rack 2.6.3 SDK. Windows
    tests used the matching Rack Free 2.6.3 runtime.
-   Verified the macOS arm64 package, both manuals and the technical report.
    This release check did not cover macOS x64 or an interactive Rack session.

### 2.4.1 (2026-12-28)

-   Remove 13 older cartridge revisions from the package. The launcher and
    all nine playable titles remain available.
-   Patches that reference retired versions of Bit Crusher, Breakbeat Bandit,
    Raster Dreams or Trash Dash open the current title from the beginning.
    Progress and SAVE snapshots from those versions cannot transfer. Keep a
    copy of the original patch and RackNES 2.4.0 to resume the old session.
-   Patches using current cartridges or external ROMs retain their existing
    restore behavior. Check CV Genie assignments after a cartridge changes.

### 2.5.0 (2027-01-01)

-   Expand Trash Dash from nine courses to 32 across eight worlds. Add
    a hidden den in every course and a world retry on Game Over. Follow
    Princess Penny's cookie trail, claim dumpsters and fight King Hoot
    at Frost Hall and Ember Keep. Press Start for the story or A for a
    quick run.

-   Add Trash Dash 3 with 99 hand-authored streets, animated district maps,
    297 collectible stars, co-op sprite prioritization, a 112-track jukebox
    and a separate CV Genie map. In The Midnight Pickup, raid King Hoot’s
    fleet and escape the collapsing Hootermatic. Both games wait for A
    on story pages. Start skips a sequence.

-   Time each course in either game. Hold Down and tap B in midair to
    dive. Share Trash Mode in co-op and collect power-ups along the way.

-   Patches using retired bundled versions of either Trash Dash game
    restart at the title. Keep the original patch and matching plugin
    to resume a run or restore a SAVE slot.

-   Add RackNES Panel Guide and CV Genie Panel Guide, two passive 48 HP
    reference panels that stay dark in both Rack themes.
