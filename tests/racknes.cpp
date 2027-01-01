// Focused snapshot, cartridge header, controller, and expander regressions.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <memory>
#include <string>
#include <vector>

// This executable hosts Rack's engine for module tests. Read its internal
// constructor before rack.hpp applies the plugin-only PRIVATE restriction.
#include <engine/Engine.hpp>
#undef PRIVATE
#include "../src/RackNES.cpp"

Plugin* plugin_instance = nullptr;
#include "../src/CVGenie.cpp"

/// Drive the UI worker to completion before the next engine boundary.
static void load_rom(RackNES& module, const std::string& path) {
    module.requestROM(path);
    module.loading.wait();
    module.pollROM();
    module.handleNewROM();
}

#include "axrom.hpp"
#include "mmc2.hpp"
#include "mmc3.hpp"
#include "sram.hpp"
#include "ntsc.hpp"
#include "accuracy.hpp"

/// Exercise the native submenu without a window or a rendering context.
static void check_bundled_menu() {
    std::unique_ptr<RackNES> module(new RackNES);
    ui::Menu menu;
    appendBundledROMs(&menu, module.get());
    std::vector<std::string> titles;
    std::vector<std::string> labels;
    unsigned separators = 0;
    for (auto* child : menu.children) {
        if (auto* label = dynamic_cast<ui::MenuLabel*>(child)) labels.push_back(label->text);
        else if (auto* item = dynamic_cast<ui::MenuItem*>(child)) titles.push_back(item->text);
        else {
            assert(dynamic_cast<ui::MenuSeparator*>(child));
            ++separators;
        }
    }
    assert((labels == std::vector<std::string>{
        "Instruments", "Generative & sound design", "Games & experiences"}));
    assert(separators == 2);
    size_t visible = 0;
    for (const auto& rom : bundledROMs) {
        if (!rom.name) continue;
        assert(std::count(titles.begin(), titles.end(), rom.name) == 1);
        ++visible;
    }
    assert(titles.size() == visible);
    for (const auto& entry : romMenu) assert(*entry.description);
}

/// Verify the published identity against an independent CRC of PRG + CHR.
static void check_rom_identity() {
    const char* path = ".build/identity.nes";
    auto image = sram_image(0);
    image.back() = 99;
    sram_write_fixture(path, image);
    std::unique_ptr<RackNES> module(new RackNES);
    load_rom(*module, path);
    const uint64_t expected = 0x1067A8ABULL + 1;
    assert(module->emulator.rom_identity() == expected);
    module->pollROM();
    load_rom(*module, ".build/missing-identity.nes");
    assert(module->emulator.rom_identity() == expected);
    json_t* patch = module->dataToJson();
    module->onReset();
    assert(module->emulator.rom_identity() == 0);
    module->dataFromJson(patch);
    json_decref(patch);
    assert(module->emulator.rom_identity() == expected);
    assert(std::remove(path) == 0);
}

