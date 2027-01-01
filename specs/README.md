# Implementation Specifications

Three specs are in progress and two mapper designs are planned. Each spec
holds its own acceptance criteria and evidence. Follow the [spec workflow][flow]
when adding or archiving work.

## In Progress

| Spec | Issues | Remaining Work |
| --- | --- | --- |
| [001 - nes-py integration](001-nes-py-integration.md) | [#1][i1], [#31][i31] | Finish NES 2.0 parsing, verify Pulsar and PR8, and complete mapper, state, audio and Rack checks. |
| [005 - MMC1 and NTSC regressions](005-mmc1-ntsc-regressions.md) | [#26][i26], [#45][i45] | Metroid and Bubble Bobble replays passed. Check gameplay audio, routing and clock extremes in Rack, then record each issue's outcome. |
| [011 - Trash Dash 3](011-trash-dash-3-creative-direction.md) | | Playable campaign and score. Check remaining encounter, co-op and hardware targets. |

## Planned

Spec 001 owns shared cartridge parsing, audio and saved-state compatibility.
Each mapper spec owns its implementation, tests, manual and report updates.

-   [008 - MMC5](008-mmc5-implementation.md) covers mapper 5 board profiles,
    memory routing and PPU integration.
-   [009 - FME-7 and Sunsoft 5B](009-fme7-implementation.md) covers mapper 69
    banking and CPU-cycle IRQs. Expansion sound is deferred.

## Archive

| Spec | Status | Outcome |
| --- | --- | --- |
| [002 - Manual panel assets](archive/002-manual-panel-assets.md) | Complete | Panel diagrams and production widget captures. |
| [003 - CV Genie game catalog](archive/003-cv-genie-game-catalog.md) | Complete | First ten game maps, later expanded in 010. |
| [004 - SRAM import and export](archive/004-sram-import-export.md) | Complete | Raw 8 KiB saves. Follow-up items for [#52][i52] include tracker compatibility, native dialogs and user feedback. |
| [006 - CV Genie readback](archive/006-cv-genie-readback.md) | Abandoned | The original proposal covered arbitrary RAM and APU registers. [Output Genie](../README.md#cv-genie) later added mapped readback for the use case in [#6][i6] and [#51][i51]. |
| [007 - Multiple snapshot slots](archive/007-snapshot-slots.md) | Abandoned | [#12][i12] proposed multiple slots. RackNES retains one SAVE slot. |
| [010 - CV Genie first 100 maps](archive/010-cv-genie-100.md) | Complete | Both expanders support 100 external games. Nine bundled cartridges bring the [catalog](../docs/game-maps.md) to 109 maps in 2.4.0. |
| [012 - Trash Dash After Dark](archive/012-trash-dash-story.md) | Complete | The Missing Princess and The Midnight Pickup, with player-paced story pages and King Hoot encounters. |
| [013 - Trash Dash routes](archive/013-trash-dash-routes.md) | Complete | Distinct hidden dens, alternate paths and controller replays for both endings in each game. |

## Other Scope Decisions

The September 30, 2026 review left these requests outside the plan.

-   [#24 - NES Advantage][i24]. External clocks or LFOs can drive A/B gates.
    Repeated Start pulses can approximate slow motion in games that pause
    on Start.
-   [#5 - CV palette manipulation][i5]. Palette control would require a new
    interface and display synchronization work.

[flow]: ../AGENTS.md#planning-and-completion
[i1]: https://github.com/Arhythmetic-Units/RackNES/issues/1
[i5]: https://github.com/Arhythmetic-Units/RackNES/issues/5
[i6]: https://github.com/Arhythmetic-Units/RackNES/issues/6
[i12]: https://github.com/Arhythmetic-Units/RackNES/issues/12
[i24]: https://github.com/Arhythmetic-Units/RackNES/issues/24
[i26]: https://github.com/Arhythmetic-Units/RackNES/issues/26
[i31]: https://github.com/Arhythmetic-Units/RackNES/issues/31
[i45]: https://github.com/Arhythmetic-Units/RackNES/issues/45
[i51]: https://github.com/Arhythmetic-Units/RackNES/issues/51
[i52]: https://github.com/Arhythmetic-Units/RackNES/issues/52
