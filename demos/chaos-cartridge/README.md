# Chaos Cartridge

Choose **Load bundled ROM > Chaos Cartridge** in RackNES or load
[ChaosCartridge.nes](ChaosCartridge.nes) in an NTSC NES emulator. Connect
MIX and click the display. Lorenz starts immediately. The bright dot is
the newest sample. Watch it travel between lobes and listen for the kick
when X crosses the center.

## Play The Lab

| Controller 1 | Rack key | Action |
| --- | --- | --- |
| Left / Right | A / D | Change engine, or adjust a value in edit mode |
| Up / Down | W / S | Select a parameter |
| Start | Enter | Toggle edit mode. An arrow marks the editable parameter |
| A | O | Freeze or resume |
| B | P | Advance to the next seed |
| A + B | O + P | Restart the current seed |
| Select | Right Shift | Cycle Music, Lab and Silent |

On controller 2, A injects an impulse, B takes a single step, Select resets
and Start advances the seed. You can also hold Start on controller 1 and
tap A to step without changing edit mode. In edit mode, hold Left or Right
to repeat adjustments. Values stop at either end of the range.

The readouts use hexadecimal. The right column shows X, Y, Z and W.
NOTE is the current quantized X as a MIDI note number (3C is middle C).
The two lights beside it indicate events A and B.

-   **Music** plays X and Y on the pulses and Z on triangle. Notes sound
    every step in Logistic, every eight steps in other engines, on events and on every externally clocked step at
    zero Rate. A triggers an original DPCM kick and B triggers noise.
-   **Lab** updates the three oscillator periods directly on each step.
-   **Silent** disables the APU channels. The display and CV continue.

## CV Genie

Attach Input Genie on the left and Output Genie on the right. Each selects
Chaos Cartridge by ROM contents. Assign up to eight rows on each side.
Connected continuous inputs take precedence over controller edits.
Disconnecting one leaves its last value in RAM.

**Try a clocked melody.** Select Register with 7.14 V on Engine. Hold Rate
and Chaos at 0 V, set Shape to 5 V and send a clock to Clock. Patch Pitch
to a V/oct input. Set Step Count to **Trigger on byte change** and send it
to an envelope. Raise Chaos briefly to mutate the loop.

**Try a drum pattern.** Set Engine to 2.86 V for Automata. Use the same
clock patch and send Probe 1, 3, 5 and 7 to four drums. Sweep Shape to
rotate the probes. Raise Coupling to flip occasional cells.

### Input Assignments

All numeric controls span 0-10 V, rounded to the nearest listed value.
Trigger inputs fire at 2 V and rearm at or below 0.1 V.

| Address | Name | Behavior |
| --- | --- | --- |
| `$60` | Engine | 0-7 in the order below |
| `$61` | Rate | 0 waits for Clock. 1-254 advances that many times per 256 frames. 255 advances every frame |
| `$62` | Chaos | 0-255, primary engine control |
| `$63` | Shape | 0-255, secondary engine control |
| `$64` | Coupling | 0-255, interaction or boundary control |
| `$65` | Bias | 0-255, center or threshold |
| `$66` | Clock | Trigger an advance. Set Rate to zero for external clock only |
| `$67` | Reset | Trigger to replay the seed with current settings |
| `$68` | Seed | 0-255. Changing it restarts the engine |
| `$69` | Freeze | Gate at 2 V inhibits internal and external clocks |
| `$6A` | Reseed | Trigger to increment Seed. Disconnect Seed first |
| `$6B` | Single Step | Trigger one advance even when frozen |
| `$6C` | Scale | 0-7, chromatic, major, minor, major pentatonic, minor pentatonic, Dorian, whole tone, Hirajoshi |
| `$6D` | Root | 0-11 semitones above C |
| `$6E` | Audio Mode | 0 Music, 1 Lab, 2 Silent |
| `$6F` | Impulse | Perturb the next iteration without changing the seed |

The ROM reads commands once per video frame (about 60 Hz at normal speed).
Several triggers between reads merge. Engine changes can take an extra
frame to repaint. Engine changes and resets compute step one immediately,
even in Hold. A simultaneous clock is consumed by that step. Reset restarts
the mathematical sequence. Use RackNES SAVE and RESTORE for the full running
state including the display, audio and clock phase.

### Output Assignments