/// Run both expanders and the bundled synths through real sample boundaries.
static void check_synth_genies() {
    Plugin plugin;
    plugin.path = "..";
    plugin_instance = &plugin;
    std::unique_ptr<RackNES> nes(new RackNES);
    nes->model = modelRackNES;
    nes->id = 123;
    InputGenie input;
    OutputGenie output;
    input.model = modelInputGenie;
    output.model = modelOutputGenie;
    nes->rightExpander.module = &output;
    output.leftExpander.module = nes.get();
    nes->leftExpander.module = &input;
    input.rightExpander.module = nes.get();
    load_rom(*nes, bundledROMs[0].path());
    assert(nes->emulator.has_game());
    Module::ProcessArgs args = {};
    args.sampleRate = 48000;
    args.sampleTime = 1.f / args.sampleRate;
    auto flip = [](Module::Expander& side) {
        assert(side.messageFlipRequested);
        std::swap(side.producerMessage, side.consumerMessage);
        side.messageFlipRequested = false;
    };
    auto sample = [&]() {
        input.process(args);
        nes->process(args);
        output.process(args);
        flip(nes->rightExpander);
        flip(nes->leftExpander);
        flip(output.leftExpander);
        flip(input.rightExpander);
        ++args.frame;
    };
    for (int i = 0; i < 8; ++i) sample();
    assert(input.gameMap.gameId == ORBIT_16 && output.gameMap.gameId == ORBIT_16);
    const float values[] = {4.85f, 10.f, 0.f, 10.f, 5.f, 0.f, 0.f, 0.f};
    for (int row = 0; row < 8; ++row) {
        input.selectElement(row, row);
        output.selectElement(row, row);
        input.inputs[row].channels = 1;
        input.inputs[row].setVoltage(values[row]);
        output.outputs[row].channels = 1;
    }
    auto volts = [&](int row) { return output.outputs[row].getVoltage(); };
    int edges[8] = {};
    bool high[8] = {};
    int first = -1;
    int last = -1;
    for (int i = 0; i < 144000; ++i) {
        sample();
        for (int row : {1, 3, 5, 6, 7}) {
            assert(volts(row) == 0.f || volts(row) == 10.f);
            if (volts(row) && !high[row]) {
                ++edges[row];
                if (row == 7) {
                    if (first < 0) first = i;
                    last = i;
                } else if (row != 6) {
                    const float pitch = volts(row - 1);
                    assert(std::abs(pitch * 12 - std::round(pitch * 12)) < 0.0001f);
                    if (row == 1) assert(pitch >= 0.f && pitch <= 1.f);
                    if (row == 3) assert(pitch >= 1.f && pitch <= 2.f);
                    if (row == 5) assert(pitch >= -2.f && pitch < 0.f);
                }
            }
            high[row] = volts(row) > 0.f;
        }
    }
    assert(edges[7] >= 26 && edges[7] <= 28);
    assert(std::abs((last - first) - (edges[7] - 1) * 720000.f / 137.f) < 810.f);
    assert(edges[1] == edges[7] && edges[3] == edges[7]);
    assert(edges[5] == (edges[7] + 3) / 4 && edges[6] > 0);
    auto* ram = nes->emulator.get_memory_buffer();
    assert(ram[0x60] == 137 && ram[0x61] == 3 && ram[0x62] == 0 && ram[0x63] == 3);
    assert(ram[0x64] == 1);
    input.inputs[6].setVoltage(5.f);
    for (int i = 0; i < 2000; ++i) sample();
    for (int i = 0; i < 8000; ++i) {
        sample();
        for (int row : {1, 3, 5, 6, 7}) assert(volts(row) == 0.f);
    }
    nes->emulator.save();
    auto* saved = nes->dataToJson();
    for (auto key : {"emulator", "backup"})
        assert(hasPath(json_object_get(saved, key), "racknes://orbit-16"));
    plugin.path = "../.";
    std::unique_ptr<RackNES> restored(new RackNES);
    restored->dataFromJson(saved);
    assert(!restored->rom_reload_failed_signal && restored->emulator.has_backup());
    assert(restored->emulator.get_rom_path() == bundledROMs[0].path());
    assert(restored->emulator.get_memory_buffer()[0x60] == 137);
    assert(hasPath(json_object_get(saved, "emulator"), "racknes://orbit-16"));
    json_decref(saved);

    // Change cartridges with both expanders still connected. Orbit's rows
    // must disappear before the new instrument can accept any assignments.
    load_rom(*nes, bundledROMs[1].path());
    auto run = [&](int samples) {
        for (int i = 0; i < samples; ++i) sample();
    };
    run(8000);
    assert(input.gameMap.gameId == PULSE_BAY && output.gameMap.gameId == PULSE_BAY);
    for (int row = 0; row < 8; ++row) {
        assert(input.memLoc[row] == -1 && output.memLoc[row] == -1);
        assert(volts(row) == 0.f);
        input.inputs[row].setVoltage(0.f);
        input.selectElement(row, row);
        output.selectElement(row, row);
    }
    run(1600);
    auto send = [&](int row, float voltage) { input.inputs[row].setVoltage(voltage); };
    send(0, 6.f);  // G4
    send(1, 2.f);
    send(2, 4.f);  // E3
    send(3, 5.f);
    send(4, 3.33f);
    send(5, 5.f);
    run(4800);
    ram = nes->emulator.get_memory_buffer();
    assert(ram[0x400] == 8 + 4);  // Reed and degree four, recorded once
    assert(volts(0) == 7.f / 12 && volts(1) == 10.f);
    assert(volts(4) == -8.f / 12 && volts(5) == 10.f);
    assert(volts(3) == 0.f && volts(7) == 0.f);
    send(5, 0.f);
    send(1, 1.9f);
    input.inputs[3].channels = 0;
    run(3200);
    assert(volts(0) == 7.f / 12 && volts(1) == 0.f);
    assert(volts(4) == -8.f / 12 && volts(5) == 0.f);

    // A short trigger closes the loop. Count the first playback and wrap.
    send(5, 5.f);
    run(8);
    send(5, 0.f);
    int starts = 0;
    int loopNotes = 0;
    bool startHigh = false;
    bool loopHigh = false;
    for (int i = 0; i < 12000; ++i) {
        sample();
        if (volts(7) && !startHigh) ++starts;
        if (volts(3) && !loopHigh) ++loopNotes;
        startHigh = volts(7) == 10.f;
        loopHigh = volts(3) == 10.f;
        if (loopHigh) assert(volts(2) == 7.f / 12);
    }
    assert(starts == 2 && loopNotes == 2 && volts(2) == 7.f / 12);
    for (int row : {6, 7}) {
        send(row, 5.f);
        run(8);
        send(row, 0.f);
        int highSamples = 0;
        for (int i = 0; i < 2400; ++i) {
            sample();
            if (volts(6) == 10.f) ++highSamples;
        }
        assert(highSamples > 790 && highSamples < 810);
    }
    send(5, 5.f);
    send(0, 10.f);
    send(1, 10.f);
    send(4, 10.f);
    run(2400);
    assert(volts(0) == 1.f && volts(1) == 10.f);
    run(12000);
    assert(volts(1) == 0.f && volts(3) == 0.f && volts(7) == 0.f);

    load_rom(*nes, bundledROMs[3].path());
    run(8000);
    assert(input.gameMap.gameId == BREAKBEAT_BANDIT && output.gameMap.gameId == BREAKBEAT_BANDIT);
    for (int row = 0; row < 8; ++row) {
        assert(input.memLoc[row] == -1 && output.memLoc[row] == -1);
        input.inputs[row].channels = 1;
        send(row, 0.f);
        input.selectElement(row, row);
        output.selectElement(row, row);
    }
    send(0, 5.f);
    send(1, 10.f);
    send(2, 10.f);
    send(3, 10.f);
    send(6, 5.f);  // Hold the internal clock.
    run(16000);
    ram = nes->emulator.get_memory_buffer();
    assert(ram[0x60] == 150 && ram[0x61] == 15 && ram[0x62] == 3 && ram[0x63] == 15);
    assert(volts(0) == 0.f && volts(7) == 0.f);
    send(4, 5.f);
    run(8);
    send(4, 0.f);
    int snares = 0;
    for (int i = 0; i < 2400; ++i) {
        sample();
        assert(volts(5) == volts(7) && volts(2) == 0.f);
        if (volts(5) == 10.f) ++snares;
    }
    assert(snares > 790 && snares < 810 && volts(1) == 10.f);
    send(7, 5.f);
    run(2400);
    assert(ram[0x70] == 1 && ram[0x71] == 14);  // Reverse order.
    send(5, 5.f);
    int repeats = 0;
    bool striking = false;
    for (int i = 0; i < 8000; ++i) {
        sample();
        if (volts(7) && !striking) ++repeats;
        striking = volts(7) == 10.f;
    }
    assert(repeats >= 3 && repeats <= 4);
    assert(ram[0x70] == 1 && ram[0x71] == 14);
    input.inputs[5].channels = 0;
    input.inputs[6].channels = 0;
    run(12000);
    assert(ram[0x70] == 2 && ram[0x71] == 13);

    // Hold the sequencer at step two and clock each generated hit by hand.
    input.inputs[6].channels = 1;
    send(6, 5.f);
    send(7, 0.f);
    auto press = [&](int button) {
        nes->inputs[button].setVoltage(5.f);
        run(2000);
        nes->inputs[button].setVoltage(0.f);
        run(2000);
    };
    auto groove = [&]() { return std::vector<uint8_t>(ram + 0x30, ram + 0x40); };
    auto nextStep = [&]() {
        send(7, 5.f);
        run(1600);
        send(7, 0.f);
        run(1600);
        assert(ram[0x71] == ram[0x30 + ram[0x70]]);
    };
    press(RackNES::INPUT_PLAYER2_A);
    const auto locked = groove();
    for (int i = 0; i < 16; ++i) nextStep();
    assert(groove() == locked && ram[0x70] == 2);
    press(RackNES::INPUT_PLAYER2_B);
    for (int bar = 0; bar < 2; ++bar) {
        const auto before = groove();
        for (int i = 0; i < 8; ++i) nextStep();
        int changes = 0;
        for (int i = 0; i < 16; ++i) {
            if (before[i] == ram[0x30 + i]) continue;
            assert(i % 2 && i / 8 == 1 - bar && ram[0x30 + i] < 16);
            ++changes;
        }
        assert(changes == 1);
    }
    nes->inputs[RackNES::INPUT_PLAYER1_SELECT].setVoltage(5.f);
    press(RackNES::INPUT_PLAYER1_DOWN);
    const auto frozen = groove();
    for (int i = 0; i < 16; ++i) nextStep();
    assert(groove() == frozen);
    press(RackNES::INPUT_PLAYER1_UP);
    nes->inputs[RackNES::INPUT_PLAYER1_SELECT].setVoltage(0.f);
    run(2000);
    assert(groove() != frozen && ram[0x61] == 15);
    nextStep();
    press(RackNES::INPUT_PLAYER1_SELECT);
    send(7, 5.f);
    run(2000);
    assert(ram[0x70] == 4 && ram[0x71] == 11);  // Back to reverse.

    // Pin the startup seed before the first CPU cycle. Different seeds
    // should change the reception without moving the tuning needle.
    auto reception = [&](uint8_t seed) {
        load_rom(*nes, bundledROMs[4].path());
        auto* memory = nes->emulator.get_memory_buffer();
        assert(memory[0x300] & 1);
        memory[0x300] = seed;
        memory[0x301] = 0;
        run(8000);
        std::vector<int> phrase;
        for (int frame = 0; frame < 24; ++frame) {
            run(800);
            assert(memory[0x70] == 16 && memory[0x73] == 1);
            phrase.push_back(memory[0x75] ? memory[0x74] : 0);
        }
        return phrase;
    };
    const auto firstPhrase = reception(1);
    assert(reception(129) != firstPhrase);
    assert(reception(1) == firstPhrase);
    load_rom(*nes, bundledROMs[4].path());
    assert(nes->emulator.get_memory_buffer()[0x300] & 1);
    run(8000);
    assert(input.gameMap.gameId == RADIO_1985 && output.gameMap.gameId == RADIO_1985);
    for (int row = 0; row < 8; ++row) {
        assert(input.memLoc[row] == -1 && output.memLoc[row] == -1);
        input.inputs[row].channels = 1;
        send(row, 0.f);
        input.selectElement(row, row);
        output.selectElement(row, row);
    }
    run(1600);  // Arm the trigger rows at 0 V.
    send(4, 5.f);  // Hold the first note after rewind.
    send(7, 5.f);
    run(3200);
    assert(volts(0) == 0.f && volts(2) == 0.f && volts(3) == 0.f);
    assert(volts(5) == 0.f && volts(6) == 0.f && volts(7) > 5.f);
    send(3, 5.f);
    run(2400);
    assert(volts(7) == 0.f);  // Squelch suppresses static.
    for (int station = 0; station < 6; ++station) {
        send(0, 10.f * (16 + 32 * station) / 191);
        run(2400);
        assert(volts(1) == station * 2.f && volts(2) == 10.f && volts(3) == 10.f);
        if (station == 1) assert(volts(4) == 19.f / 12 && volts(5) == 10.f);
    }
    input.inputs[0].channels = 0;
    send(6, 5.f);
    run(4800);
    assert(volts(1) == 0.f && volts(5) == 10.f);  // Seek wraps once.
    send(5, 5.f);
    run(2400);
    assert(volts(5) == 0.f && volts(7) == 0.f && volts(3) == 10.f);

    load_rom(*nes, bundledROMs[7].path());
    run(12000);
    ram = nes->emulator.get_memory_buffer();
    assert(input.gameMap.gameId == BIT_CRUSHER && output.gameMap.gameId == BIT_CRUSHER);
    assert(input.gameMap.getNumCheats() == 13 && output.gameMap.getNumCheats() == 11);
    assert(ram[0x60] == 128 && ram[0x61] == 50 && ram[0x300] == 3);
    const int controls[] = {0, 1, 8, 9, 10, 7, 2, 6};
    const float crusher_volts[] = {4.f, 2.f, 5.f, 0.f, 0.f, 0.f, 10.f, 0.f};
    for (int row = 0; row < 8; ++row) {
        assert(input.memLoc[row] == -1 && output.memLoc[row] == -1);
        input.inputs[row].channels = 1;
        send(row, crusher_volts[row]);
        input.selectElement(row, controls[row]);
        output.selectElement(row, row);
    }
    run(2400);
    assert(ram[0x60] == 120 && ram[0x61] == 55 && ram[0x62] == 7);
    auto strike = [&](int command) {
        unsigned gates = 0;
        for (int i = 0; i < 2400; ++i) {
            send(command, i < 48 ? 5.f : 0.f);
            sample();
            for (int row : {0, 1, 2, 3, 4, 5, 7})
                if (volts(row) == 10.f) gates |= 1u << row;
        }
        return gates;
    };
    assert(strike(4) == 0xA9);  // Press, Steam, Accent and Bar
    run(12000);
    assert(ram[0x76] == 0);
    assert(strike(3) == 0 && ram[0x76] == 1);
    assert(std::abs(volts(6) - 10.f / 15) < 0.001f);
    assert(strike(5) == 0);
    assert(strike(3) == 0x1E);  // Fill adds all four upper voices.
    assert(ram[0x300] == 3 && ram[0x302] == 0);
    press(RackNES::INPUT_PLAYER1_A);
    assert(ram[0x300] == 2 && strike(4) == 0xA8);
    send(7, 10.f);
    run(1600);
    assert(strike(3) == 0x1F);  // Chaos inverts the empty second step.
    send(7, 0.f);
    run(1600);
    assert(strike(4) == 0xA8 && strike(3) == 0);
    assert(ram[0x300] == 2 && ram[0x301] == 0);
    press(RackNES::INPUT_PLAYER1_SELECT);
    press(RackNES::INPUT_PLAYER1_UP);  // Wrap to Chance.
    press(RackNES::INPUT_PLAYER1_RIGHT);
    assert(ram[0x300] == 0x82);
    press(RackNES::INPUT_PLAYER1_UP);  // Repeat
    press(RackNES::INPUT_PLAYER1_RIGHT);
    assert(ram[0x300] == 0xA2);
    press(RackNES::INPUT_PLAYER1_UP);  // Sound
    press(RackNES::INPUT_PLAYER1_RIGHT);
    assert(ram[0x300] == 0xA6);

    // In edit mode A generates a page, B toggles bar-by-bar evolution.
    auto page = [&]() {
        std::vector<uint8_t> result;
        for (int address = 0x300; address <= 0x700; address += 256)
            result.insert(result.end(), ram + address, ram + address + 16);
        return result;
    };
    const auto written = page();
    press(RackNES::INPUT_PLAYER1_A);
    const auto fresh = page();
    assert(fresh != written && !ram[0x79]);
    for (int i = 0; i < 16; ++i) strike(3);
    assert(page() == fresh);
    output.selectElement(6, 9);
    press(RackNES::INPUT_PLAYER1_B);
    assert(volts(6) == 10.f);
    strike(4);
    const auto evolved = page();
    for (int row = 0; row < 5; ++row) {
        int differences = 0;
        for (int i = row * 16; i < (row + 1) * 16; ++i)
            if (fresh[i] != evolved[i]) ++differences;
        assert(differences == 1);
    }
    for (int i : {0, 4, 8, 12, 20, 28, 50, 54, 58, 62}) assert(evolved[i] == 3);
    input.selectElement(5, 12);
    run(1600);
    strike(5);
    assert(!volts(6));
    strike(4);
    assert(page() == evolved);
    input.selectElement(5, 11);
    output.selectElement(7, 10);
    run(1600);
    assert(strike(5) == 0x80 && page() != evolved);

    load_rom(*nes, bundledROMs[8].path());
    run(12000);
    assert(input.gameMap.gameId == NOISE_DEPARTMENT);
    assert(output.gameMap.gameId == NOISE_DEPARTMENT);
    assert(input.gameMap.getNumCheats() == 8 && output.gameMap.getNumCheats() == 8);
    const float noise_settings[] = {10.f, 5.f, 0.f, 5.f, 10.f, 0.f, 0.f, 0.f};
    for (int row = 0; row < 8; ++row) {
        assert(input.memLoc[row] == -1 && output.memLoc[row] == -1);
        send(row, noise_settings[row]);
        input.selectElement(row, row);
        output.selectElement(row, row);
    }
    run(2400);
    assert(volts(0) == 10.f && !volts(1) && !volts(6));
    send(6, 5.f);
    run(48);
    send(6, 0.f);
    run(1000);
    assert(volts(1) == 10.f && volts(4) > 0.f && volts(5) > 0.f);
    run(16000);
    assert(!volts(1) && !volts(4) && !volts(5) && !volts(6));
    send(7, 5.f);
    run(12000);
    assert(volts(1) == 10.f);
    input.inputs[7].channels = 0;
    run(18000);
    assert(!volts(1));
    press(RackNES::INPUT_PLAYER1_START);
    assert(volts(7) == 10.f);
    press(RackNES::INPUT_PLAYER1_START);
    for (int row = 1; row < 6; ++row) input.inputs[row].channels = 0;
    auto* lab_ram = nes->emulator.get_memory_buffer();
    auto sliders = [&]() { return std::vector<uint8_t>(lab_ram + 6, lab_ram + 11); };
    auto chord = [&](int button) {
        nes->inputs[RackNES::INPUT_PLAYER1_SELECT].setVoltage(5.f);
        run(1600);
        press(button);
        nes->inputs[RackNES::INPUT_PLAYER1_SELECT].setVoltage(0.f);
        run(1600);
    };
    press(RackNES::INPUT_PLAYER1_SELECT);
    const auto rolled = sliders();
    assert(volts(0) == 10.f && !volts(7) && !lab_ram[0x78]);
    run(24000);
    assert(sliders() == rolled);
    chord(RackNES::INPUT_PLAYER1_START);
    assert(volts(7) == 10.f && lab_ram[0x78] && sliders() != rolled);
    const auto flowing = sliders();
    run(32000);
    assert(sliders() != flowing && volts(0) == 10.f);
    press(RackNES::INPUT_PLAYER1_START);
    const auto locked_sound = sliders();
    run(32000);
    assert(!lab_ram[0x78] && !volts(7) && sliders() == locked_sound);
    input.inputs[0].channels = 0;
    chord(RackNES::INPUT_PLAYER1_B);
    assert(!volts(0) && sliders() == std::vector<uint8_t>({8, 8, 8, 10, 0}));
    for (int row = 0; row < 6; ++row) input.inputs[row].channels = 1;

    load_rom(*nes, bundledROMs[5].path());
    run(12000);
    ram = nes->emulator.get_memory_buffer();
    assert(input.gameMap.gameId == RASTER_DREAMS && output.gameMap.gameId == RASTER_DREAMS);
    const float raster[] = {10.f, 10.f, 5.f, 0.f, 10.f, 0.f, 10.f, 0.f};
    for (int row = 0; row < 8; ++row) {
        assert(input.memLoc[row] == -1 && output.memLoc[row] == -1);
        input.inputs[row].channels = 1;
        send(row, raster[row]);
        input.selectElement(row, row);
        output.selectElement(row, row);
    }
    run(18000);
    assert(ram[0x60] == 7 && ram[0x61] == 15 && ram[0x62] == 8);
    assert(!ram[0x63] && ram[0x64] == 255 && !ram[0x65] && ram[0x66] == 255);
    const auto phase = ram[0x70];
    run(3200);
    assert(ram[0x70] == phase && !volts(6) && !volts(7));
    for (int row = 0; row < 5; ++row)
        assert(std::abs(volts(row) - ram[0x70 + row] * 10.f / 255) < 0.001f);
    send(7, 5.f);
    run(1600);
    assert(volts(5) > 9.f);
    run(28000);
    assert(!volts(5) && !ram[0x67]);  // Held high through the entire decay.
    send(2, 10.f);
    int wraps = 0;
    int events = 0;
    bool wasCycle = false;
    bool wasEvent = false;
    for (int i = 0; i < 40000; ++i) {
        sample();
        if (volts(6) && !wasCycle) ++wraps;
        if (volts(7) && !wasEvent) ++events;
        wasCycle = volts(6);
        wasEvent = volts(7);
    }
    assert(wraps >= 1 && wraps <= 2 && events >= 12 && events <= 13);
    send(2, 0.f);
    run(1600);
    const auto reverse = ram[0x70];
    run(1600);
    assert(ram[0x70] == static_cast<uint8_t>(reverse - 16));

    // Visit every eye through the two position cables. Only a fresh ping
    // within reach should light a diamond, even with the tide stopped.
    send(2, 5.f);
    for (int row = 0; row < 4; ++row) output.selectElement(row, 8 + row);
    const int sites[][2] = {
        {158, 109}, {198, 41}, {74, 53}, {26, 113},
        {94, 164}, {42, 224}, {158, 220}, {230, 160}
    };
    for (int i = 0; i < 8; ++i) {
        send(7, 0.f);
        send(3, sites[i][0] * 10.f / 255);
        send(4, sites[i][1] * 10.f / 255);
        run(2400);
        assert(volts(1) == 10.f && volts(0) == i * 1.25f);
        send(7, 5.f);
        int highSamples = 0;
        for (int j = 0; j < 2400; ++j) {
            sample();
            if (volts(2)) ++highSamples;
        }
        assert(highSamples >= 780 && highSamples <= 820);
        assert(volts(1) == 0.f && volts(0) == (i + 1) * 1.25f);
        assert(volts(3) == (i == 7 ? 10.f : 0.f));
    }
    press(RackNES::INPUT_PLAYER1_START);
    run(1600);
    assert(!volts(0) && !volts(3));

    load_rom(*nes, bundledROMs[6].path());
    run(12000);
    ram = nes->emulator.get_memory_buffer();
    assert(input.gameMap.gameId == CHAOS_CARTRIDGE);
    assert(output.gameMap.gameId == CHAOS_CARTRIDGE);
    assert(input.gameMap.getNumCheats() == 16 && output.gameMap.getNumCheats() == 19);
    // Logistic defaults to 7.5 steps per second. Editing growth by one
    // unit should leave the shared Rate and the selected engine alone.
    press(RackNES::INPUT_PLAYER1_RIGHT);
    assert(ram[0x60] == 1);
    const int before = ram[0x82];
    run(48000);
    assert(ram[0x82] - before == 7 || ram[0x82] - before == 8);
    press(RackNES::INPUT_PLAYER1_START);
    press(RackNES::INPUT_PLAYER1_DOWN);
    const auto growth = ram[0x62];
    press(RackNES::INPUT_PLAYER1_RIGHT);
    assert(ram[0x60] == 1 && ram[0x62] == growth + 1 && ram[0x61] == 192);
    press(RackNES::INPUT_PLAYER1_START);
    const float lab[] = {0.f, 0.f, 7.f, 5.f, 3.f, 5.f, 0.f, 0.f};
    for (int row = 0; row < 8; ++row) {
        assert(input.memLoc[row] == -1 && output.memLoc[row] == -1);
        input.inputs[row].channels = 1;
        send(row, lab[row]);
        input.selectElement(row, row);
        output.selectElement(row, row);
    }
    run(2400);
    auto pulse = [&](int row) {
        send(row, 5.f);
        run(48);
        send(row, 0.f);
        run(2352);
    };
    auto state = [&]() {
        return std::vector<uint8_t>(ram + 0x70, ram + 0x76);
    };
    for (int system = 0; system < 8; ++system) {
        send(0, 10.f * system / 7);
        run(3200);
        pulse(7);
        assert(ram[0x60] == system && !ram[0x61] && ram[0x82] == 1);
        const auto initial = state();
        for (int i = 0; i < 8; ++i) {
            pulse(6);
            assert(ram[0x82] == i + 2);
            for (int row = 0; row < 5; ++row)
                assert(std::abs(volts(row) - ram[0x70 + row] * 10.f / 255) < 0.001f);
            assert(volts(5) == (ram[0x75] - 60) / 12.f);
            assert(!volts(6) && !volts(7));
        }
        const auto sequence = state();
        assert(sequence != initial);
        pulse(7);
        assert(state() == initial);
        for (int i = 0; i < 8; ++i) pulse(6);
        assert(state() == sequence);
    }
    // The eight Automata probes form X in most-significant-bit order.
    send(0, 20.f / 7);
    for (int row = 0; row < 8; ++row) output.selectElement(row, 8 + row);
    run(3200);
    for (int i = 0; i < 8; ++i) {
        pulse(6);
        for (int row = 0; row < 8; ++row)
            assert(volts(row) == ((ram[0x70] & (128 >> row)) ? 10.f : 0.f));
    }
    input.selectElement(2, 9);  // Freeze
    send(2, 5.f);
    send(1, 10.f);
    run(2400);
    const int held = ram[0x82];
    pulse(6);
    assert(ram[0x82] == held);
    input.selectElement(6, 11);  // Single Step bypasses Freeze.
    run(1600);
    pulse(6);
    assert(ram[0x82] == held + 1);
    send(2, 0.f);
    run(4800);
    assert(ram[0x82] >= held + 6);

    // Clock a locked eight-bit register, then transpose while stopped.
    input.selectElement(2, 2);
    send(2, 0.f);
    send(1, 0.f);
    send(0, 50.f / 7);
    output.selectElement(0, 5);
    output.selectElement(1, 18);
    run(4000);
    pulse(7);
    const auto pattern = ram[0x70];
    for (int i = 0; i < 8; ++i) pulse(6);
    assert(ram[0x70] == pattern && ram[0x82] == 9);
    assert(std::abs(volts(1) - 90.f / 255) < 0.001f);
    const float base = volts(0);
    input.selectElement(3, 13);
    send(3, 10.f);
    input.selectElement(4, 14);
    send(4, 10.f);
    run(2400);
    assert(ram[0x6E] == 2 && std::abs(volts(0) - base - 11.f / 12) < 0.001f);
    pulse(6);
    assert(ram[0x82] == 10);  // Silent still advances.
    for (int row = 0; row < 8; ++row) input.inputs[row].channels = 0;
    press(RackNES::INPUT_PLAYER1_RIGHT);
    assert(ram[0x60] == 6);
    press(RackNES::INPUT_PLAYER1_SELECT);
    assert(ram[0x6E] == 0);

    // Drive the 6502 jukebox through both real expander buffers. A held
    // selector changes songs only once. Play also retriggers the same song.
    load_rom(*nes, bundledROMs[2].path());
    run(12000);
    ram = nes->emulator.get_memory_buffer();
    assert(input.gameMap.gameId == TRASH_DASH && output.gameMap.gameId == TRASH_DASH);
    assert(input.gameMap.getMaxValue(10) == 32);
    assert(output.gameMap.getMaxValue(37) == 32 && output.gameMap.getMaxValue(40) == 32);
    assert(input.gameMap.getNumCheats() == 15 && output.gameMap.getNumCheats() == 51);
    assert(output.gameMap.getAddress(48) == 0x655);
    assert(output.gameMap.getAddress(49) == 0x641 && output.gameMap.getAddress(50) == 0x642);
    assert(dash3Output.count == 57 && dash3Output.parameters[52].address == 0x65D);
    for (int i = 0; i < 4; ++i) {
        const auto& pickup = dash3Output.parameters[53 + i];
        assert(pickup.address == 0x641 + i && pickup.mapping == Mapping::Trigger);
    }
    // Track selection and playback feedback use distinct bytes. The next
    // output reports jukebox state as a gate, not a track number.
    assert(input.gameMap.getAddress(0) == 0x600 && output.gameMap.getAddress(0) == 0x656);
    assert(input.gameMap.getMinValue(0) == 1 && input.gameMap.getMaxValue(0) == 45);
    assert(!output.gameMap.isToggle(0) && output.gameMap.isToggle(1));
    for (int row = 0; row < 8; ++row) {
        assert(input.memLoc[row] == -1 && output.memLoc[row] == -1);
        input.inputs[row].channels = 1;
        send(row, 0.f);
        input.selectElement(row, row);
        output.selectElement(row, row);
    }
    run(6400);
    assert(volts(1) == 10.f && volts(0) == 0.f && ram[0x656] == 1);
    const auto firstCue = ram[0x620];
    run(3200);
    assert(ram[0x620] == firstCue);
    for (int track = 1; track <= 45; ++track) {
        const float selector = 10.f * (track - 1) / 44;
        send(0, selector);
        run(3200);
        assert(ram[0x656] == track && ram[0x48C] == track - 1);
        assert(std::abs(volts(0) - selector) < 0.001f);
    }
    send(0, 5.f);
    run(4800);
    assert(ram[0x656] == 23 && volts(0) == 5.f);
    send(4, 5.f);
    send(0, 10.f);
    run(4800);
    assert(ram[0x656] == 23);
    auto triggerWidth = [&](int in, int out) {
        int width = 0;
        send(in, 5.f);
        for (int i = 0; i < 4800; ++i) {
            if (i == 8) send(in, 0.f);
            sample();
            assert(volts(out) == 0.f || volts(out) == 10.f);
            if (volts(out)) ++width;
        }
        assert(width == 48 || width == 49);
    };
    triggerWidth(1, 3);
    assert(ram[0x656] == 45 && volts(0) == 10.f);
    triggerWidth(1, 3);
    assert(ram[0x656] == 45);
    triggerWidth(2, 3);
    assert(ram[0x656] == 1);
    triggerWidth(3, 3);
    assert(ram[0x656] == 45);
    send(5, 5.f);
    run(3200);
    const auto heldSteps = ram[0x621];
    run(16000);
    assert(ram[0x621] == heldSteps);
    input.inputs[5].channels = 0;
    run(16000);
    assert(ram[0x621] != heldSteps);
    send(7, 5.f);
    run(6400);
    assert(!volts(1) && !ram[0x48b]);
    for (int row = 0; row < 8; ++row) {
        input.inputs[row].channels = 0;
        send(row, 0.f);
    }
    run(2400);
    input.selectElement(1, 9);   // Start
    input.selectElement(2, 11);  // P1 jump
    input.selectElement(3, 13);  // P1 action
    output.selectElement(2, 7);  // P1 jump event
    output.selectElement(3, 9);  // P1 dash event
    for (int row = 1; row <= 3; ++row) input.inputs[row].channels = 1;
    run(1600);
    send(1, 5.f);
    run(8000);
    send(1, 0.f);
    assert(ram[0] == 1 && ram[0x65b] == 1);
    input.inputs[0].channels = 1;
    send(0, 10.f);
    triggerWidth(2, 2);
    triggerWidth(3, 3);
    assert(ram[0x624] == 1 && ram[0x626] == 1 && !ram[0x48b]);
    assert(ram[0] == 1 && ram[0x652] < 192);
    assert(gameForCRC(0xDB7DC7ED) == -1);

    plugin_instance = nullptr;
}

