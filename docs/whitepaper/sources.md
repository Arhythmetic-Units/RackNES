# Evidence and source notes

This file accompanies *RackNES: A Voltage-Controlled NES Emulator as a Musical
Instrument*. It records the provenance and limits of the manuscript's claims.
Literature and documentation were checked on September 30, 2026. Manuscript
version 3 covers RackNES 2.4.0 (unreleased), inspected December 28, 2026
at [`de906cc1a65ea7af09cd641e9340468e2977a71b`][revision].
The literature review retains its original scope and access dates.

The account uses source inspection, project documentation, primary research
papers, and documentation published by the relevant authors or projects. No
emulator runs, cartridge trials, benchmarks, listening tests, or user studies
were performed for this report. Equations describing control scaling and loop
counts are deductions from the source. Patch recipes are proposed uses, not
records of observed performances. Compilation, rendered-page inspection, and
citation consistency checks establish document integrity only.

## Literature provenance and claim scope

The keys below match the manuscript's bibliography. URLs identify the evidence
used to check metadata and claims; a DOI is supplied only where verified.

| Key | Verified reference and primary evidence | Supported use and limits |
| --- | --- | --- |
| `racknes` | Christian Kauten and contributors. *RackNES*, version 2.4.0. [Pinned source][revision], [manifest][manifest], [changelog][changelog], and [license statement][license]. | The manifest identifies the software version. The changelog marks it unreleased. The report has its own version and no publication identifier. |
| `moog1965` | Robert A. Moog. “Voltage Controlled Electronic Music Modules.” *Journal of the Audio Engineering Society* 13(3), 200–206, 1965. [AES publisher record](https://aes.org/publications/elibrary-page/?id=1204). | The abstract supports voltage-controlled oscillator, amplifier, and filter modules and an exponential voltage/frequency relationship. It does not establish a historical priority claim for RackNES or a calibrated pitch response in this implementation. No DOI is shown in the record. |
| `hunt2002` | Andy D. Hunt, Marcelo M. Wanderley, and Matthew Paradis. “The importance of Parameter Mapping in Electronic Instrument Design.” *NIME*, Dublin, 88–93, 2002. [Proceedings record](https://nime.org/proc/nime2002_hunt/); [DOI 10.5281/zenodo.1176424](https://doi.org/10.5281/zenodo.1176424). | Supports treating the mapping between control inputs and synthesis/system parameters as part of an instrument's identity. The manuscript applies this idea analytically; it does not borrow the paper's empirical findings as evidence about RackNES. |
| `collins2007` | Karen Collins. “In the Loop: Creativity and Constraint in 8-bit Video Game Audio.” *Twentieth-Century Music* 4(2), 209–227, 2007. [Cambridge publisher record](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/S1478572208000510); [DOI 10.1017/S1478572208000510](https://doi.org/10.1017/S1478572208000510). | Supports the relationship between technological constraints, compositional choices, and looping in early game audio. Cite the 2007 journal issue. The inspected Cambridge page also labels online publication September 1, 2007, while its copyright line says 2008; the article PDF carries 2008 copyright. This is a metadata distinction, not evidence of a different work. An online-publication date of 2008 was not established by the inspected page. |
| `goncalves2011` | André Gonçalves. “Towards a Voltage-Controlled Computer Control and Interaction Beyond an Embedded System.” *NIME*, Oslo, 92–95, 2011. [Proceedings record](https://nime.org/proc/nime2011_goncalves/index.html), [paper](https://www.nime.org/proceedings/2011/nime2011_092.pdf), [DOI 10.5281/zenodo.1178035](https://doi.org/10.5281/zenodo.1178035). | The ADDAC system supplies a precedent for programmable computation integrated into voltage-controlled synthesis and computer communication. It is an embedded hardware system, not a console emulator. Preserve the distinction when connecting it to RackNES. The PDF prints the author's surname with a cedilla; the proceedings metadata drops it. |
| `soundcraft2013` | Mark Cerqueira, Spencer Salazar, and Ge Wang. “SoundCraft: Transducing StarCraft 2.” *NIME*, 243–247, 2013. [Paper](https://www.nime.org/proceedings/2013/nime2013_146.pdf); [DOI 10.5281/zenodo.1178492](https://doi.org/10.5281/zenodo.1178492); [authors' repository](https://github.com/markcerqueira/soundCraft). | A custom game map exports state/events, a Ruby parser sends OSC, and ChucK supplies musical interpretation. Supports game processes as compositional material and game-state mapping as established practice. It does not document emulated NES audio or prove anything about RackNES performance. |
| `mcalpine2018` | Kenneth B. McAlpine. *Bits and Pieces: A History of Chiptunes*. Oxford University Press. [Publisher record](https://academic.oup.com/book/6699), [introduction abstract](https://academic.oup.com/book/6699/chapter-abstract/150754567), [copyright page](https://academic.oup.com/book/6699/chapter-abstract/150754465), [DOI 10.1093/oso/9780190496098.001.0001](https://doi.org/10.1093/oso/9780190496098.001.0001). | The introduction supports hardware constraints shaping sound and working practices, the role of new software interfaces, and chiptune as live performance. The publisher gives November 22, 2018 online and December 27, 2018 print publication; the copyright and cataloging text say 2019. The key follows the publisher's 2018 publication date. Chapter-specific claims beyond inspected abstracts should be checked against the chapter before inclusion. |
| `lsdj` | Johan Kotlinski. *Little Sound Dj v9.2.6: Operating Manual*, May 9, 2021. [Author-hosted manual](https://www.littlesounddj.com/lsd/latest/documentation/LSDj_9_2_6.pdf); [project page](https://www.littlesounddj.com/lsd/index.php). | The cover verifies author/date. Sections 1.1 and 1.3 describe Game Boy sound channels and the song–chain–phrase–note tracker hierarchy. Useful as an example of purpose-built composition software for a console. It is not an NES program or a musical modification of an existing game. |
| `olson2016` | Ben Olson. “Transforming 8-Bit Video Games into Musical Interfaces via Reverse Engineering and Augmentation.” *NIME*, Brisbane, 73–77, 2016. [Paper](https://www.nime.org/proceedings/2016/nime2016_paper0016.pdf); [DOI 10.5281/zenodo.1176100](https://doi.org/10.5281/zenodo.1176100). | Section 3 describes Emstrument observing game RAM through Lua and sending MIDI. It explicitly does not generate or manipulate in-game audio. This is a close predecessor for emulator-based musical interfaces and reverse-engineered state mappings. Cite it as related practice, not as a comparison baseline or evidence that RackNES is first. |
| `megamachine` | LOOK MUM NO COMPUTER. “Gameboy Megamachine,” undated [creator project documentation](https://www.lookmumnocomputer.com/gameboy-megamachine). | Part 4 documents external-voltage button-matrix actuation and a CPU-modulator connection that changes execution speed. Supports the hardware antecedent for controller and clock intervention. The manuscript does not infer a publication year, precise console count, quantitative behavior, or priority from this page. |
| `nesclock` | NESdev contributors. “Cycle reference chart.” [NESdev technical reference](https://www.nesdev.org/wiki/Cycle_reference_chart). | Supports the NTSC nominal CPU frequency and 3:1 PPU-to-CPU relationship. The indexed page identified revision 22030 and includes conditional frame timing and PAL differences. It describes hardware/reference behavior; RackNES's integer frame counter is separately documented below. |
| `nesmixer` | NESdev contributors. “APU Mixer.” [NESdev technical reference](https://www.nesdev.org/wiki/APU_Mixer); supporting [APU overview](https://www.nesdev.org/wiki/NES_APU). | Supports nonlinear mixing and interaction among NES channels. It does not establish audible error magnitude for RackNES's separated-voice mix. Direct NESdev page opens encountered HTTP 403 during research; substantive indexed text returned by web search was inspected for both the cycle chart and mixer, not merely a result title. This access limitation prevents claiming a fresh direct-page revision audit. |
| `simplenes` | Amish Kumar Naidu and contributors. *SimpleNES*. [Project repository](https://github.com/amhndu/SimpleNES); [maintainer profile](https://github.com/amhndu). | Attribution and general C++ NES-emulator provenance. RackNES's own [license statement][license] explicitly records adaptation. Current upstream features and compatibility are not transferred to the pinned RackNES implementation. |
| `nespy` | Christian Kauten and contributors. *nes-py*. [Project repository](https://github.com/Kautenja/nes-py); [native CPU source](https://github.com/Kautenja/nes-py/blob/master/nes_emu/src/nes_emu/cpu.cpp). | Historical adaptation between SimpleNES and RackNES, supported by the import evidence below. The current nes-py implementation and planned integration are not the core inspected for this report. No exact imported upstream revision has been established. |
| `green` | Shay Green. “Blargg's Audio Libraries.” [Author documentation](https://www.slack.net/~ant/libs/audio.html); additional [algorithm explanation](https://www.slack.net/~ant/bl-synth/). | Documents Nes_Snd_Emu and Blip_Buffer: timed amplitude changes, source-clock/output-rate conversion, and band-limited synthesis. The bundled source also identifies Green and Nes_Snd_Emu 0.1.7. Dependency capability is not a claim that RackNES's host integration preserves every generated sample or achieves hardware fidelity. |
| `ntsc` | Shay Green. “Blargg's NTSC Libraries.” [Author documentation](https://www.slack.net/~ant/libs/ntsc.html); bundled [readme][ntsc-readme]. | Attribution and intended image-filtering function. The bundled readme identifies nes_ntsc 0.2.2. Performance numbers in the upstream readme concern other systems and are not used as RackNES measurements. |
| `rack` | VCV. “Plugin API Guide.” [Official VCV Rack manual](https://vcvrack.com/manual/PluginGuide). | Documents module processing, ports, state serialization, and double-buffered expander messages. The current guide explains a one-engine-frame message handoff, but is not a pinned historical Rack binary or an end-to-end latency measurement. The report uses the actual RackNES calls as implementation evidence. |
| `base64` | René Nyffenegger. *cpp-base64*. [Author repository](https://github.com/ReneNyffenegger/cpp-base64); bundled [source header][base64]. | Encoding/decoding provenance. The bundled header identifies version 2.rc.04 and author copyright. No general snapshot-portability, security, or integrity guarantee follows from using Base64. |

The bibliography deliberately omits unrelated emulator benchmarks and sources
that were consulted only as discovery aids. A literature review establishes
context and antecedents; it does not require a comparative evaluation of these
systems. The manuscript's three-layer vocabulary and proposed patch recipes
are the report's synthesis, not terminology attributed to the cited works.

## Emulator And Library Attribution

RackNES's [initial emulator import](https://github.com/Arhythmetic-Units/RackNES/commit/1743db436a8da773069e61d82039e8e09b896129),
dated June 14, 2020, already contains `Program: nes-py` source headers. The
[acknowledgment added the same day](https://github.com/Arhythmetic-Units/RackNES/commit/c19b6256f971a2ee2640f1c748a44614bd95aacc)
credits SimpleNES and Nes_Snd_Emu. Together with nes-py's own SimpleNES
attribution and the matching PPU structure, these support the lineage
SimpleNES -> nes-py -> RackNES. These RackNES commits do not identify the
exact SimpleNES or nes-py revision imported.

The audio and video libraries have separate authorship: Shay Green (blargg)
is credited in the bundled Nes_Snd_Emu, Blip_Buffer, and nes_ntsc headers.
The `green` and `ntsc` references cite his author-hosted documentation;
current library descriptions do not change the versions identified in the
bundled source. License notices and full texts are distributed separately
from scholarly citations; see [LICENSING.md](../../LICENSING.md) and the
[component notices](../licenses/THIRD-PARTY.txt).

## Cartridge Hardware And Prior Checks

Version 3 incorporates the mapper work into the main account. The
[factory][cartridge] at the inspected revision supports IDs 0-4, 7 and 9.
The following commits and test records document the earlier integrations.
They do not represent new test runs on 2.4.0.

| Increment | Committed Implementation | Evidence Boundary |
| --- | --- | --- |
| AxROM / AOROM (7) | [4e11320](https://github.com/Arhythmetic-Units/RackNES/commit/4e11320) | Banking, one-screen mirroring, header variants, state, DMC, and base-audio fixtures. |
| MMC2 / PxROM (9) | [8013d8f](https://github.com/Arhythmetic-Units/RackNES/commit/8013d8f) | Post-read latches, saved fetches, bounded cartridge layouts, state, and base-audio fixtures. |
| MMC3B/C / TxROM (4) | [2cea414](https://github.com/Arhythmetic-Units/RackNES/commit/2cea414) | Banking, RAM, four-screen storage, approximate A12 timing, shared CPU/APU IRQs, state, and base-audio fixtures. |

The `supports()` validators in the three mapper headers below establish the
documented PRG/CHR limits, power-of-two sizes, NTSC-only policy, exact payloads,
and explicit NES 2.0 RAM requirements. These checks do not implement the full
NES 2.0 format or demonstrate Pulsar/PR8 operation.

-   [AxROM implementation](../../src/nes/mappers/mapper7_AxROM.hpp) and
    [cartridge factory](../../src/nes/cartridge.hpp): 32 KiB banking, one-screen
    pages, accepted header layouts, bus conflicts, and cartridge rebinding.
-   Upstream: nes-py `301da52f7f75de380e6e195fd36621c3d5b03757`,
    `mapper_AxROM.hpp/.cpp`, `mapper_bank.hpp`, and `test_mapper_AxROM.cpp`;
    [license and attribution](../licenses/THIRD-PARTY.txt).
-   [AxROM checks](../../tests/axrom.hpp) and
    [audio comparison](../../tests/racknes.cpp): synthetic memory/state/DMC
    checks and 2,000 samples per host rate (44.1, 48, 96, 192 kHz), with
    1,789,773 Hz and 768,000 Hz Blip clocks at nominal emulation speed.
    The AxROM audio image repeats the reference program/sample data in four
    PRG banks; a separate DMC check reads distinct bank markers.
-   [MMC2 implementation](../../src/nes/mappers/mapper9_MMC2.hpp),
    [PPU fetch handling](../../src/nes/ppu.cpp), and
    [MMC2 regressions](../../tests/mmc2.hpp): old-bank trigger bytes, independent
    latch ranges, PRG RAM, mirroring, cached pattern bytes in snapshots,
    clipped/covered sprites and flipped rows. Adapted from the same upstream
    revision's `mapper_MMC2.hpp/.cpp`, PPU fetch structure, and MMC2 tests.
    RackNES combines observation and latch transition in one CHR read;
    sprite prefetch remains at its existing scanline boundary, not a claim
    of hardware-exact PPU timing. Earlier mappers retain their pixel-read path.
    MMC2 joins the same four-rate/two-clock PCM comparison, with switchable
    code banks and fixed DMC windows.
-   [MMC3 implementation](../../src/nes/mappers/mapper4_MMC3.hpp) and
    [regressions](../../tests/mmc3.hpp): banking, banked CHR RAM, RAM protection,
    four-screen storage, IRQ acknowledgement/reload, timed sprite/dummy
    fetches, masked IRQs, NMI priority, DMA stalls, and patch restoration.
    Banking/register behavior adapts the pinned nes-py MMC3 implementation.
    The [NESdev MMC3 reference](https://www.nesdev.org/wiki/MMC3) describes
    hardware filtering through M2 edges; RackNES uses a conservative ten-dot
    low filter and does not reproduce sub-cycle M2 alignment or MMC3A IRQs.
-   [CPU](../../src/nes/cpu.cpp), [emulator](../../src/nes/emulator.hpp), and
    [APU wrapper](../../src/nes/apu.hpp): poll independent APU/mapper IRQ levels
    without reading/acknowledging status. The bundled notifier reports schedule
    changes; it is no longer treated as an immediate CPU interrupt.
    [Snapshot refresh](../../src/nes/apu/apu_snapshot.cpp) repairs stale restored
    IRQ scheduling. Stack flags use hardware positions while legacy CPU JSON
    keeps its prior bitfield encoding. Synthesis and buffer timing remain fixed.
    MMC3 joins the same PCM comparison with CHR bank writes and fixed DMC data.
-   [Spec 001](../../specs/001-nes-py-integration.md) records exact validation
    commands and limitations. The cited mapper runs used macOS arm64 and
    Apple Clang 21. No new performance measurements, commercial game tests,
    manual listening, clock-extreme, or other-platform results are claimed.
-   [SRAM policy](../../specs/archive/004-sram-import-export.md) and
    [ROM eligibility](../../src/nes/rom.hpp): external save interchange remains
    restricted to reviewed mapper 0--3 layouts. Mapper snapshots and raw
    SRAM files have different coverage; new mapper RAM in a patch does not
    imply file interchange or complete audio-buffer continuation.
-   [MMC5/spec 008](../../specs/008-mmc5-implementation.md) and
    [FME-7/spec 009](../../specs/009-fme7-implementation.md) are plans, not
    implemented capabilities. The factory still rejects these mapper IDs.
    Their expansion sound is absent; bundled sound-chip code alone does not
    establish synthesis or routing support.

## Implementation Evidence At The Pinned Revision

The references below identify the source used for the equations, diagram
and worked example. Test links identify existing checks and their scope.

| Claim | Source | Scope |
| --- | --- | --- |
| Figure 1 and console execution | [Module][host], [emulator][emulator], [APU][apu] | `process` handles completed loads, divided controls, expanders and SRAM before Hang. Each active cycle steps the PPU three times, CPU once and APU once. The DMC reads the main bus. |
| Cartridge selection | [Bundled titles and worker][host], [loader][rom], [factory][cartridge], [manifest][manifest] | Count named launcher entries, excluding compatibility images and the launcher. Interactive preparation uses a worker and a second mapper. Startup and patch I/O have separate paths. |
| Keyboard and buttons | [Display][display], [module][host] | The display handles focus. `processCV` combines held keys with buttons and gates every 16 host samples, after SAVE, reset and LOAD. |
| Clock law and accumulated phase | [Clock controls][host], [CycleScheduler][clock], [scheduler checks][tests] | `getClockSpeed` converts the exponential result to integer Hz. Divide the stored remainder by the host rate for the normalized recurrence. The tests cover one-second totals at four rates and a 48 to 96 kHz transition. |
| Default-rate comparison | [2.2.2 loop][oldloop], [current constants][clock], [counter][emulator] | At 48 kHz, `divmod(1789773, 48000) = (37, 13773)`. The previous loop ran 38 cycles each sample. Divide each one-second cycle count by 29,781 for the mean frame rate. These are calculated values. |
| Display and clock | [Counter][emulator], [NTSC rendering][ppu], [frame exchange][host] | `is_clock_high` uses half the counter period. `copyScreen` and `readScreen` exchange buffer ownership. The UI can skip images. |
| Audio conversion and mixing | [APU][apu], [voltage scaling][emulator], [routing][host] | The module sets 768,000 Hz and updates the output sample rate with the host. `get_sample` drains in blocks of 64, retaining the first value. MIX sums scaled voices with disconnected individual ports. |
| Live recall | [Snapshot and restore][emulator], [mapper][cartridge], [APU restore][apu], [module][host] | `save_from` and `restore` copy machine fields and mapper state. The frame counter and scheduler phase remain live. The APU clears queued samples. |
| Patch persistence | [Module JSON][host], [backup import][emulator], [memory checks][state], [sprite checks][ppustate], [bundled state tests][tests] | Active and backup paths use bundled identifiers where applicable. Memory and index checks address specific fields. They do not establish complete validation of arbitrary input. |
| Map identity and coverage | [ROM checksum][rom], [catalog][maps], [map provenance][catalog], [selection][genie] | CRC-32 covers PRG then CHR. Maps 0-99 cover external games and 100-108 cover the bundled titles. The catalog does not certify every revision. |
| Read and write order | [Expander processing][genie], [RackNES processing][host], [protocol checks][cvtests] | Each direction takes one host sample. `processExpanders` handles writes before reads. Sender, frame, cartridge and address checks constrain which messages take effect. |
| Trash Dash example | [DASH_INPUTS and DASH_OUTPUTS][maps], [command handling][commands], [jump code][physics], [readVoltage][genie] | The game copies mailbox `0x60B` to `0x61B`, then combines the command with button state in active play. A jump increments the counter at `0x624` for player one. Output Genie compares consecutive valid bytes and pulses on a change. The earliest response assumes an established baseline, a change during the first possible CPU batch, and uninterrupted messages. Three sample intervals at 48 kHz equal 62.5 microseconds. |

[revision]: https://github.com/Arhythmetic-Units/RackNES/tree/de906cc1a65ea7af09cd641e9340468e2977a71b
[manifest]: https://github.com/Arhythmetic-Units/RackNES/blob/de906cc1a65ea7af09cd641e9340468e2977a71b/plugin.json
[changelog]: https://github.com/Arhythmetic-Units/RackNES/blob/de906cc1a65ea7af09cd641e9340468e2977a71b/CHANGELOG.md
[license]: https://github.com/Arhythmetic-Units/RackNES/blob/de906cc1a65ea7af09cd641e9340468e2977a71b/LICENSING.md
[host]: https://github.com/Arhythmetic-Units/RackNES/blob/de906cc1a65ea7af09cd641e9340468e2977a71b/src/RackNES.cpp
[emulator]: https://github.com/Arhythmetic-Units/RackNES/blob/de906cc1a65ea7af09cd641e9340468e2977a71b/src/nes/emulator.hpp
[apu]: https://github.com/Arhythmetic-Units/RackNES/blob/de906cc1a65ea7af09cd641e9340468e2977a71b/src/nes/apu.hpp
[rom]: https://github.com/Arhythmetic-Units/RackNES/blob/de906cc1a65ea7af09cd641e9340468e2977a71b/src/nes/rom.hpp
[cartridge]: https://github.com/Arhythmetic-Units/RackNES/blob/de906cc1a65ea7af09cd641e9340468e2977a71b/src/nes/cartridge.hpp
[display]: https://github.com/Arhythmetic-Units/RackNES/blob/de906cc1a65ea7af09cd641e9340468e2977a71b/src/widget/display.hpp
[clock]: https://github.com/Arhythmetic-Units/RackNES/blob/de906cc1a65ea7af09cd641e9340468e2977a71b/src/nes/common.hpp
[tests]: https://github.com/Arhythmetic-Units/RackNES/blob/de906cc1a65ea7af09cd641e9340468e2977a71b/tests/racknes.cpp
[ppu]: https://github.com/Arhythmetic-Units/RackNES/blob/de906cc1a65ea7af09cd641e9340468e2977a71b/src/nes/ppu.cpp
[state]: https://github.com/Arhythmetic-Units/RackNES/blob/de906cc1a65ea7af09cd641e9340468e2977a71b/src/nes/state.hpp
[ppustate]: https://github.com/Arhythmetic-Units/RackNES/blob/de906cc1a65ea7af09cd641e9340468e2977a71b/src/nes/ppu.hpp
[maps]: https://github.com/Arhythmetic-Units/RackNES/blob/de906cc1a65ea7af09cd641e9340468e2977a71b/src/GameMaps.hpp
[catalog]: https://github.com/Arhythmetic-Units/RackNES/blob/de906cc1a65ea7af09cd641e9340468e2977a71b/docs/game-maps.md
[genie]: https://github.com/Arhythmetic-Units/RackNES/blob/de906cc1a65ea7af09cd641e9340468e2977a71b/src/CVGenie.cpp
[cvtests]: https://github.com/Arhythmetic-Units/RackNES/blob/de906cc1a65ea7af09cd641e9340468e2977a71b/tests/cv_genie.cpp
[commands]: https://github.com/Arhythmetic-Units/RackNES/blob/de906cc1a65ea7af09cd641e9340468e2977a71b/demos/trash-dash/genie.s
[physics]: https://github.com/Arhythmetic-Units/RackNES/blob/de906cc1a65ea7af09cd641e9340468e2977a71b/demos/trash-dash/physics.s
[base64]: https://github.com/Arhythmetic-Units/RackNES/blob/de906cc1a65ea7af09cd641e9340468e2977a71b/src/base64.cpp
[ntsc-readme]: https://github.com/Arhythmetic-Units/RackNES/blob/de906cc1a65ea7af09cd641e9340468e2977a71b/src/nes/ntsc/readme.txt
[oldloop]: https://github.com/Arhythmetic-Units/RackNES/blob/v2.2.2/src/RackNES.cpp