| Address | Name | Behavior |
| --- | --- | --- |
| `$70-$73` | X, Y, Z, W | Four state values, each 0-10 V |
| `$74` | Energy | Sum of absolute changes in the four bytes, clipped at 255, scaled to 0-10 V |
| `$75` | Pitch | Quantized X at 1 V/oct with C4 at 0 V, including in Silent |
| `$76-$77` | Event A, Event B | 10 V for an active update. Consecutive events can join |
| `$78-$7F` | Probe 1-8 | Automata cell gates or particle wall hits, held until the next step |
| `$80-$82` | Event A Count, Event B Count, Step Count | Wrapping byte counters. Enable Trigger on byte change for separate pulses |

### Engines

Engine numbers on the display start at 1. A dash marks an unused control.

| Engine | Chaos | Shape | Coupling | Bias |
| --- | --- | --- | --- | --- |
| Lorenz | Rho | Sigma | Beta | Z threshold and W offset |
| Logistic | Growth | Clock divider | - | X threshold |
| Automata | Rule | Probe rotation | Mutation probability | - |
| Particles | Gravity | Restitution | Floor boost | Wind |
| Walk | Step size | Attraction probability | Boundary mode | Upward probability |
| Register | Inversion probability | Tap length | - | - |
| Pendulum | Gravity | Damping | Spring strength | Drive |
| Swarm | Spread threshold | Target Y | Alignment probability | Target X |

1.  **Lorenz** integrates three coordinates at a fixed time step of 1/64.
    W is the offset X-Y difference. A detects lobe changes and B detects
    upward Z crossings.
2.  **Logistic** iterates x times (1-x) with growth from 2 to just below 4.
    The default internal clock runs at about 7.5 steps per second. Shape
    divides the Rate clock by 24, 16, 12, 8, 6, 4, 2 or 1 in equal bands.
    External Clock and Single Step bypass the divider. Press Start, select
    GROWTH and tap Right for fine changes. Try values around C9 to hear the
    period doublings. DIVIDER shows the divisor in hexadecimal.
    Y, Z and W delay X by one to three steps. A detects upward threshold
    crossings and B marks decreases. The background shows a reference
    bifurcation diagram. The live 16-bit calculation can enter short cycles.
3.  **Automata** evolves 24 cells on a ring. Chaos selects rule 30, 90, 110,
    150, 184, 22, 54 or 126 in equal bands. Eight probes form X from high
    to low bit. Y, Z and W are delays. A and B follow probes 1 and 5.
4.  **Particles** reports four heights measured from the top. Probes 1-4
    mark horizontal collisions and 5-8 vertical collisions. A follows balls
    1 and 3, B follows 2 and 4.
5.  **Walk** advances four biased walkers. Coupling selects reflect, wrap,
    clamp or return to center in equal bands. A and B mark upper and lower
    boundary attempts.
6.  **Register** displays four bytes of shift history. Shape selects 3, 4,
    5, 7, 8, 10, 12 or 16 bits of feedback. A is the incoming bit and B
    marks inversion. Zero Chaos preserves the pattern.
7.  **Pendulum** models two gravity-driven arms joined by a torsion spring.
    X and Y are angles, Z and W are velocities. A and B mark crossings of
    either vertical direction by the respective arms.
8.  **Swarm** steers twelve agents with neighbor alignment, separation and
    a movable target. X and Y track the center. Z estimates horizontal
    spread and W encodes mean horizontal motion. A marks center crossings
    and B signals spread above threshold.

## Rebuild

From the repository root with Python 3.10 or newer and the cc65 tools
`ca65` and `ld65` on PATH, run the following command.

```shell
python3 demos/chaos-cartridge/build.py
```

The script generates the tiles, plot, scales, period tables and kick and
assembles a mapper 0 image with 32 KiB PRG and 8 KiB CHR ROM. It prints
the payload CRC used by [CV Genie](../../docs/game-maps.md). The simulation
uses integer arithmetic and internal NES RAM. All engines have finite
state and can repeat. No external ROM, font or audio files are required.

## License

The [RackNES cartridge license](../../docs/licenses/LicenseRef-RackNES-Cartridge.txt)
covers this cartridge, its source, artwork and music. You may sell your
own performances and recordings under its musical output terms. Earlier
[license grants](../../LICENSING.md#original-cartridges) remain valid.