/// Exercise the real launcher CPU, both serial ports and the UI loader.
static void check_launcher() {
    Plugin plugin;
    plugin.path = "..";
    plugin_instance = &plugin;
    std::unique_ptr<RackNES> nes(new RackNES);
    nes->onAdd({});
    Module::ProcessArgs args = {};
    args.sampleRate = 48000;
    args.sampleTime = 1.f / args.sampleRate;
    auto run = [&](int samples) {
        while (samples-- > 0) {
            nes->process(args);
            ++args.frame;
        }
    };
    auto press = [&](int input) {
        auto& port = nes->inputs[input];
        port.channels = 1;
        port.setVoltage(5.f);
        run(3200);
        port.setVoltage(0.f);
        run(2400);
    };
    assert(nes->isLauncher() && nes->emulator.get_rom_path() == launcherROM.path());
    run(12000);
    // Both the logo and highlighted row should be visible after boot.
    const auto* pixels = nes->readScreen();
    const auto* preview = launcherPreview();
    assert(preview && preview == launcherPreview());
    assert(std::memcmp(preview, pixels, NES::Emulator::SCREEN_BYTES) == 0);
    const int stride = NES::Emulator::WIDTH * 4;
    for (int y : {16, 112}) {
        int bright = 0;
        for (int i = y * stride; i < (y + 8) * stride; i += 4)
            if (pixels[i] > 120 || pixels[i + 1] > 120) ++bright;
        assert(bright > 40);
    }
    auto* ram = nes->emulator.get_memory_buffer();
    assert(ram[0x3fe] == nes->title_count && ram[0] == 0);
    assert(nes->outputs[RackNES::OUTPUT_MIX].getVoltage() == 0.f);
    ram[0x3ff] = 255;
    run(1600);
    nes->pollROM();
    assert(!nes->loading.valid() && !nes->pending.load());
    press(RackNES::INPUT_PLAYER2_UP);
    assert(ram[0] == nes->title_count - 1);
    auto* state = nes->dataToJson();
    assert(hasPath(json_object_get(state, "emulator"), launcherROM.uri));
    nes.reset(new RackNES);
    nes->dataFromJson(state);
    json_decref(state);
    nes->onAdd({});
    ram = nes->emulator.get_memory_buffer();
    assert(nes->isLauncher() && ram[0] == nes->title_count - 1);
    press(RackNES::INPUT_PLAYER1_DOWN);
    assert(ram[0] == 0);

    unsigned index = 0;
    for (const auto& entry : romMenu) {
        const auto* rom = entry.cartridge();
        if (!rom) continue;
        if (index) {
            load_rom(*nes, launcherROM.path());
            run(12000);
        }
        for (unsigned i = 0; i < index; ++i) press(RackNES::INPUT_PLAYER1_DOWN);
        assert(nes->emulator.get_memory_buffer()[0] == index);
        auto& button = nes->params[index % 2 ? RackNES::PARAM_PLAYER1_START : RackNES::PARAM_PLAYER2_A];
        button.setValue(1.f);
        run(3200);
        assert(nes->launch_request.load() == index + 1);
        nes->pollROM();
        if (nes->loading.valid()) nes->loading.wait();
        nes->pollROM();
        run(3200);
        assert(nes->activeBundledROM.load() == rom && nes->emulator.get_rom_path() == rom->path());
        assert(!*nes->emulator.get_controller(0) && !*nes->emulator.get_controller(1));
        button.setValue(0.f);
        run(32);
        assert(!nes->suppressed_buttons);
        nes->emulator.get_memory_buffer()[0x3ff] = 1;
        run(1600);
        assert(!nes->launch_request.load());
        ++index;
    }
    assert(index == nes->title_count && index > 0);
    state = nes->dataToJson();
    nes.reset(new RackNES);
    nes->dataFromJson(state);
    nes->onAdd({});
    assert(!nes->isLauncher() && nes->emulator.has_game());
    // Rack Initialize after patch restore must boot a playable, clean launcher.
    for (int repeat = 0; repeat < 2; ++repeat) {
        nes->emulator.save();
        assert(nes->emulator.has_backup());
        static_cast<Module&>(*nes).onReset(Module::ResetEvent{});
        assert(nes->isLauncher() && !nes->emulator.has_backup());
        run(12000);
        assert(nes->emulator.get_memory_buffer()[0] == 0);
        press(RackNES::INPUT_PLAYER1_DOWN);
        assert(nes->emulator.get_memory_buffer()[0] == 1);
    }
    json_object_set_new(cartridgeData(json_object_get(state, "emulator")),
                        "rom_path", json_string("missing.nes"));
    nes.reset(new RackNES);
    nes->dataFromJson(state);
    json_decref(state);
    nes->onAdd({});
    assert(nes->rom_reload_failed_signal && !nes->emulator.has_game());
    state = nes->dataToJson();
    nes.reset(new RackNES);
    nes->dataFromJson(state);
    json_decref(state);
    nes->onAdd({});
    assert(!nes->isLauncher() && !nes->emulator.has_game());
    plugin_instance = nullptr;
}

/// A retired URI selects the current game without importing old RAM or SAVE.
static void check_retired_rom(const char* uri, const char* title) {
    Plugin plugin;
    plugin.path = "..";
    plugin_instance = &plugin;
    std::unique_ptr<RackNES> module(new RackNES);
    load_rom(*module, bundledROMs[0].path());
    module->emulator.get_memory_buffer()[0x400] = 99;
    module->emulator.save();
    auto* saved = module->dataToJson();
    for (auto key : {"emulator", "backup"})
        json_object_set_new(cartridgeData(json_object_get(saved, key)), "rom_path", json_string(uri));
    module->dataFromJson(saved);
    const auto* rom = module->activeBundledROM.load();
    assert(!module->rom_reload_failed_signal && rom && std::string(rom->name) == title);
    assert(module->emulator.get_rom_path() == rom->path());
    assert(!module->emulator.has_backup() && module->emulator.get_memory_buffer()[0x400] == 0);
    assert(hasPath(json_object_get(saved, "emulator"), uri));
    json_decref(saved);
    saved = module->dataToJson();
    assert(hasPath(json_object_get(saved, "emulator"), rom->uri));
    json_decref(saved);
    plugin_instance = nullptr;
}

/// Preserve distinct live and SAVE values when the plugin moves.
static void check_bundled_state(const BundledROM& rom, const char* name, const char* uri,
                                const char* file, uint32_t crc, unsigned address) {
    Plugin plugin;
    plugin.path = "..";
    plugin_instance = &plugin;
    std::unique_ptr<RackNES> nes(new RackNES);
    if (name) assert(rom.name && std::string(rom.name) == name);
    else assert(!rom.name);
    assert(std::string(rom.file) == file);
    const auto* expected = name ? &rom : nullptr;
    nes->requestROM(rom.path());
    nes->loading.wait();
    nes->pollROM();
    assert(!nes->activeBundledROM.load());
    nes->handleNewROM();
    assert(nes->activeBundledROM.load() == expected);
    assert(nes->emulator.rom_identity() == uint64_t(crc) + 1);
    nes->emulator.get_memory_buffer()[address] = 3;
    nes->emulator.save();
    nes->emulator.get_memory_buffer()[address] = 6;
    auto* saved = nes->dataToJson();
    plugin.path = "../.";
    std::unique_ptr<RackNES> restored(new RackNES);
    restored->dataFromJson(saved);
    assert(!restored->rom_reload_failed_signal && restored->emulator.has_backup());
    assert(restored->emulator.get_rom_path() == rom.path());
    assert(restored->activeBundledROM.load() == expected);
    assert(restored->emulator.get_memory_buffer()[address] == 6);
    restored->emulator.restore();
    assert(restored->emulator.get_memory_buffer()[address] == 3);
    for (auto key : {"emulator", "backup"})
        assert(hasPath(json_object_get(saved, key), uri));
    json_decref(saved);

    load_rom(*restored, ".build/missing-bundled.nes");
    assert(restored->activeBundledROM.load() == expected);
    restored->onReset();
    assert(restored->isLauncher() && restored->emulator.get_rom_path() == launcherROM.path());

    // An externally loaded copy with identical bytes keeps its original path.
    const auto external = std::string("../") + file;
    load_rom(*nes, external);
    assert(!nes->activeBundledROM.load());
    saved = nes->dataToJson();
    assert(hasPath(json_object_get(saved, "emulator"), external.c_str()));
    json_decref(saved);
    plugin_instance = nullptr;
}

/// The sequel maps eight tracks per PRG bank. Check each transition and
/// the return from the final bank to the first street using real inputs.
static void check_trash_dash_3() {
    std::unique_ptr<RackNES> nes(new RackNES);
    load_rom(*nes, "../demos/trash-dash-3/TrashDash3.nes");
    assert(nes->emulator.has_game());
    Module::ProcessArgs args = {};
    args.sampleRate = 48000;
    args.sampleTime = 1.f / args.sampleRate;
    auto run = [&](int samples) {
        while (samples-- > 0) {
            nes->process(args);
            ++args.frame;
        }
    };
    auto tap = [&](int button) {
        nes->params[button].setValue(1.f);
        run(4800);
        nes->params[button].setValue(0.f);
        run(3200);
    };
    auto* ram = nes->emulator.get_memory_buffer();
    run(16000);
    const int screen = 0x48d, track = 0x656, cue = 0x487, page = 23;
    assert(ram[screen] == 8);
    auto readSprites = [&]() {
        json_t* state = nes->emulator.dataToJson();
        std::string sprites;
        assert(NES::decode_memory(json_object_get(json_object_get(state, "ppu"),
                                                  "sprite_memory"), 256, sprites));
        json_decref(state);
        return sprites;
    };
    auto checkTitle = [&](bool duo) {
        bool cookie = false, bite = false, heart = false, landed = false;
        // Sample slightly more than the 128-frame chase at 48 kHz.
        for (int frame = 0; frame < 132; ++frame) {
            run(800);
            const auto sprites = readSprites();
            const auto* oam = reinterpret_cast<const unsigned char*>(sprites.data());
            const int first = oam[1];
            assert(first == 218 || first == 136 || first == 48 || first == 2);
            const int body = first == 2 ? 0 : first == 136 ? 4 : 16;
            cookie |= first == 218 && oam[3] >= 200;
            bite |= first == 136 && oam[body] == 106;
            heart |= first == 48 && oam[0] < 115;
            landed |= first == 2 && oam[body] == 117;

            // Six tiles across the face, seven across the striped tail.
            int offset = body;
            for (int row = 0; row < 6; ++row) {
                for (int col = row < 3 ? 2 : 1; col < 8; ++col) {
                    assert(oam[offset] == oam[body] + 8 * row);
                    assert(oam[offset + 1] == row * 8 + col);
                    assert(oam[offset + 3] == oam[body + 3] + 8 * (col - 2));
                    offset += 4;
                }
            }
            // Three cheering heads followed by the two player lamps.
            assert(oam[offset + 1] == 101 && oam[offset + 17] == 88 && oam[offset + 33] == 76);
            offset += 48;
            assert(oam[offset + 3] == 94 && oam[offset + 7] == 158);
            assert(oam[offset + 1] == (duo ? 56 : 57));
            assert(oam[offset + 5] == (duo ? 57 : 56));
            int visible[240] = {};
            for (int i = 0; i < 256; i += 4) {
                for (int y = oam[i] + 1; y <= oam[i] + 8 && y < 240; ++y) {
                    ++visible[y];
                    assert(visible[y] <= 8);
                }
            }
        }
        assert(cookie && bite && heart && landed);
    };
    checkTitle(false);
    for (int i = 0; i < 112; ++i) {
        ram[0x600] = i + 1;
        run(5600);
        assert(ram[track] == i + 1 && ram[cue] == i);
        assert(ram[page] == 0xa0 + 4 * (i % 8));
    }
    tap(RackNES::PARAM_PLAYER1_RIGHT);
    assert(ram[track] == 1);
    tap(RackNES::PARAM_PLAYER1_B);
    assert(ram[screen] == 8 && ram[track] == 0);
    tap(RackNES::PARAM_PLAYER1_SELECT);
    checkTitle(true);
    const int storyPage = 0x66a;
    tap(RackNES::PARAM_PLAYER1_START);
    run(240000);
    assert(ram[screen] == 8 && ram[storyPage] == 1);
    nes->params[RackNES::PARAM_PLAYER1_A].setValue(1.f);
    run(240000);
    nes->params[RackNES::PARAM_PLAYER1_A].setValue(0.f);
    run(3200);
    assert(ram[storyPage] == 2 && !ram[0x65b]);
    for (int i = 3; i <= 5; ++i) {
        tap(RackNES::PARAM_PLAYER1_A);
        assert(ram[storyPage] == i);
    }
    tap(RackNES::PARAM_PLAYER1_A);
    assert(!ram[storyPage] && ram[screen] == 9 && ram[2] == 1);
    // Both players can choose Crumbs. Their badges share eight sprite
    // slots per line, even with both checkmarks and Bin Shield on.
    tap(RackNES::PARAM_PLAYER2_UP);
    tap(RackNES::PARAM_PLAYER1_SELECT);
    tap(RackNES::PARAM_PLAYER1_A);
    tap(RackNES::PARAM_PLAYER1_START);
    assert(ram[screen] == 9 && readSprites()[1] == 32);  // 2P TAP A
    tap(RackNES::PARAM_PLAYER2_A);
    const auto badges = readSprites();
    assert(badges[1] == 48 && badges[28 * 4 + 1] == 104);
    assert(badges[36 * 4 + 1] == 88 && badges[44 * 4 + 1] == 72);
    for (int y = 0; y < 240; ++y) {
        int visible = 0;
        for (int i = 0; i < 256; i += 4) {
            const int top = static_cast<unsigned char>(badges[i]) + 1;
            if (top <= y && y < top + 8) ++visible;
        }
        assert(visible <= 8);
    }
    tap(RackNES::PARAM_PLAYER1_SELECT);
    tap(RackNES::PARAM_PLAYER2_DOWN);
    assert(readSprites()[1] == 32);
    tap(RackNES::PARAM_PLAYER2_DOWN);
    tap(RackNES::PARAM_PLAYER2_A);
    assert(ram[0x490] == 0 && ram[0x491] == 2);
    tap(RackNES::PARAM_PLAYER1_START);
    assert(ram[screen] == 0 && ram[3] == 0);
    // Inspect the rendered map, including the short road hidden by the runner.
    auto readMap = [&]() {
        json_t* state = nes->emulator.dataToJson();
        std::string tiles;
        assert(NES::decode_memory(json_object_get(json_object_get(state, "picture_bus"),
                                                  "ram"), 2048, tiles));
        json_decref(state);
        return tiles.substr(0, 960);
    };
    const int barrier = 8 * 32 + 6;  // First tile between Sock Hop and Button Box
    assert(static_cast<unsigned char>(readMap()[barrier]) == 188);
    tap(RackNES::PARAM_PLAYER1_UP);
    auto hint = readMap();
    assert(ram[3] == 0 && hint.find("LOCKED / BUTTON BOX") != std::string::npos);
    assert(hint.find("Finish a den in 2 or 3") != std::string::npos);
    assert(hint.find("Hold Down on a star board") != std::string::npos);
    tap(RackNES::PARAM_PLAYER1_B);
    assert(readMap().find("Win to unlock") != std::string::npos);
    tap(RackNES::PARAM_PLAYER1_RIGHT);
    assert(ram[0] == 0 && ram[3] == 0);
    tap(RackNES::PARAM_PLAYER1_LEFT);
    assert(ram[3] == 0);
    tap(RackNES::PARAM_PLAYER1_DOWN);
    assert(ram[3] == 0);
    assert(readMap().find("Beat Sock Hop") != std::string::npos);
    // Resolve the first fork using its actual clear flag.
    ram[0x700] = 1;
    tap(RackNES::PARAM_PLAYER1_RIGHT);
    assert(ram[3] == 1);
    run(16000);
    tap(RackNES::PARAM_PLAYER1_DOWN);
    assert(ram[3] == 1);  // The press is still sealed.
    assert(readMap().find("Beat 2 or 3") != std::string::npos);
    tap(RackNES::PARAM_PLAYER1_LEFT);
    run(16000);
    assert(ram[3] == 0);
    // Clearing the fork alone leaves the den route shut. A district
    // rescue removes its barrier and adds the Up arrow to the caption.
    assert(static_cast<unsigned char>(readMap()[barrier]) == 188);
    ram[0x770] = 1;
    tap(RackNES::PARAM_PLAYER1_UP);
    run(16000);
    assert(ram[3] == 3 && static_cast<unsigned char>(readMap()[barrier]) != 188);
    tap(RackNES::PARAM_PLAYER1_DOWN);
    run(16000);
    assert(ram[3] == 0 && static_cast<unsigned char>(readMap()[26 * 32 + 13]) == 180);
    ram[0x770] = 0;
    // Walk to Tin Roof, queue a run and cancel before the marker lands.
    auto quickTap = [&](int button) {
        nes->params[button].setValue(1.f);
        run(1600);
        nes->params[button].setValue(0.f);
        run(1600);
    };
    quickTap(RackNES::PARAM_PLAYER1_RIGHT);
    quickTap(RackNES::PARAM_PLAYER1_A);
    assert(ram[0x66b] && ram[3] == 1);
    quickTap(RackNES::PARAM_PLAYER1_B);
    run(16000);
    assert(!ram[0x66b] && ram[0] == 0 && ram[3] == 1);
    quickTap(RackNES::PARAM_PLAYER1_LEFT);
    quickTap(RackNES::PARAM_PLAYER1_A);
    assert(ram[0x66b] && ram[3] == 0);
    ram[0x700] = 0;
    run(14400);
    assert(!ram[0x66b]);
    assert(ram[0] == 1 && ram[cue] == 16 && ram[0x65a] == 1);
    tap(RackNES::PARAM_PLAYER2_A);
    assert(ram[0x625] == 1);
    // Stationary cookie quadrants previously consumed the entire
    // scanline budget at the start of Sock Hop.
    for (int i = 0x200; i < 0x300; i += 4) {
        if (ram[i] < 240) assert(ram[i + 1] < 218 || ram[i + 1] > 221);
    }
    // Place both players at Sock Hop's first star, with the other
    // two already found. The shared pickup grants exactly one life.
    const int notes = 0x790, lives = 5, cam = 0x36;
    ram[notes] = 6;
    ram[cam] = 7;
    for (int offset : {0, 0x80}) {
        ram[0x2e + offset] = 112;
        ram[0x2f + offset] = 144;
        ram[0x31 + offset] = 0;
    }
    const int before = ram[lives];
    run(6400);
    assert(ram[notes] == 7 && ram[lives] == before + 1);
    // Line up two runners, their tails, the first walker and the
    // burger. Inspect the PPU's DMA result, since the CPU may already
    // be composing a different frame in page two.
    ram[cam] = 14;
    for (int offset : {0, 0x80}) {
        ram[0x2e + offset] = offset ? 24 : 56;
        ram[0x2f + offset] = 192;
        ram[0x31 + offset] = 0;
        ram[0x39 + offset] = 0;
    }
    run(4800);
    json_t* state = nes->emulator.dataToJson();
    std::string sprites;
    assert(NES::decode_memory(json_object_get(json_object_get(state, "ppu"),
                                              "sprite_memory"), 256, sprites));
    json_decref(state);
    assert(sprites.size() == 256);
    int lines[240] = {};
    // Crumbs and Lint share a page. Each slot ends in two optional
    // tail tiles that must never count towards the six mandatory tiles.
    int crumbs = 0, lint = 0;
    for (int i = 0; i < 256; i += 4) {
        const int top = static_cast<unsigned char>(sprites[i]) + 1;
        const int tile = static_cast<unsigned char>(sprites[i + 1]);
        if (top < 240 && tile >= 68 && tile < 90) ++crumbs;
        if (top < 240 && tile >= 96 && tile < 118) ++lint;
        for (int y = top; y < top + 8 && y < 240; ++y) ++lines[y];
    }
    assert(crumbs == 6 && lint == 6);
    assert(*std::max_element(lines + 180, lines + 220) == 8);
    assert(*std::max_element(lines, lines + 240) <= 8);
    // The mid-course pennant moves up and turns red as P2 crosses.
    auto checkPennant = [&](int y, int palette) {
        const auto oam = readSprites();
        int found = 0;
        for (int i = 0; i < 256; i += 4) {
            if (static_cast<unsigned char>(oam[i]) >= 239 || oam[i + 1] != 35) continue;
            assert(static_cast<unsigned char>(oam[i]) == y && oam[i + 2] == palette);
            ++found;
        }
        assert(found == 1);
    };
    ram[cam] = 55;
    ram[0x37] = 0;
    for (int offset : {0, 0x80}) {
        ram[0x2e + offset] = offset ? 112 : 80;
        ram[0x30 + offset] = 0;
        ram[0x38 + offset] = 1;
    }
    run(4800);
    assert(ram[9] == 0);
    checkPennant(174, 0);
    ram[0x2e + 0x80] = 144;
    run(4800);
    assert(ram[9] == 1);
    checkPennant(149, 1);
    // Both players crossing the high target on the same frame must
    // award one five-cookie prize and publish just one clear.
    ram[0x71] = 1;
    ram[cam] = 39;
    for (int offset : {0, 0x80}) {
        ram[0x2e + offset] = 112;
        ram[0x2f + offset] = 80;
    }
    ram[7] = 0;
    run(6400);
    assert(ram[0] == 4 && ram[7] == 5 && ram[0x639] == 1);
    // Both powered runners slide down the pole with their own
    // six-tile bodies. A single tally and star replace the dance.
    auto checkSlide = [&]() {
        const auto oam = readSprites();
        int bodies[2] = {};
        int cookies = 0, stars = 0;
        for (int i = 0; i < 256; i += 4) {
            if (static_cast<unsigned char>(oam[i]) >= 239) continue;
            const int tile = static_cast<unsigned char>(oam[i + 1]);
            if (tile == 136) ++cookies;
            if (tile == 34) ++stars;
            for (int player = 0; player < 2; ++player) {
                const int part = tile - (player ? 96 : 68);
                if (part >= 0 && part < 4) bodies[player] |= 1 << (part % 2);
                if (part >= 6 && part < 10) bodies[player] |= 1 << (part - 4);
            }
        }
        assert(cookies == 1 && stars == 1);
        assert(bodies[0] == 63 && bodies[1] == 63);
    };
    checkSlide();
    assert(ram[0x2f] > 80 && ram[0x2f] < 192);
    run(24000);
    checkSlide();
    assert(ram[0x2f] == 192 && ram[0xaf] == 192);
    run(28000);
    assert(ram[0] == 0 && ram[3] == 1 && ram[0x639] == 1);

    // Enter the real end-of-course transition twice. The second win
    // revisits the cleared ship after the last missing flag is raised.
    const int district = 0x48f, flags = 0x780, win = 0x63a, timer = 17;
    ram[district] = 7;
    ram[3] = 97;
    std::fill(ram + flags, ram + flags + 7, 1);
    for (int ending = 0; ending < 2; ++ending) {
        ram[flags + 7] = ending;
        ram[0] = 4;
        ram[timer] = 1;
        run(12000);
        assert(!ram[0] && ram[win] == ending + 1 && ram[screen] == 11 + ending);
        assert(ram[storyPage] == 6 && readMap().find("HOOTERMATIC 3000") != std::string::npos);
        tap(RackNES::PARAM_PLAYER1_A);
        assert(ram[storyPage] == 7 && readMap().find("HOME BEFORE BREAKFAST") != std::string::npos);
        if (ending) {
            tap(RackNES::PARAM_PLAYER1_A);
            assert(ram[storyPage] == 8 && readMap().find("FEAST") != std::string::npos);
            tap(RackNES::PARAM_PLAYER1_A);
            assert(ram[storyPage] == 9 && readMap().find("SOCK FIRST") != std::string::npos);
        }
        tap(RackNES::PARAM_PLAYER1_A);
        assert(!ram[storyPage] && ram[screen] == 11 + ending);
        tap(RackNES::PARAM_PLAYER1_START);
        assert(ram[screen] == 7 && ram[win] == ending + 1);
    }

    // From Searchlights, False Dawn requires the first seven district
    // flags. The eighth unlocks the feast and cannot substitute for one.
    ram[3] = 87;
    run(48000);
    ram[flags + 6] = 0;
    tap(RackNES::PARAM_PLAYER1_RIGHT);
    assert(ram[3] == 87 && readMap().find("Raise the first 7 flags") != std::string::npos);
    ram[flags + 6] = 1;
    ram[flags + 7] = 0;
    tap(RackNES::PARAM_PLAYER1_RIGHT);
    assert(ram[3] == 98);

    // Seed the ship checkpoint at each phase, then retry via the pause
    // menu. The escape must not resurrect the owl or pay out early.
    const int shipPhase = 0x4aa, goldPad = 0x4af, clears = ram[0x639];
    ram[2] = 0;
    ram[5] = 8;
    for (int phase = 1; phase <= 3; ++phase) {
        ram[3] = 97;
        ram[9] = 7;
        ram[shipPhase] = phase;
        ram[0] = 3;
        ram[timer] = 1;
        run(16000);
        assert(ram[0] == 1 && ram[0x71] == 7 && ram[shipPhase] == phase);
        tap(RackNES::PARAM_PLAYER1_START);
        assert(ram[0] == 2);
        tap(RackNES::PARAM_PLAYER1_A);
        run(6400);
        assert(ram[0] == 1 && ram[0x71] == 7 && ram[shipPhase] == phase);
        assert(ram[101] == (phase == 1 ? 3 : phase == 2 ? 2 : 0));
        assert(ram[goldPad] == (phase == 1) && ram[0x38] == 1);
        assert(ram[5] == 8 - phase && ram[0x639] == clears && ram[win] == 2);
    }
}

/// Skip only the title wait. Drive the demo and interruption through Rack
/// to verify that simulated button edges cannot leak into a new co-op run.
static void check_trash_dash_title() {
    std::unique_ptr<RackNES> nes(new RackNES);
    load_rom(*nes, "../demos/trash-dash/TrashDash.nes");
    assert(nes->emulator.has_game());
    Module::ProcessArgs args = {};
    args.sampleRate = 48000;
    args.sampleTime = 1.f / args.sampleRate;
    auto run = [&](int samples) {
        while (samples-- > 0) {
            nes->process(args);
            ++args.frame;
        }
    };
    run(24000);
    auto* ram = nes->emulator.get_memory_buffer();
    const int mode = 0, duo = 2, lives = 5, cookies = 7, flag = 9;
    const int x = 46, camera = 54, shield = 56, partner = 128;
    const int idleLo = 0x480, idleHi = 0x481, demo = 0x482;
    // Visit both ends of the soundtrack. The last track uses the last
    // course's map bank, so returning to the demo must restore bank zero.
    const int jukebox = 0x48b, track = 0x48c, cue = 0x487, page = 23;
    auto tap = [&](int button) {
        nes->params[button].setValue(1.f);
        run(4800);
        nes->params[button].setValue(0.f);
        run(3200);
    };
    tap(RackNES::PARAM_PLAYER1_B);
    assert(ram[jukebox] && !ram[track] && ram[cue] == 8);
    tap(RackNES::PARAM_PLAYER1_RIGHT);
    assert(ram[track] == 1 && !ram[cue] && ram[page] == 0xa8);
    tap(RackNES::PARAM_PLAYER1_LEFT);
    tap(RackNES::PARAM_PLAYER1_LEFT);
    assert(ram[track] == 44 && ram[cue] == 8 && ram[page] == 0x94);
    tap(RackNES::PARAM_PLAYER1_B);
    assert(!ram[jukebox] && !ram[mode] && !ram[demo]);
    auto almostIdle = [&]() {
        assert(!ram[mode] && !ram[demo]);
        ram[idleLo] = 254;
        ram[idleHi] = 1;
    };
    almostIdle();
    run(16000);
    assert(ram[demo] && ram[mode] == 1 && ram[x] > 40);
    nes->params[RackNES::PARAM_PLAYER1_SELECT].setValue(1.f);
    run(6400);
    nes->params[RackNES::PARAM_PLAYER1_SELECT].setValue(0.f);
    run(3200);
    assert(ram[duo] == 1);
    almostIdle();
    run(56000);
    assert(ram[demo] && ram[camera] && ram[shield] && ram[x + partner] > 16);
    nes->params[RackNES::PARAM_PLAYER1_A].setValue(1.f);
    // Sample the fresh room before switchHero swaps the two X registers.
    const auto deadline = args.frame + 8000;
    while (ram[mode] == 1 && args.frame < deadline) run(1);
    assert(!ram[demo] && ram[mode] == 0);
    while (ram[mode] != 1 && args.frame < deadline) run(1);
    assert(!ram[demo] && ram[mode] == 1 && ram[duo] == 1);
    assert(ram[lives] == 4 && !ram[cookies] && !ram[flag] && !ram[camera]);
    assert(ram[x] == 40 && ram[x + partner] == 16);
    assert(!ram[shield] && !ram[shield + partner]);
}

/// Enter each exit and verify the chapter cards and second fight in 8-4.
/// The full controller replays cover the route to each gate and the fights.
static void check_trash_dash_campaign() {
    std::unique_ptr<RackNES> nes(new RackNES);
    load_rom(*nes, "../demos/trash-dash/TrashDash.nes");
    Module::ProcessArgs args = {};
    args.sampleRate = 48000;
    args.sampleTime = 1.f / args.sampleRate;
    auto run = [&](int samples) {
        while (samples-- > 0) {
            nes->process(args);
            ++args.frame;
        }
    };
    run(24000);
    nes->params[RackNES::PARAM_PLAYER1_START].setValue(1.f);
    run(6400);
    nes->params[RackNES::PARAM_PLAYER1_START].setValue(0.f);
    auto* ram = nes->emulator.get_memory_buffer();
    const int mode = 0, stage = 3, flag = 9, timer = 17, camera = 54;
    const int hp = 101, kind = 105, section = 113, course = 114, realm = 115;
    const int bosses = 0x637, win = 0x63a;
    const int lives = 5, cookies = 7, dens = 120, worldDens = 0x66a;
    auto tap = [&](int button) {
        nes->params[button].setValue(1.f);
        run(3200);
        nes->params[button].setValue(0.f);
        run(3200);
    };
    const int story = 0x66b, scene = 0x66c, throne = 10;
    const int x = 46, y = 47, vy = 49, ground = 52, shield = 56, bossX = 99, bossY = 100;
    run(240000);  // Longer than the former 210-frame page timeout.
    assert(ram[mode] == 7 && ram[story] && ram[scene] == 0 && !ram[0x65b]);
    nes->params[RackNES::PARAM_PLAYER1_A].setValue(1.f);
    run(240000);
    nes->params[RackNES::PARAM_PLAYER1_A].setValue(0.f);
    run(3200);
    assert(ram[mode] == 7 && ram[scene] == 1);
    tap(RackNES::PARAM_PLAYER1_A);
    assert(ram[mode] == 7 && ram[scene] == 2);
    tap(RackNES::PARAM_PLAYER1_START);
    for (int i = 0; i < 32; ++i) {
        assert(ram[mode] == 1 && ram[stage] == i && !ram[flag] && !ram[win]);
        assert(ram[realm] == i / 4 && ram[course] == i % 4 && ram[0x65a] == i + 1);
        if (i == 27) ram[dens] = 18;
        if (i == 28) {
            // Lose the last life at the 8-3 flag after two more dens.
            assert(ram[worldDens] == 18);
            ram[stage] = 30;
            ram[flag] = ram[lives] = ram[timer] = 1;
            ram[cookies] = 7;
            ram[dens] = 20;
            ram[mode] = 3;
            run(3200);
            assert(ram[mode] == 5 && !ram[lives] && ram[0x63b] == 1);
            tap(RackNES::PARAM_PLAYER2_A);
            assert(ram[mode] == 5);
            tap(RackNES::PARAM_PLAYER1_A);
            assert(ram[mode] == 1 && ram[stage] == 28 && !ram[section] && !ram[flag]);
            assert(ram[dens] == 18 && ram[lives] == 4 && !ram[cookies]);
        }
        // Move the camera to the final column of the second stretch.
        ram[section] = 1;
        ram[camera] = 63;
        run(6400);
        assert(ram[bosses] == (i + 1) / 4);
        if (i % 4 == 3) {
            assert(ram[mode] == 1 && ram[section] == 7 && ram[flag] == 7);
            assert(ram[kind] == i / 4 && ram[hp]);
            if (i == 31) {
                // Land the last hit on the boar before its spikes open.
                ram[hp] = 1;
                ram[x] = ram[bossX];
                ram[y] = ram[bossY] - 12;
                ram[vy] = ram[ground] = 0;
                run(8000);
                assert(ram[mode] == 1 && ram[throne] && ram[kind] == 1);
                assert(ram[hp] == 4 && ram[bosses] == 9 && !ram[win]);
                ram[hp] = ram[timer] = 1;
                ram[mode] = 3;
                run(8000);
                assert(ram[mode] == 1 && ram[throne] && ram[kind] == 1);
                assert(ram[hp] == 4 && ram[bosses] == 10 && !ram[win]);
            }
            ram[mode] = 4;
        }
        assert(ram[mode] == 4 && !ram[win]);
        ram[timer] = 1;
        run(6400);
        if (i % 4 == 3 && i < 31) {
            assert(ram[mode] == 7 && ram[scene] == 3 + i / 4);
            assert(!ram[0x65b] && !ram[win]);
            const int form = ram[shield];
            tap(RackNES::PARAM_PLAYER1_START);
            assert(ram[shield] == form);
        }
    }
    assert(ram[mode] == 6 && ram[stage] == 31 && ram[win] == 1);
    assert(ram[scene] == 12);
    run(96000);
    assert(ram[scene] == 12);
    tap(RackNES::PARAM_PLAYER1_A);
    assert(ram[scene] == 13);
    run(96000);
    assert(ram[scene] == 13);
    tap(RackNES::PARAM_PLAYER1_A);
    assert(ram[scene] == 10);
    tap(RackNES::PARAM_PLAYER1_A);
    assert(ram[mode] == 6 && ram[stage] == 31 && ram[win] == 1);
    tap(RackNES::PARAM_PLAYER1_START);
    assert(!ram[mode] && !ram[stage]);
    ram[0x60a] = 32;
    ram[0x609] = 1;
    run(8000);
    assert(ram[mode] == 1 && ram[stage] == 31 && !ram[throne] && !ram[story]);
    ram[dens] = 32;
    ram[mode] = 4;
    ram[timer] = 1;
    run(8000);
    tap(RackNES::PARAM_PLAYER1_START);
    assert(ram[mode] == 6 && ram[scene] == 11 && ram[win] == 2);
}

/// Probe both ends of Clover Run's first overhead board at column 38.
/// In each case the player starts directly below the board, rising.
static void check_trash_dash_jumps() {
    std::unique_ptr<RackNES> nes(new RackNES);
    load_rom(*nes, "../demos/trash-dash/TrashDash.nes");
    assert(nes->emulator.has_game());
    Module::ProcessArgs args = {};
    args.sampleRate = 48000;
    args.sampleTime = 1.f / args.sampleRate;
    auto run = [&](int samples) {
        while (samples-- > 0) {
            nes->process(args);
            ++args.frame;
        }
    };
    run(24000);
    nes->params[RackNES::PARAM_PLAYER1_A].setValue(1.f);
    run(6400);
    nes->params[RackNES::PARAM_PLAYER1_A].setValue(0.f);
    run(4000);
    auto* ram = nes->emulator.get_memory_buffer();
    const int x = 46, y = 47, vy = 49, fractionY = 51, ground = 52, camera = 54;
    assert(ram[0] == 1 && ram[x] == 40);
    for (int side : {-1, 1}) {
        ram[camera] = side < 0 ? 32 : 36;
        const int clearX = side < 0 ? 82 : 94;
        for (int clip = 1; clip <= 4; ++clip) {
            ram[x] = clearX - side * clip;
            ram[y] = 160;
            ram[vy] = 256 - 60;
            ram[fractionY] = ram[ground] = 0;
            run(1600);
            if (clip <= 3) assert(ram[x] == clearX && ram[y] < 160);
            else assert(ram[x] == clearX - side * clip && ram[y] == 160);
        }
    }

    // P2 alone jumps into the eight-sprite HUD. Inspect shadow OAM
    // for the first counter before, during and after the jump.
    const int duo = 2, partner = 0x80;
    auto firstTile = [&]() {
        // A fixed sample count can end during the shadow OAM clear.
        for (int i = 0; i < 800 && ram[0x200] == 255; ++i) run(1);
        return ram[0x201];
    };
    ram[duo] = 1;
    ram[camera] = 0;
    ram[x] = 40;
    ram[x + partner] = 80;
    ram[y] = ram[y + partner] = 192;
    ram[vy] = ram[vy + partner] = 0;
    run(3200);
    assert(firstTile() == 214 && ram[0x200] == 10);
    ram[y + partner] = 25;
    ram[ground + partner] = 0;
    run(2400);
    assert(firstTile() == 96 && ram[y + partner] < 36);
    ram[y + partner] = 192;
    run(3200);
    assert(firstTile() == 214 && ram[0x200] == 10);
}

/// Swim through the real room loader and recover a partner in open water.
static void check_trash_dash_swimming() {
    std::unique_ptr<RackNES> nes(new RackNES);
    load_rom(*nes, "../demos/trash-dash/TrashDash.nes");
    assert(nes->emulator.has_game());
    Module::ProcessArgs args = {};
    args.sampleRate = 48000;
    args.sampleTime = 1.f / args.sampleRate;
    auto* ram = nes->emulator.get_memory_buffer();
    const int mode = 0, player = 1, duo = 2, stage = 3, timer = 17;
    const int y = 47, ground = 52, waiting = 116, partner = 128;
    auto run = [&](int samples) {
        // The two private register sets trade places during P2 movement.
        while (samples-- > 0 || ram[player]) {
            assert(args.frame < 160000);
            nes->process(args);
            ++args.frame;
        }
    };
    run(24000);
    ram[duo] = 1;
    ram[stage] = 4;  // Moon Pines leads into Bubble Reef.
    ram[mode] = 4;
    ram[timer] = 1;
    run(8000);
    assert(ram[stage] == 5 && ram[mode] == 1);
    nes->params[RackNES::PARAM_PLAYER1_A].setValue(1.f);
    run(40000);
    assert(ram[y] < 96 && !ram[ground] && ram[y + partner] == 192);
    ram[waiting + partner] = 2;
    run(6400);
    assert(!ram[waiting + partner] && ram[y + partner] < 96);
    nes->params[RackNES::PARAM_PLAYER1_A].setValue(0.f);
    run(56000);
    assert(ram[y] > 128 && ram[y + partner] > 128);
}

/// Trigger the owl checkpoint, bait its quill and leave P2 in the marked lane.
static void check_trash_dash_quill() {
    std::unique_ptr<RackNES> nes(new RackNES);
    load_rom(*nes, "../demos/trash-dash/TrashDash.nes");
    assert(nes->emulator.has_game());
    Module::ProcessArgs args = {};
    args.sampleRate = 48000;
    args.sampleTime = 1.f / args.sampleRate;
    const auto run = [&]() {
        assert(args.frame < 128000);
        nes->process(args);
        ++args.frame;
    };
    while (args.frame < 24000) run();
    auto* ram = nes->emulator.get_memory_buffer();
    const int mode = 0, duo = 2, stage = 3, checkpoint = 9, timer = 17;
    const int x = 46, shield = 56, partner = 128, tick = 102, kind = 105;
    const int phase = 124, target = 125, tile = 127;
    ram[duo] = 1;
    ram[stage] = 7;  // Frost Hall
    ram[checkpoint] = 7;
    ram[mode] = 3;  // Retry
    ram[timer] = 1;
    while (ram[mode] != 1 || ram[tick] < 4) run();
    assert(ram[kind] == 1 && ram[phase] == 3);
    ram[phase] = 2;
    const auto waitForTurn = [&](int turn) {
        while (ram[tick] < turn) run();
        // bossStep increments the tick before updating the projectile and
        // exchanging both sets of player registers for collision checks.
        for (int sample = 0; sample < 300; ++sample) run();
    };
    waitForTurn(31);
    assert(ram[tile] == 30 && ram[target] == ram[x] + 4);
    ram[x + partner] = ram[x];
    ram[x] = 8;
    waitForTurn(60);
    assert(ram[tile] == 25 && ram[target] == ram[x + partner] + 4);
    assert(ram[shield] && ram[shield + partner]);
    waitForTurn(97);
    assert(!ram[tile] && ram[shield] && !ram[shield + partner]);
}

/// Exercise the shared course clock and dive at the start of a real course.
/// Force a fractional carry at Bolt's full speed, where signed eight-bit
/// addition used to send the runner backwards even on flat ground.
static void check_dash_sprint(bool sequel) {
    std::unique_ptr<RackNES> nes(new RackNES);
    load_rom(*nes, sequel ? "../demos/trash-dash-3/TrashDash3.nes"
                          : "../demos/trash-dash/TrashDash.nes");
    auto* ram = nes->emulator.get_memory_buffer();
    const int mode = 0, timer = 17, x = 46, y = 47, vx = 48, frac = 50;
    const int ground = 52, dash = 0x5e, clock = 0x660;
    Module::ProcessArgs args = {};
    args.sampleRate = 48000;
    args.sampleTime = 1.f / args.sampleRate;
    auto run = [&](int samples) {
        while (samples-- > 0) {
            nes->process(args);
            ++args.frame;
        }
    };
    auto tapStart = [&]() {
        nes->params[RackNES::PARAM_PLAYER1_START].setValue(1.f);
        run(2400);
        nes->params[RackNES::PARAM_PLAYER1_START].setValue(0.f);
        run(8000);
    };
    // Some consoles power up with the jukebox flag set.
    ram[0x48b] = 255;
    run(24000);
    assert(!ram[0x48b]);
    tapStart();
    if (sequel) assert(ram[0x66a] == 1);
    else assert(ram[mode] == 7);
    tapStart();  // Skip the illustrated introduction in either game.
    if (sequel) {
        ram[0x60a] = 1;
        tapStart();
        ram[0x490] = 3;
        ram[vx] = 104;
        ram[frac] = 25;
        nes->params[RackNES::PARAM_PLAYER1_RIGHT].setValue(1.f);
        nes->params[RackNES::PARAM_PLAYER1_B].setValue(1.f);
        run(2400);
        assert(ram[x] >= 47 && ram[vx] == 104);
        nes->params[RackNES::PARAM_PLAYER1_RIGHT].setValue(0.f);
        nes->params[RackNES::PARAM_PLAYER1_B].setValue(0.f);
        run(1600);
    }
    assert(ram[mode] == 1);
    ram[x] = 32;
    ram[y] = 176;
    ram[vx] = ram[ground] = 0;
    ram[0x38] = 1;  // Down+B must also work in burger form.
    ram[clock + 2] = ram[clock + 4] = 5;
    ram[clock + 3] = ram[clock + 5] = 9;
    nes->params[RackNES::PARAM_PLAYER1_DOWN].setValue(1.f);
    nes->params[RackNES::PARAM_PLAYER1_B].setValue(1.f);
    run(1600);
    assert(ram[dash] && ram[0x626] == 1);
    assert(ram[x] >= 39 && ram[y] > 176 && ram[y] < 192);
    assert(ram[clock + 1] == 1 && !ram[clock + 2] && !ram[clock + 3]);
    nes->params[RackNES::PARAM_PLAYER1_DOWN].setValue(0.f);
    nes->params[RackNES::PARAM_PLAYER1_B].setValue(0.f);
    nes->params[RackNES::PARAM_PLAYER1_A].setValue(1.f);
    run(5600);
    assert(!ram[dash] && ram[0x624] == 1 && ram[y] < 192);
    nes->params[RackNES::PARAM_PLAYER1_A].setValue(0.f);
    tapStart();
    assert(ram[mode] == 2);
    const int paused = ram[clock + 5];
    // Inspect the actual pause rows after DMA. Each action uses the full
    // scanline budget. Muting must change just the sound action.
    auto displaySprites = [&]() {
        json_t* state = nes->emulator.dataToJson();
        std::string sprites;
        assert(NES::decode_memory(json_object_get(json_object_get(state, "ppu"),
                                                  "sprite_memory"), 256, sprites));
        json_decref(state);
        return sprites;
    };
    auto pauseActions = [&]() {
        const auto sprites = displaySprites();
        std::string actions;
        for (int row : {88, 100, 112, 124}) {
            int count = 0;
            for (int i = 0; i < 256; i += 4) {
                if (sprites[i] != row) continue;
                assert(static_cast<unsigned char>(sprites[i + 3]) == 96 + count * 8);
                actions += sprites[i + 1];
                ++count;
            }
            assert(count == 8);
        }
        return actions;
    };
    const auto playing = pauseActions();
    nes->params[RackNES::PARAM_PLAYER1_B].setValue(1.f);
    run(3200);
    nes->params[RackNES::PARAM_PLAYER1_B].setValue(0.f);
    run(3200);
    const auto muted = pauseActions();
    assert(playing.substr(0, 8) == muted.substr(0, 8));
    assert(playing.substr(8, 8) != muted.substr(8, 8));
    assert(playing.substr(16) == muted.substr(16));
    assert(ram[clock + 5] == paused);
    // The game-over panel is seven complete rows, including the Start key.
    ram[mode] = 5;
    run(4000);
    const auto over = displaySprites();
    for (int i = 0; i < 56; ++i) {
        assert(over[4 * i] == 78 + 8 * (i / 8));
        assert(static_cast<unsigned char>(over[4 * i + 1]) == 128 + i);
    }
    ram[mode] = 4;
    ram[timer] = 24;
    nes->params[RackNES::PARAM_PLAYER1_SELECT].setValue(1.f);
    run(4000);
    assert(ram[timer] == 24 && ram[clock + 5] == paused);
    const auto result = displaySprites();
    for (int i = 0; i < 8; ++i) {
        const int tile = (i == 2 || i == 5) ? 188 : 192 + 2 * ram[clock + i - i / 3];
        assert(static_cast<unsigned char>(result[4 * (16 + 2 * i) + 1]) == tile);
    }
    if (sequel) {
        // One teammate clears high while the other stands halfway up.
        // The panel must leave both sets of body sprites visible.
        ram[2] = 1;
        ram[y] = 45;
        ram[y + 128] = 139;
        run(4000);
        assert(static_cast<unsigned char>(displaySprites()[0]) == 168);
        // The co-op drawing pass can swap the player registers between samples.
        ram[y] = 45;
        ram[y + 128] = 192;
        run(4000);
        assert(displaySprites()[0] == 88);
        ram[y + 128] = 192;
        ram[y] = 192;
        run(4000);
        assert(displaySprites()[0] == 8);
        ram[2] = 0;
    }
    nes->params[RackNES::PARAM_PLAYER1_SELECT].setValue(0.f);
    tapStart();
    assert(ram[3] == 1 && ram[mode] == (sequel ? 0 : 1));
    if (!sequel) assert(!ram[clock + 1]);
}

/// Place the runner at packed course objects, then use the normal controller
/// and collision paths. Both games share the player and CV register layout.
static void check_dash_pickups(bool sequel) {
    std::unique_ptr<RackNES> nes(new RackNES);
    load_rom(*nes, sequel ? "../demos/trash-dash-3/TrashDash3.nes"
                          : "../demos/trash-dash/TrashDash.nes");
    assert(nes->emulator.has_game());
    Module::ProcessArgs args = {};
    args.sampleRate = 48000;
    args.sampleTime = 1.f / args.sampleRate;
    auto* ram = nes->emulator.get_memory_buffer();
    const int x = 46, y = 47, vx = 48, vy = 49, ground = 52, cam = 54, form = 56;
    auto run = [&](int samples) {
        while (samples-- > 0) {
            nes->process(args);
            ++args.frame;
        }
    };
    auto hold = [&](int button, int samples) {
        nes->params[button].setValue(1.f);
        run(samples);
        nes->params[button].setValue(0.f);
    };
    auto place = [&](int column, int height) {
        ram[cam] = column - 6;
        ram[x] = 96;
        ram[y] = height;
        ram[vx] = ram[vy] = ram[ground] = 0;
    };
    run(24000);
    hold(RackNES::PARAM_PLAYER1_A, 4000);
    run(12000);
    if (sequel) {
        ram[0x60a] = 1;  // Sock Hop
        hold(RackNES::PARAM_PLAYER1_START, 4000);
        run(16000);
    }
    assert(ram[0] == 1 && ram[3] == 0);
    place(sequel ? 28 : 8, 192);
    run(3200);
    assert(ram[form] == 1 && ram[0x62e] == 1 && ram[0x654] == 1);
    const int onBoard = 0x666, tipTime = 0x667, tipItem = 0x668, hudPage = 0x669;
    if (sequel) {
        assert(ram[tipItem] == 1 && ram[tipTime] && ram[hudPage] == 95);
        // Holding the clock over the pickup must not defer an old tip.
        hold(RackNES::PARAM_PLAYER1_SELECT, 104000);
        run(2400);
        assert(!ram[tipTime] && ram[hudPage] == 32);
        // Carry the Sock Hop burger into Tin Roof, which now offers
        // just the magnet and sock. The early burger is gone.
        ram[0x71] = 1;
        place(46, 80);
        run(80000);
        assert(ram[0] == 0 && ram[3] == 1);
        hold(RackNES::PARAM_PLAYER1_A, 4000);
        run(16000);
        assert(ram[0] == 1 && ram[form] == 1 && !ram[tipTime]);
        place(7, 192);
        run(3200);
        assert(ram[0x62e] == 1 && !ram[tipTime]);
    }
    place(sequel ? 12 : 38, 118);
    hold(RackNES::PARAM_PLAYER1_DOWN, 4000);
    assert(ram[0x63e] == 1 && ram[y] > 128);
    run(3200);
    if (sequel) {
        place(22, 96);
        run(1600);
        assert(!ram[onBoard] && ram[hudPage] == 32);
        place(22, 128);
        run(6400);
        assert(ram[onBoard] && ram[hudPage] == 95 && !ram[0x636]);
        // The first three letters in the compact HUD spell DEN.
        assert(ram[0x201] == 143 && ram[0x205] == 144 && ram[0x209] == 153);
        place(36, 160);
        run(3200);
        assert(ram[form] == 5 && ram[0x644] == 1);
        assert(!ram[onBoard] && ram[tipItem] == 5 && ram[tipTime] && ram[hudPage] == 95);
        assert(ram[0x62b] >= 1 && !ram[0x657]);  // Nearby cookie, no Trash Mode
        place(45, 128);  // Ceiling below the high boards at row seven
        hold(RackNES::PARAM_PLAYER1_UP, 6400);
        assert(ram[y] == 128 && !ram[vy] && !ram[ground]);
        run(4000);
        assert(ram[y] > 128);
        place(70, 192);
        run(3200);
        assert(ram[form] == 4 && ram[0x643] == 1);
        assert(ram[tipItem] == 4 && ram[tipTime] && ram[hudPage] == 95);
        place(42, 106);
        ram[x] += 2;  // Press the right shoulder into the board at column 43.
        ram[vy] = 64;
        nes->params[RackNES::PARAM_PLAYER1_RIGHT].setValue(1.f);
        run(2400);
        assert(ram[y] < 114 && ram[vy] < 32);
        hold(RackNES::PARAM_PLAYER1_A, 2400);
        assert(ram[vx] >= 128 && ram[vy] >= 128 && ram[0x624] == 1);
        nes->params[RackNES::PARAM_PLAYER1_RIGHT].setValue(0.f);
        place(22, 128);
        run(6400);
        assert(ram[onBoard] && ram[tipTime] && ram[0x201] == 143);
        hold(RackNES::PARAM_PLAYER1_DOWN, 4800);
        run(8000);
        assert(ram[0x71] == 6 && ram[0x636] == 1 && !ram[onBoard] && !ram[tipTime]);
    } else {
        assert(ram[tipItem] == 1 && ram[tipTime] >= 225 && ram[hudPage] == 126);
        // Holding the clock or standing on a den board saves the remaining hint.
        const int remaining = ram[tipTime];
        hold(RackNES::PARAM_PLAYER1_SELECT, 16000);
        assert(ram[tipTime] >= remaining - 1 && ram[hudPage] == 32);
        place(39, 128);
        run(6400);
        assert(ram[onBoard] && ram[tipTime] >= remaining - 2 && ram[hudPage] == 7);
        const int hidden = ram[tipTime];
        run(6400);
        assert(ram[tipTime] == hidden && !ram[0x636]);
        // Wait for the final lower tile after the original game clears OAM.
        for (int i = 0; i < 800 && ram[0x23d] != 155; ++i) run(1);
        for (int i = 0; i < 16; ++i) assert(ram[0x201 + i * 4] == 140 + i);
        // Two belly flops in the same frame must queue both nametable
        // addresses. Clover Run columns 40 and 41 share row nine.
        ram[2] = 1;
        place(40, 126);
        for (int offset : {0, 128}) {
            ram[x + offset] = offset ? 112 : 96;
            ram[y + offset] = 126;
            ram[vy + offset] = 112;
            ram[ground + offset] = 0;
            ram[form + offset] = 1;
        }
        run(3200);
        assert(ram[0x63e] == 3 && ram[0x328] == 2 && ram[0x329] == 2);
        assert(ram[0x448] == 0x22 && ram[0x449] == 0x22);
        assert(ram[0x44a] == 0x50 && ram[0x44b] == 0x52);
        ram[2] = 0;
        place(71, 176);
        run(3200);
        assert(ram[form] == 3 && ram[0x642] == 1);
        assert(!ram[onBoard] && ram[tipItem] == 3 && ram[tipTime] && ram[hudPage] == 127);
        place(70, 96);
        hold(RackNES::PARAM_PLAYER1_A, 3200);
        assert(ram[0x5c] && ram[vy] >= 128 && ram[0x624] == 1);
        ram[vy] = 90;
        hold(RackNES::PARAM_PLAYER1_A, 3200);
        assert(ram[vy] <= 27 && ram[0x624] == 1);

        // Carry Feather into Quartz Mine. Trash is temporary.
        ram[0] = 4;
        ram[17] = 1;
        run(16000);
        assert(ram[0] == 1 && ram[3] == 1 && !ram[tipTime]);
        place(104, 112);
        run(3200);
        assert(ram[0x62f] == 1 && ram[0x657] && ram[form] == 3);
        assert(ram[tipItem] == 6 && !ram[tipTime] && ram[hudPage] == 7);
        // The seconds digit appears immediately beside the bag and star.
        for (int i = 0; i < 800 && ram[0x23d] != 201; ++i) run(1);
        assert(ram[0x239] == 200 && ram[0x23d] == 201);
        ram[0x5b] = 2;
        run(3200);
        assert(!ram[0x657] && ram[form] == 3 && ram[hudPage] == 32);

        place(85, 192);
        run(3200);
        assert(ram[form] == 2 && ram[0x641] == 1);
        assert(ram[tipItem] == 2 && ram[tipTime] && ram[hudPage] == 126);
        place(8, 192);
        run(3200);
        hold(RackNES::PARAM_PLAYER1_B, 2400);
        assert(ram[0x63d] == 1 && ram[0x54]);
        const int bubble = ram[0x56];
        run(4000);
        assert(ram[0x54] && ram[0x56] < bubble);
        // A side contact strips Soda first. Let the same walker hit
        // again after the immunity window to test the second tier.
        ram[0x54] = 0;
        place(56, 176);
        run(3200);
        assert(ram[form] == 1 && ram[0x630] == 1);
        ram[0x39] = 0;
        run(3200);
        assert(!ram[form] && ram[0x630] == 2);
        place(35, 128);
        run(6400);
        // The den cue still works after damage cancels the soda controls.
        assert(ram[onBoard] && !ram[tipTime] && ram[hudPage] == 7);
        hold(RackNES::PARAM_PLAYER1_DOWN, 4800);
        run(8000);
        assert(ram[0x71] == 6 && ram[0x636] == 1 && !ram[onBoard] && !ram[tipTime]);
    }
}

/// Exercise the cartridge's real clear countdown and room loader. Stop when
/// play resumes, before the co-op movement passes can swap working registers.
static void check_trash_dash_forms() {
    const unsigned mode = 0, duo = 2, stage = 3, timer = 17;
    const unsigned shield = 0x38, partnerShield = shield + 0x80;
    for (int forms = 0; forms < 16; ++forms) {
        std::unique_ptr<RackNES> nes(new RackNES);
        load_rom(*nes, "../demos/trash-dash/TrashDash.nes");
        assert(nes->emulator.has_game());
        Module::ProcessArgs args = {};
        args.sampleRate = 48000;
        args.sampleTime = 1.f / args.sampleRate;
        for (; args.frame < 24000; ++args.frame) nes->process(args);
        auto* ram = nes->emulator.get_memory_buffer();
        assert(ram[mode] == 0);
        ram[duo] = 1;
        ram[shield] = forms & 3;
        ram[partnerShield] = forms >> 2;
        ram[mode] = 4;  // CLEAR
        ram[timer] = 1;
        while (ram[mode] != 1 && args.frame < 32000) {
            nes->process(args);
            ++args.frame;
        }
        assert(ram[mode] == 1 && ram[stage] == 1);
        assert(ram[shield] == (forms & 3));
        assert(ram[partnerShield] == (forms >> 2));
    }
}

/// Exercise both production expanders with Rack's end-of-sample buffer flips.
static void check_output_genie() {
    std::unique_ptr<RackNES> nes(new RackNES);
    nes->model = modelRackNES;
    nes->id = 123;
    InputGenie input;
    OutputGenie output;
    input.model = modelInputGenie;
    output.model = modelOutputGenie;
    nes->rightExpander.module = &output;
    output.leftExpander.module = nes.get();
    nes->leftExpander.module = &input;
    input.rightExpander.module = nes.get();
    input.selectGame(PLUMBER);
    output.triggerOnChange[7].store(true);
    json_t* unassigned = output.dataToJson();
    output.dataFromJson(unassigned);
    json_decref(unassigned);
    assert(output.triggerOnChange[7].load());
    output.selectGame(PLUMBER);
    assert(output.inputs.empty() && output.outputs.size() == 8);
    for (int row = 0; row < 8; row++) {
        output.selectElement(row, 0);  // Player State, 0 to 12
        output.outputs[row].channels = 1;
    }
    Module::ProcessArgs args = {};
    args.sampleRate = 48000.f;
    args.sampleTime = 1.f / args.sampleRate;
    auto flip = [](Module::Expander& side) {
        assert(side.messageFlipRequested);
        std::swap(side.producerMessage, side.consumerMessage);
        side.messageFlipRequested = false;
    };
    auto step = [&]() {
        input.process(args);
        nes->processExpanders(args.frame);
        output.process(args);
        flip(nes->rightExpander);
        flip(nes->leftExpander);
        flip(output.leftExpander);
        flip(input.rightExpander);
        ++args.frame;
    };
    auto link = [](Module& module, int first, bool waiting, bool ready) {
        assert(module.lights[first].getBrightness() == (waiting ? 1.f : 0.f));
        assert(module.lights[first + 1].getBrightness() == (ready ? 1.f : 0.f));
    };
    auto volts = [&](int row) { return output.outputs[row].getVoltage(); };
    for (int i = 0; i < 3; ++i) step();
    assert(volts(0) == 0.f && volts(7) == 0.f);

    link(input, InputGenie::LINK, true, false);
    link(output, OutputGenie::LINK, true, false);
    link(*nes, RackNES::INPUT_LINK, true, false);
    link(*nes, RackNES::OUTPUT_LINK, true, false);
    const char* path = ".build/output-genie.nes";
    sram_write_fixture(path, sram_image(2));
    load_rom(*nes, path);
    auto* ram = nes->emulator.get_memory_buffer();
    ram[0x0e] = 6;
    step();
    assert(volts(0) == 0.f);
    step();
    // The first request carrying the new ROM identity must reach RackNES
    // and its reply must reach the output before any voltage is published.
    assert(volts(0) == 0.f);
    step();
    assert(volts(0) == 0.f);
    step();
    for (int row = 0; row < 7; row++) assert(volts(row) == 5.f);
    assert(volts(7) == 0.f && ram[0x0e] == 6);
    link(input, InputGenie::LINK, false, true);
    link(output, OutputGenie::LINK, false, true);
    link(*nes, RackNES::INPUT_LINK, false, true);
    link(*nes, RackNES::OUTPUT_LINK, false, true);
    input.selectGame(-1);
    step();
    step();
    link(input, InputGenie::LINK, true, false);
    link(*nes, RackNES::INPUT_LINK, true, false);
    link(*nes, RackNES::OUTPUT_LINK, false, true);
    input.selectGame(PLUMBER);
    input.selectElement(0, 0);
    input.inputs[0].channels = 1;
    input.inputs[0].setVoltage(10.f);
    step();
    step();
    assert(ram[0x0e] == 12 && volts(0) == 5.f);
    step();
    assert(volts(0) == 10.f && volts(7) == 10.f);
    for (int i = 0; i < 50; ++i) step();
    assert(volts(7) == 0.f);
    input.inputs[0].channels = 0;
    step();
    ram[0x0e] = 255;
    step();
    step();
    assert(volts(0) == 10.f && volts(7) == 10.f);

    json_t* saved = output.dataToJson();
    output.onReset();
    assert(!output.triggerOnChange[7].load());
    output.dataFromJson(saved);
    json_decref(saved);
    step();
    assert(output.triggerOnChange[7].load() && volts(7) == 0.f);
    assert(volts(0) == 10.f);
    output.selectGame(TUNIC);
    output.selectElement(0, 23);  // Descending toggle, 128 to 1
    ram[0x619] = 1;
    step();
    assert(volts(0) == 0.f && volts(1) == 0.f);
    step();
    step();
    assert(volts(0) == 10.f);
    ram[0x619] = 128;
    step();
    step();
    assert(volts(0) == 0.f);
    ram[0x619] = 1;
    step();
    step();
    assert(volts(0) == 10.f);
    output.leftExpander.module = nullptr;
    output.process(args);
    assert(volts(0) == 0.f);

    auto* request = static_cast<GenieRequest*>(nes->rightExpander.consumerMessage);
    request->pairs[0] = 0x800;
    request->pairs[2] = 0xffff;
    request->pairs[4] = 0x7ff;
    nes->processExpanders(args.frame);
    auto* reply = static_cast<GenieReply*>(output.leftExpander.producerMessage);
    assert(!reply->address[0] && !reply->address[1] && reply->address[2] == 0x7ff);

    // Both sides follow a fresh reply. Reject stale frames and wrong senders.
    output.leftExpander.module = nes.get();
    auto* inputReply = static_cast<GenieReply*>(input.rightExpander.consumerMessage);
    auto* outputReply = static_cast<GenieReply*>(output.leftExpander.consumerMessage);
    inputReply->romIdentity = outputReply->romIdentity = 0xF6035030ULL + 1;
    inputReply->frame = args.frame - 2;
    outputReply->source = nes->id + 1;
    input.process(args);
    output.process(args);
    assert(input.gameMap.gameId == PLUMBER && output.gameMap.gameId == TUNIC);
    inputReply->frame = outputReply->frame = args.frame - 1;
    inputReply->source = outputReply->source = nes->id;
    input.process(args);
    output.process(args);
    assert(input.gameMap.gameId == CONTRA && output.gameMap.gameId == CONTRA);
    assert(input.memLoc[0] == -1 && output.memLoc[0] == -1 && volts(0) == 0.f);
    assert(output.triggerOnChange[7].load());
    output.leftExpander.module = nullptr;

    // A backwards pair must neither light up nor send data into the wrong buffer.
    input.rightExpander.module = nullptr;
    input.leftExpander.module = nes.get();
    output.rightExpander.module = nes.get();
    nes->leftExpander.module = &output;
    nes->rightExpander.module = &input;
    input.inputs[0].channels = 1;
    ram[0x0e] = 3;
    for (int i = 0; i < 3; ++i) {
        ++args.frame;
        input.process(args);
        output.process(args);
        nes->processExpanders(args.frame);
    }
    assert(ram[0x0e] == 3 && volts(0) == 0.f);
    link(input, InputGenie::LINK, false, false);
    link(output, OutputGenie::LINK, false, false);
    link(*nes, RackNES::INPUT_LINK, false, false);
    link(*nes, RackNES::OUTPUT_LINK, false, false);
}

/// Exercise the UI/engine boundary with an original looping test cartridge.
static void check_live_state() {
    const char* path = ".build/live.nes";
    sram_write_fixture(path, sram_image(2));
    std::unique_ptr<RackNES> module(new RackNES);
    module->requestROM(path);
    module->onReset();
    module->loading.wait();
    module->pollROM();
    module->handleNewROM();
    assert(!module->emulator.has_game());
    module->requestROM(".build/absent.nes");
    module->requestROM(path);
    module->loading.wait();
    module->pollROM();
    module->loading.wait();
    module->pollROM();
    assert(!module->emulator.has_game() && !module->rom_load_failed_signal);
    Module::ProcessArgs args = {};
    args.sampleRate = 48000;
    args.sampleTime = 1.f / args.sampleRate;
    bool high = true;
    unsigned edges = 0;
    for (int sample = 0; sample < 48000; ++sample) {
        module->process(args);
        const bool next = module->outputs[RackNES::OUTPUT_CLOCK].getVoltage() > 0;
        if (!high && next) ++edges;
        high = next;
    }
    assert(edges == NES::CLOCK_RATE / NES::CYCLES_PER_FRAME);

    auto& emulator = module->emulator;
    json_t* good = emulator.dataToJson();
    for (int i = 0; i < 10; ++i) {
        json_t* bad = json_deep_copy(good);
        json_t* bus = json_object_get(bad, "bus");
        json_t* picture = json_object_get(bad, "picture_bus");
        json_t* ppu = json_object_get(bad, "ppu");
        json_t* apu = json_object_get(json_object_get(bad, "apu"), "apu");
        json_t* cart = json_object_get(bad, "cartridge");
        if (i == 0) json_object_set_new(bus, "ram", json_integer(4));
        if (i == 1) json_object_set_new(bus, "ram", json_string("AA=="));
        if (i == 2) json_object_set_new(picture, "ram", json_string(""));
        if (i == 3) json_object_set_new(picture, "palette", json_string("!!!!"));
        if (i == 4) json_object_set_new(ppu, "sprite_memory", json_null());
        if (i == 5) json_object_set_new(ppu, "scanline_sprites", json_string("QA=="));
        if (i == 6) json_object_set_new(ppu, "scanline_sprites", json_string("AAAAAAAAAAAA"));
        if (i == 7) json_object_set_new(apu, "w40xx", json_string("AAAAAAAAAAAAAAAAAAAAAAAAAAAA"));
        if (i == 8) json_object_set_new(cart, "rom_path", json_false());
        if (i == 9) json_object_set_new(json_object_get(cart, "mapper"),
            "character_ram", json_string("AA=="));
        assert(!emulator.dataFromJson(bad));
        json_t* after = emulator.dataToJson();
        assert(json_equal(good, after));
        json_decref(after);
        json_decref(bad);
    }
    json_decref(good);
    assert(std::remove(path) == 0);
    for (int marker : {17, 39}) {
        emulator.get_memory_buffer()[7] = marker;
        module->params[RackNES::PARAM_SAVE].setValue(1.f);
        module->processCV();
        module->params[RackNES::PARAM_SAVE].setValue(0.f);
        module->processCV();
        assert(module->emulator.has_backup());
        for (int repeat = 0; repeat < 2; ++repeat) {
            emulator.get_memory_buffer()[7] = 0;
            module->params[RackNES::PARAM_LOAD].setValue(1.f);
            module->processCV();
            assert(emulator.get_memory_buffer()[7] == marker);
            module->params[RackNES::PARAM_LOAD].setValue(0.f);
            module->processCV();
        }
    }
}

/// Exercise the actual display handlers, selection changes and controller bytes.
static void check_keyboard() {
    std::unique_ptr<RackNES> module(new RackNES);
    PlayDisplay display(Vec(), nullptr, Vec(1, 1), Vec(1, 1));
    widget::EventContext click;
    Widget::ButtonEvent button;
    button.context = &click;
    button.button = GLFW_MOUSE_BUTTON_LEFT;
    button.action = GLFW_PRESS;
    button.mods = 0;
    display.onButton(button);
    assert(!click.target);  // Browser preview.
    display.instance = module.get();
    button.button = GLFW_MOUSE_BUTTON_RIGHT;
    display.onButton(button);
    assert(!click.target);
    button.button = GLFW_MOUSE_BUTTON_LEFT;
    display.onButton(button);
    assert(click.target == &display);
    APP->event->setSelectedWidget(click.target);
    auto key = [&](int code, int action, int mods) {
        widget::EventContext context;
        Widget::SelectKeyEvent event;
        event.context = &context;
        event.key = code;
        event.action = action;
        event.mods = mods;
        display.onSelectKey(event);
        return context.target == &display;
    };
    auto check = [&](int p1, int p2) {
        module->processCV();
        assert(*module->emulator.get_controller(0) == p1);
        assert(*module->emulator.get_controller(1) == p2);
    };
    check(0, 0);
    assert(!key(GLFW_KEY_Q, GLFW_PRESS, 0));
    assert(!key(GLFW_KEY_P, GLFW_PRESS, RACK_MOD_CTRL));
    assert(!key(GLFW_KEY_P, GLFW_RELEASE, 0));
    int mask = 0;
    for (int code : {GLFW_KEY_O, GLFW_KEY_P, GLFW_KEY_RIGHT_SHIFT, GLFW_KEY_ENTER,
                     GLFW_KEY_W, GLFW_KEY_S, GLFW_KEY_A, GLFW_KEY_D}) {
        assert(key(code, GLFW_PRESS, 0));
        assert(key(code, GLFW_REPEAT, 0));
        mask = (mask << 1) | 1;
        check(mask, 0);
    }
    assert(key(GLFW_KEY_O, GLFW_RELEASE, RACK_MOD_CTRL));
    check(254, 0);
    APP->event->setSelectedWidget(nullptr);
    check(0, 0);

    auto mapping = module->getMapping();
    mapping.shared = true;
    module->setMapping(mapping);
    APP->event->setSelectedWidget(&display);
    assert(key(GLFW_KEY_D, GLFW_PRESS, 0));
    assert(key(GLFW_KEY_F, GLFW_PRESS, 0));
    assert(key(GLFW_KEY_LEFT, GLFW_PRESS, 0));
    assert(key(GLFW_KEY_L, GLFW_PRESS, 0));
    check(129, 66);
    assert(key(GLFW_KEY_F, GLFW_RELEASE, 0));
    check(128, 66);
    APP->event->setSelectedWidget(nullptr);
    check(0, 0);
    auto* split = mapping.toJson();
    assert(KeyboardMapping::fromJson(split).shared);
    json_decref(split);
    mapping.shared = false;
    mapping.player = 1;
    module->setMapping(mapping);
    APP->event->setSelectedWidget(&display);
    display.learning = 0;
    assert(key(GLFW_KEY_P, GLFW_PRESS, 0));
    check(0, 0);
    assert(module->getMapping().keys[1] == GLFW_KEY_O);
    assert(key(GLFW_KEY_P, GLFW_PRESS, 0));
    assert(key(GLFW_KEY_A, GLFW_PRESS, GLFW_MOD_SHIFT));
    check(0, 65);
    auto& gate = module->inputs[RackNES::INPUT_PLAYER2_A];
    gate.setVoltage(5.f);
    module->params[RackNES::PARAM_PLAYER1_START].setValue(1.f);
    check(8, 65);
    assert(key(GLFW_KEY_ESCAPE, GLFW_PRESS, 0));
    assert(!APP->event->getSelectedWidget());
    check(8, 1);
    gate.setVoltage(0.f);
    check(8, 0);

    json_t* saved = module->dataToJson();
    module->setMapping(KeyboardMapping{});
    module->dataFromJson(saved);
    assert(module->getMapping().player == 1 && module->getMapping().keys[0] == GLFW_KEY_P);
    json_t* keys = json_object_get(json_object_get(saved, "keyboard"), "keys");
    json_array_set_new(keys, 0, json_integer(GLFW_KEY_O));
    module->dataFromJson(saved);
    assert(module->getMapping().keys == KeyboardMapping{}.keys);
    // Patches saved with the original layout retain their physical keys.
    const std::array<int, 8> original{{
        GLFW_KEY_X, GLFW_KEY_Z, GLFW_KEY_RIGHT_SHIFT, GLFW_KEY_ENTER,
        GLFW_KEY_UP, GLFW_KEY_DOWN, GLFW_KEY_LEFT, GLFW_KEY_RIGHT
    }};
    for (int i = 0; i < 8; ++i)
        json_array_set_new(keys, i, json_integer(original[i]));
    module->dataFromJson(saved);
    assert(module->getMapping().keys == original);
    json_object_del(saved, "keyboard");
    module->setMapping(mapping);
    module->dataFromJson(saved);
    assert(module->getMapping().player == 0);
    assert(module->getMapping().keys == KeyboardMapping{}.keys);
    json_decref(saved);
}

/// Preserve held buttons and the unread portion of a controller stream.
static void check_controller_state() {
    NES::Controller source, restored;
    source.write_buttons(0xA5);
    source.strobe(0);
    for (int i = 0; i < 3; ++i) source.read();
    json_t* saved = source.dataToJson();
    restored.dataFromJson(saved);
    for (int i = 3; i < 8; ++i)
        assert(restored.read() == (0x40 | ((0xA5 >> i) & 1)));
    restored.strobe(0);
    for (int i = 0; i < 8; ++i)
        assert(restored.read() == (0x40 | ((0xA5 >> i) & 1)));
    for (json_t* invalid : {json_integer(-1), json_integer(256),
                           json_boolean(true), json_string("3"), json_real(3.0)}) {
        json_t* bad = json_object();
        json_object_set(bad, "joypad_buttons", invalid);
        json_object_set(bad, "joypad_bits", invalid);
        source.dataFromJson(bad);
        json_t* actual = source.dataToJson();
        assert(json_equal(actual, saved));
        json_decref(actual);
        json_decref(bad);
        json_decref(invalid);
    }
    json_decref(saved);
}

/// Decode mapper IDs without treating iNES RAM size as NES 2.0 mapper bits.
static void check_mapper_headers() {
    const char* path = ".build/mapper-header.nes";
    std::vector<char> bytes(16 + 0x8000 + 0x2000, 0);
    bytes[0] = 'N'; bytes[1] = 'E'; bytes[2] = 'S'; bytes[3] = 0x1A;
    bytes[4] = 2; bytes[5] = 1;
    // Keep large emulator instances off the sanitizer-instrumented stack.
    std::unique_ptr<NES::Emulator> active(new NES::Emulator);
    for (int format : {0x00, 0x04, 0x08, 0x0C}) {
        for (int mapper = 0; mapper < 4; ++mapper) {
            bytes[6] = mapper << 4;
            bytes[7] = format;
            bytes[8] = 1;
            std::ofstream file(path, std::ios::binary);
            file.write(bytes.data(), bytes.size());
            file.close();
            assert(file.good());
            const NES::ROM rom(path);
            assert(rom.get_mapper_number() == (format == 0x08 ? 0x100 + mapper : mapper));
            std::unique_ptr<NES::Cartridge> cartridge(NES::Cartridge::create(path, []() {}));
            assert(static_cast<bool>(cartridge) == (format != 0x08));
            if (format == 0 && mapper < 3) {
                json_t* saved = cartridge->get_mapper()->dataToJson();
                json_t* ram = json_object_get(saved, "character_ram");
                assert(json_is_string(ram) && json_string_length(ram) == 0);
                cartridge->get_mapper()->dataFromJson(saved);
                json_t* restored = cartridge->get_mapper()->dataToJson();
                assert(json_equal(saved, restored));
                json_decref(restored);
                json_decref(saved);
            }
            if (!active->has_game()) {
                assert(active->load_game(path));
                active->get_memory_buffer()[0x10] = 0xA5;
            }
            if (format == 0x08) {
                std::unique_ptr<NES::Emulator> empty(new NES::Emulator);
                json_t* state = json_pack("{s:{s:s}}", "cartridge", "rom_path", path);
                assert(!empty->dataFromJson(state));
                assert(!empty->has_game());
                assert(!active->dataFromJson(state));
                assert(active->has_game() && active->get_memory_buffer()[0x10] == 0xA5);
                json_decref(state);
            }
        }
    }
    assert(std::remove(path) == 0);
}

/// Check MMC1 CHR bank pairs at startup and across register/mode changes.
static void check_mmc1_chr_banks() {
    const char* path = ".build/mmc1-chr.nes";
    std::vector<char> bytes(16 + 0x8000 + 0x4000, 0);
    bytes[0] = 'N'; bytes[1] = 'E'; bytes[2] = 'S'; bytes[3] = 0x1A;
    bytes[4] = 2; bytes[5] = 2; bytes[6] = 0x10;
    for (int i = 0; i < 0x4000; ++i)
        bytes[16 + 0x8000 + i] = 0x40 + i / 0x1000;
    std::ofstream file(path, std::ios::binary);
    file.write(bytes.data(), bytes.size());
    file.close();
    assert(file.good());
    std::unique_ptr<NES::Cartridge> cartridge(NES::Cartridge::create(path, []() {}));
    assert(cartridge);
    auto* mapper = cartridge->get_mapper();
    const auto check_banks = [&](int lower, int upper) {
        assert(mapper->readCHR(0x0000) == 0x40 + lower);
        assert(mapper->readCHR(0x0FFF) == 0x40 + lower);
        assert(mapper->readCHR(0x1000) == 0x40 + upper);
        assert(mapper->readCHR(0x1FFF) == 0x40 + upper);
    };
    const auto write_register = [&](NES::NES_Address address, int value) {
        for (int bit = 0; bit < 5; ++bit)
            mapper->writePRG(address, (value >> bit) & 1);
    };
    check_banks(0, 1);
    for (int bank = 0; bank < 4; ++bank) {
        write_register(0xA000, bank);
        check_banks(bank & ~1, (bank & ~1) + 1);
        write_register(0x8000, 0x0C);
        check_banks(bank & ~1, (bank & ~1) + 1);
    }
    write_register(0x8000, 0x1C);
    write_register(0xC000, 1);
    check_banks(3, 1);
    write_register(0xA000, 2);
    check_banks(2, 1);
    write_register(0xA000, 3);
    write_register(0x8000, 0x0C);
    check_banks(2, 3);
    write_register(0x8000, 0x1C);
    check_banks(3, 1);
    // Old snapshots stored derived offsets from the broken startup/alignment.
    // The serialized registers, including partial writes, remain authoritative.
    for (int mode : {0x0C, 0x1C}) {
        write_register(0x8000, mode);
        mapper->writePRG(0xA000, 0);  // First bit of selecting CHR bank 2.
        json_t* legacy = mapper->dataToJson();
        json_object_set_new(legacy, "first_bank_chr", json_integer(0));
        json_object_set_new(legacy, "second_bank_chr", json_integer(0));
        mapper->dataFromJson(legacy);
        check_banks(mode == 0x0C ? 2 : 3, mode == 0x0C ? 3 : 1);
        for (int bit = 1; bit < 5; ++bit)
            mapper->writePRG(0xA000, (2 >> bit) & 1);
        check_banks(2, mode == 0x0C ? 3 : 1);
        write_register(0xA000, 3);
        json_decref(legacy);
    }
    assert(std::remove(path) == 0);
}

/// MMC1 work RAM exists without a battery, as required by Metroid (#26).
static void check_mmc1_work_ram() {
    const char* path = ".build/mmc1-ram.nes";
    std::vector<char> bytes(16 + 8 * 0x4000, 0);
    bytes[0] = 'N'; bytes[1] = 'E'; bytes[2] = 'S'; bytes[3] = 0x1A;
    bytes[4] = 8;  // 128 KiB PRG, CHR RAM, legacy unspecified PRG RAM size.
    for (int bank = 0; bank < 8; ++bank)
        bytes[16 + bank * 0x4000] = 0x40 + bank;
    for (int flags : {0x10, 0x12}) {
        bytes[6] = flags;
        std::ofstream file(path, std::ios::binary);
        file.write(bytes.data(), bytes.size());
        file.close();
        assert(file.good());
        std::unique_ptr<NES::Cartridge> cartridge(NES::Cartridge::create(path, []() {}));
        assert(cartridge);
        auto* mapper = cartridge->get_mapper();
        NES::MainBus bus;
        bus.set_mapper(mapper);
        // The old battery-only check silently discarded this write.
        bus.write(0x6000, 0xA5);
        assert(bus.read(0x6000) == 0xA5);
        for (int address = 0x6000; address < 0x8000; ++address)
            bus.write(address, (address ^ (address >> 8)) & 0xFF);
        const auto check_ram = [&]() {
            for (int address = 0x6000; address < 0x8000; ++address)
                assert(bus.read(address) == ((address ^ (address >> 8)) & 0xFF));
            for (int page = 0x60; page <= 0x7F; ++page) {
                const auto* data = bus.get_page_pointer(page);
                assert(data);
                for (int i = 0; i < 256; ++i)
                    assert(data[i] == (i ^ page));
            }
        };
        check_ram();
        // PRG switching and serial-register reset must not replace work RAM.
        for (int bank = 0; bank < 8; ++bank) {
            mapper->writePRG(0x8000, 0x80);
            for (int bit = 0; bit < 5; ++bit)
                mapper->writePRG(0xE000, (bank >> bit) & 1);
            assert(bus.read(0x8000) == 0x40 + bank);
            assert(bus.read(0xC000) == 0x47);
            check_ram();
        }
        json_t* saved = bus.dataToJson();
        bus.write(0x6000, 0);
        bus.dataFromJson(saved);
        check_ram();
        // Old non-battery snapshots contain an empty RAM string. Short or
        // mistyped external data must not shrink storage used by the bus.
        for (json_t* value : {json_string(""), json_string("pQ=="),
                              json_integer(1), json_null()}) {
            json_t* legacy = json_pack("{s:O}", "extended_ram", value);
            bus.dataFromJson(legacy);
            // Malformed direct bus restores preserve existing mapper-owned RAM.
            // Full legacy emulator restores below create a fresh zeroed mapper.
            check_ram();
            bus.write(0x7FFF, 0x5A);
            assert(bus.read(0x7FFF) == 0x5A);
            bus.dataFromJson(saved);
            check_ram();
            json_decref(legacy);
            json_decref(value);
        }
        json_decref(saved);
        // Replacing a cartridge starts fresh storage; missing fields preserve it.
        std::unique_ptr<NES::Cartridge> replacement(NES::Cartridge::create(path, []() {}));
        assert(replacement);
        bus.set_mapper(replacement->get_mapper());
        for (int address = 0x6000; address < 0x8000; ++address)
            assert(bus.read(address) == 0);
        bus.write(0x6000, 0xA5);
        json_t* missing = json_object();
        bus.dataFromJson(missing);
        assert(bus.read(0x6000) == 0xA5);
        json_decref(missing);
    }
    // Execute an original CPU program that stages sprite and room data in
    // work RAM, then transfers it to internal RAM and the PPU, like Metroid.
    const unsigned char program[] = {
        0x78,                           // SEI
        0xA9, 0x00, 0x8D, 0x00, 0x20,   // Disable NMI.
        0x8D, 0x01, 0x20,               // Disable rendering during upload.
        0xA9, 0x5A, 0x8D, 0x00, 0x60,   // Room byte at $6000.
        0xA9, 0xA5, 0x8D, 0xA0, 0x6E,   // Intro sprite byte at $6EA0.
        0xAD, 0xA0, 0x6E, 0x8D, 0x00, 0x02,
        0xA9, 0x20, 0x8D, 0x06, 0x20,   // PPUADDR = $2000.
        0xA9, 0x00, 0x8D, 0x06, 0x20,
        0xAD, 0x00, 0x60, 0x8D, 0x07, 0x20,
        0x4C, 0x29, 0xC1                // Loop at $C129.
    };
    bytes[6] = 0x10;
    for (size_t i = 0; i < sizeof(program); ++i)
        bytes[16 + 7 * 0x4000 + 0x100 + i] = program[i];
    bytes[16 + 8 * 0x4000 - 4] = 0;
    bytes[16 + 8 * 0x4000 - 3] = 0xC1;
    std::ofstream file(path, std::ios::binary);
    file.write(bytes.data(), bytes.size());
    file.close();
    assert(file.good());
    std::unique_ptr<NES::Emulator> emulator(new NES::Emulator);
    assert(emulator->load_game(path));
    for (int cycle = 0; cycle < 1000; ++cycle) emulator->cycle([]() {});
    assert(emulator->get_memory_buffer()[0x200] == 0xA5);
    json_t* saved = emulator->dataToJson();
    const auto picture_ram = base64_decode(json_string_value(
        json_object_get(json_object_get(saved, "picture_bus"), "ram")));
    assert(picture_ram[0] == 0x5A);
    // Restore the complete emulator, including its cartridge and work RAM.
    assert(emulator->dataFromJson(saved));
    json_t* restored = emulator->dataToJson();
    assert(json_equal(json_object_get(saved, "bus"), json_object_get(restored, "bus")));
    json_decref(restored);
    // Old snapshots must remain safe when the running CPU next reads work RAM.
    json_object_set_new(json_object_get(saved, "bus"), "extended_ram", json_string(""));
    assert(emulator->dataFromJson(saved));
    restored = emulator->dataToJson();
    const auto work_ram = base64_decode(json_string_value(
        json_object_get(json_object_get(restored, "bus"), "extended_ram")));
    assert(work_ram == std::string(0x2000, '\0'));
    json_decref(restored);
    json_decref(saved);
    assert(std::remove(path) == 0);
}

/// Negative samples agree across bulk, overlapping, stereo, and reader paths.
static void check_blip_sample_reads() {
    Blip_Buffer bulk, chunked, stereo, direct;
    blip_sample_t input[32];
    for (int i = 0; i < 32; ++i) input[i] = (i / 4) % 2 ? 1000 : -1000;
    for (auto* buffer : {&bulk, &chunked, &stereo, &direct}) {
        assert(buffer->sample_rate(48000) == nullptr);
        buffer->clock_rate(48000);
        buffer->mix_samples(input, 32);
        buffer->end_frame(64);
    }
    blip_sample_t expected[64], interleaved[128];
    for (auto& value : interleaved) value = 1234;
    assert(bulk.read_samples(expected, 64) == 64);
    assert(stereo.read_samples(interleaved, 64, true) == 64);
    Blip_Reader reader;
    const int bass_shift = reader.begin(direct);
    bool negative = false, positive = false;
    for (int i = 0; i < 64; ++i) {
        blip_sample_t value;
        assert(chunked.read_samples(&value, 1) == 1);
        assert(value == expected[i]);
        assert(interleaved[2 * i] == expected[i]);
        assert(interleaved[2 * i + 1] == 1234);
        assert(reader.read() == expected[i]);
        reader.next(bass_shift);
        negative |= value < 0;
        positive |= value > 0;
    }
    reader.end(direct);
    direct.remove_samples(64);
    assert(negative && positive);
    assert(chunked.samples_avail() == 0 && direct.samples_avail() == 0);
}

/// Reset clears stale PPU status and the buffered PPUDATA read.
static void check_ppu_reset() {
    NES::PPU ppu;
    NES::PictureBus bus;
    ppu.reset();
    assert(ppu.get_status() == 0);
    bus.write(0x2000, 0x55);
    ppu.set_data_address(0x20);
    ppu.set_data_address(0x00);
    assert(ppu.get_data(bus) == 0);
    assert(ppu.get_data(bus) == 0x55);
    json_t* stale = json_pack("{s:b,s:i}", "is_sprite_zero_hit", 1, "data_buffer", 0x77);
    ppu.dataFromJson(stale);
    json_decref(stale);
    assert(ppu.get_status() == 0x40);
    ppu.reset();
    assert(ppu.get_status() == 0);
    ppu.set_data_address(0x20);
    ppu.set_data_address(0x00);
    assert(ppu.get_data(bus) == 0);
    assert(ppu.get_data(bus) == 0x55);
}

/// Original CPU program driving all five voices, with looping DMC.
static std::vector<unsigned char> make_audio_image(std::size_t* bank_write_high = nullptr) {
    std::vector<unsigned char> bytes(16 + 0x8000 + 0x8000, 0);
    bytes[0] = 'N'; bytes[1] = 'E'; bytes[2] = 'S'; bytes[3] = 0x1A;
    bytes[4] = 2; bytes[5] = 4;
    std::size_t pc = 16;
    bytes[pc++] = 0x78;  // SEI
    const auto write_register = [&](int address, int value) {
        bytes[pc++] = 0xA9; bytes[pc++] = value;  // LDA immediate
        bytes[pc++] = 0x8D;  // STA absolute
        bytes[pc++] = address & 0xFF; bytes[pc++] = address >> 8;
    };
    write_register(0x4017, 0x40);
    write_register(0x4015, 0x0F);
    write_register(0x4000, 0xBF); write_register(0x4001, 0x08);
    write_register(0x4002, 0x40); write_register(0x4003, 0x08);
    write_register(0x4004, 0x7A); write_register(0x4005, 0x08);
    write_register(0x4006, 0x80); write_register(0x4007, 0x08);
    write_register(0x4008, 0xFF); write_register(0x400A, 0x60);
    write_register(0x400B, 0x08); write_register(0x400C, 0x3F);
    write_register(0x400E, 0x04); write_register(0x400F, 0x08);
    write_register(0x4010, 0x4F); write_register(0x4011, 0x20);
    write_register(0x4012, 0x00); write_register(0x4013, 0x01);
    write_register(0x4015, 0x1F);
    const int loop = 0x8000 + pc - 16;
    if (bank_write_high) *bank_write_high = pc + 4;
    write_register(0x8000, 3);  // CHR bank selection while DMC reads PRG.
    bytes[pc++] = 0x4C; bytes[pc++] = loop & 0xFF; bytes[pc++] = loop >> 8;
    for (int i = 0; i < 17; ++i) bytes[16 + 0x4000 + i] = 0x55;
    bytes[16 + 0x7FFC] = 0; bytes[16 + 0x7FFD] = 0x80;
    return bytes;
}

/// Compare all five voices on NROM, CNROM, AxROM, MMC2, MMC3, and MMC1.
static void check_graphics_audio_preservation(uint64_t blip_clock, bool fractional = false) {
    const char* path = ".build/mapper-audio.nes";
    std::size_t bank_write_high = 0;
    auto bytes = make_audio_image(&bank_write_high);
    uint64_t fingerprint = 14695981039346656037ULL;
    for (int rate : {44100, 48000, 96000, 192000}) {
        std::unique_ptr<NES::Emulator> emulators[6];
        for (int variant = 0; variant < 6; ++variant) {
            bytes[6] = variant == 0 ? 0x00 : variant == 1 ? 0x33 : variant == 5 ? 0x10 : 0x70;
            // AxROM uses CHR RAM; each variant executes the same program.
            bytes[5] = variant == 0 || variant == 5 ? 1 : variant == 1 ? 4 : 0;
            std::ofstream file(path, std::ios::binary);
            if (variant == 4) {
                auto image = mmc3_image(4, 8);
                std::copy(bytes.begin() + 16, bytes.begin() + 16 + 0x8000, image.begin() + 16);
                std::fill(image.begin() + 16 + 0x8000, image.end(), 0);
                // Same CPU timing; write MMC3's bank data register, selecting
                // CHR while DMC uses the fixed C000 window.
                image[bank_write_high - 1] = 1;
                file.write(reinterpret_cast<const char*>(image.data()), image.size());
            } else if (variant == 3) {
                auto image = mmc2_image(16, 8);
                // MMC2 switches only the first 8 KiB. Repeat code in banks 0
                // and 3; keep the reference's last three windows fixed.
                for (int bank : {0, 3}) {
                    std::copy(bytes.begin() + 16, bytes.begin() + 16 + 0x2000,
                              image.begin() + 16 + bank * 0x2000);
                    image[bank_write_high + bank * 0x2000] = 0xA0;
                }
                std::copy(bytes.begin() + 16 + 0x2000, bytes.begin() + 16 + 0x8000,
                          image.begin() + 16 + 13 * 0x2000);
                std::fill(image.begin() + 16 + 16 * 0x2000, image.end(), 0);
                file.write(reinterpret_cast<const char*>(image.data()), image.size());
            } else if (variant == 2) {
                // Four identical PRG banks let the CPU switch to bank 3 while
                // retaining the NROM oracle for every instruction/DMC sample.
                auto image = axrom_image(4);
                for (int bank = 0; bank < 4; ++bank)
                    std::copy(bytes.begin() + 16, bytes.begin() + 16 + 0x8000,
                              image.begin() + 16 + bank * 0x8000);
                file.write(reinterpret_cast<const char*>(image.data()), image.size());
            } else {
                file.write(reinterpret_cast<const char*>(bytes.data()),
                           16 + 0x8000 + bytes[5] * 0x2000);
            }
            file.close();
            assert(file.good());
            emulators[variant].reset(new NES::Emulator);
            assert(emulators[variant]->load_game(path));
            emulators[variant]->set_sample_rate(rate);
            emulators[variant]->set_clock_rate(blip_clock);
        }
        int nonzero[5] = {};
        int frames[6] = {};
        NES::CycleScheduler scheduler;
        for (int sample = 0; sample < 2000; ++sample) {
            const unsigned count = fractional ? scheduler.advance(NES::CLOCK_RATE, rate) :
                static_cast<unsigned>(std::ceil(NES::CLOCK_RATE / double(rate)));
            for (int variant = 0; variant < 6; ++variant)
                for (unsigned cycle = 0; cycle < count; ++cycle)
                    emulators[variant]->cycle([&]() { ++frames[variant]; });
            for (int channel = 0; channel < 5; ++channel) {
                const int16_t value = emulators[0]->get_audio_sample(channel);
                assert(value == emulators[1]->get_audio_sample(channel));
                assert(value == emulators[2]->get_audio_sample(channel));
                assert(value == emulators[3]->get_audio_sample(channel));
                assert(value == emulators[4]->get_audio_sample(channel));
                assert(value == emulators[5]->get_audio_sample(channel));
                if (value != 0) ++nonzero[channel];
                fingerprint ^= static_cast<uint16_t>(value);
                fingerprint *= 1099511628211ULL;
            }
        }
        json_t* mmc2_state = emulators[3]->dataToJson();
        assert(json_integer_value(json_object_get(json_object_get(json_object_get(
            mmc2_state, "cartridge"), "mapper"), "register_prg")) == 3);
        json_decref(mmc2_state);
        for (int count : nonzero) assert(count > 0);
        assert(frames[0] == frames[1] && frames[0] == frames[2] && frames[0] == frames[3] && frames[0] == frames[4] && frames[0] == frames[5]);
    }
    assert(std::remove(path) == 0);
    std::printf("NROM/CNROM/AxROM/MMC2/MMC3/MMC1 PCM at Blip clock %llu: %llx\n",
                static_cast<unsigned long long>(blip_clock),
                static_cast<unsigned long long>(fingerprint));
    std::fflush(stdout);
}

/// Adapted from nes-py's cartridge and CNROM tests at 301da52f7f75de38.
/// See docs/licenses/THIRD-PARTY.txt for provenance and the MIT notice.
static void check_upstream_graphics_fixes() {
    const char* path = ".build/mapper-graphics.nes";
    std::vector<char> bytes(16 + 0x8000 + 0x2000, 0);
    bytes[0] = 'N'; bytes[1] = 'E'; bytes[2] = 'S'; bytes[3] = 0x1A;
    bytes[4] = 2; bytes[5] = 1;
    const auto write_rom = [&]() {
        std::ofstream file(path, std::ios::binary);
        file.write(bytes.data(), bytes.size());
        file.close();
        assert(file.good());
    };
    for (int mapper : {0, 2, 3}) {
        for (int flags : {0, 1, 2, 3, 8, 9, 10, 11}) {
            bytes[6] = (mapper << 4) | flags;
            write_rom();
            std::unique_ptr<NES::Cartridge> cartridge(NES::Cartridge::create(path, []() {}));
            const auto expected = flags & 8 ? NES::FOUR_SCREEN :
                (flags & 1 ? NES::VERTICAL : NES::HORIZONTAL);
            assert(cartridge->get_mapper()->getNameTableMirroring() == expected);
            // Four-screen metadata alone does not implement four-screen VRAM.
            if (flags & 8) continue;
            NES::PictureBus bus;
            bus.set_mapper(cartridge->get_mapper());
            bus.write(0x2000, 0x11);
            bus.write(flags & 1 ? 0x2400 : 0x2800, 0x22);
            assert(bus.read(0x2000) == 0x11);
            assert(bus.read(0x2400) == (flags & 1 ? 0x22 : 0x11));
            assert(bus.read(0x2800) == (flags & 1 ? 0x11 : 0x22));
            assert(bus.read(0x2C00) == 0x22);
        }
    }
    bytes[6] = 0x30;
    for (int banks : {0, 1, 2, 4}) {
        bytes[5] = banks;
        bytes.resize(16 + 0x8000 + banks * 0x2000);
        for (int i = 0; i < 0x8000; ++i) bytes[16 + i] = 0x10 + i / 0x4000;
        for (int i = 0; i < banks * 0x2000; ++i)
            bytes[16 + 0x8000 + i] = 0x40 + i / 0x2000;
        write_rom();
        std::unique_ptr<NES::Cartridge> cartridge(NES::Cartridge::create(path, []() {}));
        auto* mapper = cartridge->get_mapper();
        for (int value = 0; value < 256; ++value) {
            mapper->writePRG(0x8000, value);
            const int expected = banks ? 0x40 + (value & 3) % banks : 0;
            assert(mapper->readCHR(0) == expected);
            assert(mapper->readCHR(0x1FFF) == expected);
            mapper->writeCHR(0, 0xFF);
            assert(mapper->readCHR(0) == expected);
            // CHR selection must not change CPU/DMC-visible PRG windows.
            assert(mapper->readPRG(0x8000) == 0x10);
            assert(mapper->readPRG(0xBFFF) == 0x10);
            assert(mapper->readPRG(0xC000) == 0x11);
            assert(mapper->readPRG(0xFFFF) == 0x11);
            json_t* saved = mapper->dataToJson();
            assert(json_integer_value(json_object_get(saved, "select_chr")) == (value & 3));
            mapper->writePRG(0x8000, 0);
            mapper->dataFromJson(saved);
            assert(mapper->readCHR(0) == expected);
            json_decref(saved);
        }
        json_t* legacy = json_pack("{s:i}", "select_chr", 65535);
        mapper->dataFromJson(legacy);
        assert(mapper->readCHR(0x1FFF) == (banks ? 0x40 + 65535 % banks : 0));
        json_decref(legacy);
    }
    assert(std::remove(path) == 0);
}

#include "mmc1_host.hpp"
#include "replay.hpp"
#include "td3.hpp"

int main(int argc, char** argv) {
    if (argc == 7 && std::string(argv[1]) == "--td3-pair")
        return td3_pair(argv[2], std::stoi(argv[3]), std::stoi(argv[4]),
                        std::stoi(argv[5]), std::stoi(argv[6]));
    if (argc == 4 && std::string(argv[1]) == "--solo-completion")
        return replay_game(argv, ReplayMode::SoloCompletion);
    if (argc == 4 && std::string(argv[1]) == "--completion")
        return replay_game(argv, ReplayMode::Completion);
    if (argc == 4 && std::string(argv[1]) == "--sprint")
        return replay_game(argv, ReplayMode::Sprint);
    if (argc == 7 && std::string(argv[1]) == "--replay")
        return replay_game(argv, ReplayMode::Capture);
    if (argc == 7 && std::string(argv[1]) == "--replay-roundtrip")
        return replay_game(argv, ReplayMode::Roundtrip);
    // Allow isolated audio characterization; the default Make target runs it too.
    if (argc == 2 && std::string(argv[1]) == "--audio-only") {
        check_graphics_audio_preservation(NES::CLOCK_RATE);
        check_graphics_audio_preservation(768000);
        std::puts("Fractional clock schedule");
        check_graphics_audio_preservation(768000, true);
        return 0;
    }
    if (argc == 5 && std::string(argv[1]) == "--sram-interop") {
        check_sram_interop(argv[2], argv[3], argv[4]);
        return 0;
    }
    assert(argc == 1);
    check_controller_state();
    check_blip_sample_reads();
    check_ppu_reset();
    check_palette_aliases();
    check_nametable_aliases();
    check_ppudata_boundary();
    check_dcp();
    check_rom_payloads();
    check_ntsc_palette_range();
    check_mmc1_chr_banks();
    check_mmc1_work_ram();
    check_mapper_headers();
    check_upstream_graphics_fixes();
    check_axrom();
    check_axrom_dmc();
    check_mmc3_banks();
    check_mmc3_irq();
    check_irq_sources();
    check_mmc2_mapping();
    check_mmc2_ppu();
    check_mmc2_cpu();
    Context context;
    context.engine = new engine::Engine;
    context.event = new widget::EventState;
    contextSet(&context);
    check_bundled_menu();
    check_keyboard();
    check_launcher();
    check_dash_sprint(false);
    check_dash_sprint(true);
    check_dash_pickups(false);
    check_dash_pickups(true);
    check_trash_dash_forms();
    check_trash_dash_quill();
    check_trash_dash_3();
    check_trash_dash_title();
    check_trash_dash_campaign();
    check_trash_dash_jumps();
    check_trash_dash_swimming();
    check_retired_rom("racknes://bit-crusher", "Bit Crusher");
    check_retired_rom("racknes://breakbeat-bandit", "Breakbeat Bandit");
    check_retired_rom("racknes://raster-dreams", "Raster Dreams");
    check_retired_rom("racknes://raster-dreams-sonar", "Raster Dreams");
    check_retired_rom("racknes://trash-dash", "Trash Dash");
    check_retired_rom("racknes://trash-dash-coop", "Trash Dash");
    check_retired_rom("racknes://trash-dash-dens", "Trash Dash");
    check_retired_rom("racknes://trash-dash-wild", "Trash Dash");
    check_retired_rom("racknes://trash-dash-showtime", "Trash Dash");
    check_retired_rom("racknes://trash-dash-worlds", "Trash Dash");
    check_retired_rom("racknes://trash-dash-jukebox", "Trash Dash");
    check_retired_rom("racknes://trash-dash-mask", "Trash Dash");
    check_retired_rom("racknes://trash-dash-cv", "Trash Dash");
    check_retired_rom("racknes://trash-dash-cookie", "Trash Dash");
    check_retired_rom("racknes://trash-dash-burger", "Trash Dash");
    check_retired_rom("racknes://trash-dash-sprint", "Trash Dash");
    assert(gameForCRC(0xA2C45C4D) == TRASH_DASH);
    check_retired_rom("racknes://trash-dash-3-dens", "Trash Dash 3");
    check_retired_rom("racknes://trash-dash-3-hints", "Trash Dash 3");
    check_retired_rom("racknes://trash-dash-3-scoreboard", "Trash Dash 3");
    check_retired_rom("racknes://trash-dash-3-waypoints", "Trash Dash 3");
    check_retired_rom("racknes://trash-dash-3-pickup", "Trash Dash 3");
    assert(gameForCRC(0xE89C169D) == TRASH_DASH_3);
    assert(gameForCRC(0x3132E27A) == TRASH_DASH_3);
    assert(gameForCRC(0xE804BAD9) == TRASH_DASH_3);
    check_retired_rom("racknes://trash-dash-campaign", "Trash Dash");
    assert(gameForCRC(0x3205B738) == TRASH_DASH);
    check_retired_rom("racknes://trash-dash-menus", "Trash Dash");
    assert(gameForCRC(0xA89DACD2) == TRASH_DASH);
    check_retired_rom("racknes://trash-dash-hints", "Trash Dash");
    check_retired_rom("racknes://trash-dash-cues", "Trash Dash");
    check_retired_rom("racknes://trash-dash-penny", "Trash Dash");
    check_retired_rom("racknes://trash-dash-scenery", "Trash Dash");
    check_retired_rom("racknes://trash-dash-story", "Trash Dash");
    assert(gameForCRC(0xBE2AD410) == TRASH_DASH);
    check_retired_rom("racknes://trash-dash-3-menus", "Trash Dash 3");
    assert(gameForCRC(0xB47F9DA8) == TRASH_DASH_3);
    check_retired_rom("racknes://trash-dash-3-atlas", "Trash Dash 3");
    assert(gameForCRC(0x2874CEFE) == TRASH_DASH_3);
    check_retired_rom("racknes://trash-dash-3-midnight", "Trash Dash 3");
    check_retired_rom("racknes://trash-dash-3-burger", "Trash Dash 3");
    check_retired_rom("racknes://trash-dash-3-sprint", "Trash Dash 3");
    check_retired_rom("racknes://trash-dash-3-roads", "Trash Dash 3");
    assert(gameForCRC(0x15C6D254) == TRASH_DASH_3);
    assert(gameForCRC(0x26A36523) == TRASH_DASH_3);
    check_rom_identity();
    check_output_genie();
    check_bundled_state(bundledROMs[8], "Noise Department", "racknes://noise-department",
                        "demos/noise-department/NoiseDepartment.nes", 0x29938247, 0x06);
    check_bundled_state(bundledROMs[7], "Bit Crusher", "racknes://bit-crusher-flow",
                        "demos/bit-crusher/BitCrusher.nes", 0x9452BA0C, 0x300);
    assert(gameForCRC(0x724B47C1) == BIT_CRUSHER);
    check_synth_genies();
    check_bundled_state(bundledROMs[6], "Chaos Cartridge", "racknes://chaos-cartridge",
                        "demos/chaos-cartridge/ChaosCartridge.nes", 0x79D675C6, 0x68);
    check_bundled_state(bundledROMs[5], "Raster Dreams", "racknes://raster-dreams-score",
                        "demos/raster-dreams/RasterDreams.nes", 0x5C3AC50C, 0x65);
    assert(gameForCRC(0xE1D03BE8) == RASTER_DREAMS);
    assert(gameForCRC(0x65258BA5) == RASTER_DREAMS);
    check_bundled_state(bundledROMs[4], "Radio 1985", "racknes://radio-1985",
                        "demos/radio-1985/Radio1985.nes", 0x66DCBAC3, 0x60);
    check_bundled_state(bundledROMs[3], "Breakbeat Bandit", "racknes://breakbeat-bandit-flow",
                        "demos/breakbeat-bandit/BreakbeatBandit.nes", 0x4CD04D58, 0x30);
    assert(gameForCRC(0x8096F1A8) == BREAKBEAT_BANDIT);
    check_bundled_state(bundledROMs[1], "Pulse Bay", "racknes://pulse-bay",
                        "demos/pulse-bay/PulseBay.nes", 0x3CB3E1C7, 0x400);  // Tape
    assert(gameForCRC(0x966DAA34) == TRASH_DASH_3);
    assert(gameForCRC(0x4B83DDF5) == TRASH_DASH_3);
    check_bundled_state(bundledROMs[9], "Trash Dash 3", "racknes://trash-dash-3-cookie",
                        "demos/trash-dash-3/TrashDash3.nes", 0x1233DE14, 0x700);
    assert(gameForCRC(0xE9365A3A) == TRASH_DASH_3);
    assert(gameForCRC(0xEA0F3429) == TRASH_DASH_3);
    check_bundled_state(bundledROMs[2], "Trash Dash", "racknes://trash-dash-trails",
                        "demos/trash-dash/TrashDash.nes", 0x94F04AEB, 0x05);  // Team lives
    {
        std::unique_ptr<RackNES> module(new RackNES);
        for (int rate : {44100, 48000, 96000, 192000}) {
            for (int clock : {-4, 0, 4}) {
                module->params[RackNES::PARAM_CLOCK].setValue(clock);
                uint64_t total = 0;
                for (int sample = 0; sample < rate; ++sample)
                    total += module->cyclesForSample(rate);
                assert(total == module->getClockSpeed());
            }
        }
        module->params[RackNES::PARAM_CLOCK].setValue(0);
        assert(module->cyclesForSample(48000) == 37);
        assert(module->cyclesForSample(96000) == 18);
        assert(module->cyclesForSample(96000) == 19);
    }
    check_live_state();
    check_sram_domains();
    check_sram_mailbox();
    check_sram_files_and_module();
    check_sram_menus();
    check_axrom_module();
    check_mmc2_state();
    check_mmc3_emulator();
    check_mmc1_host();
    {
        std::unique_ptr<RackNES> module(new RackNES);
        // An empty module must serialize without touching uninitialized hardware.
        json_t* initial = module->dataToJson();
        assert(json_object_size(json_object_get(initial, "emulator")) == 0);
        json_decref(initial);
        // Empty SAVE and reset never create a dangling patch reference.
        module->processCV();
        module->params[RackNES::PARAM_SAVE].setValue(1.f);
        module->processCV();
        assert(!module->emulator.has_backup());
        module->onReset();
        json_t* empty = json_object();
        module->dataFromJson(empty);
        assert(!module->emulator.has_backup());
        json_decref(empty);
        // Hold a UI frame while the engine publishes newer frames.
        auto* frame = module->frames[module->writer];
        frame[0] = 73;
        frame[NES::Emulator::SCREEN_BYTES - 1] = 29;
        module->publishScreen();
        const auto* held = module->readScreen();
        load_rom(*module, "/nonexistent-racknes-regression-fixture.nes");
        assert(module->rom_load_failed_signal);
        assert(module->readScreen() == held);
        for (int i = 1; i <= 20; ++i) {
            module->frames[module->writer][0] = i;
            module->publishScreen();
            assert(held[0] == 73 && held[NES::Emulator::SCREEN_BYTES - 1] == 29);
        }
        assert(module->readScreen()[0] == 20);
        InputGenie genie;
        genie.model = modelInputGenie;
        module->leftExpander.module = &genie;
        auto* writes = static_cast<GenieRequest*>(module->leftExpander.consumerMessage);
        writes->frame = 0;
        auto* message = writes->pairs;
        auto* ram = module->emulator.get_memory_buffer();
        writes->romIdentity = 1;
        message[0] = 0x0046;
        message[1] = ram[0x46] ^ 1;
        module->processExpanders(1);
        assert(message[0] == 0 && ram[0x46] != message[1]);
        writes->romIdentity = module->emulator.rom_identity();
        message[0] = 0x0046;
        message[1] = 2;
        message[2] = 0x07FF;
        message[3] = 255;
        message[4] = 0x0800;
        message[5] = 7;
        message[6] = 0xFFFF;
        message[7] = 7;
        message[8] = 0x0046;
        message[9] = 1;  // A later row wins when addresses coincide.
        module->processExpanders(1);
        assert(ram[0x46] == 1 && ram[0x7FF] == 255);
        for (int row = 0; row < 8; row++) assert(message[2 * row] == 0);
        message[0] = 0x46;
        ram[0x46] = 3;
        module->processExpanders(2);
        assert(ram[0x46] == 3);  // Stale writes cannot replay.
        module.reset();
    }
    std::puts("RackNES: controller state, mapper headers/CHR/AxROM/MMC2/MMC3, IRQs, MMC1 RAM/host, palette/NTSC, snapshots, failed loads, and RAM bounds passed");
}
