// A Nintendo Entertainment System (NES) module.
// Copyright 2020 Christian Kauten
//
// This program is free software: you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation, either version 3 of the License, or
// (at your option) any later version.
// This program is distributed in the hope that it will be useful,
// but WITHOUT ANY WARRANTY; without even the implied warranty of
// MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
// GNU General Public License for more details.
// You should have received a copy of the GNU General Public License
// along with this program.  If not, see <http://www.gnu.org/licenses/>.
//

#include <array>
#include <atomic>
#include <chrono>
#include <cstring>
#include <future>
#include <filesystem>
#include <string>
#include <memory>
#include <mutex>
#include <random>
#include <jansson.h>
#include "plugin.hpp"
#include "osdialog.h"
#include "components.hpp"
#include "widget/display.hpp"
#include "nes/emulator.hpp"
#include "theme.hpp"
#include "widget/racknes_panel.hpp"
#include "sram_transfer.hpp"

/// Only these plugin assets have portable patch identifiers.
struct BundledROM {
    const char* name;
    const char* uri;
    const char* file;

    std::string path() const {
        return asset::plugin(plugin_instance, file);
    }
};

static constexpr BundledROM launcherROM = {
    nullptr, "racknes://launcher-v1", "demos/launcher/Launcher.nes"
};

static constexpr BundledROM bundledROMs[] = {
    {"Orbit 16", "racknes://orbit-16", "demos/orbit-16/Orbit16.nes"},
    {"Pulse Bay", "racknes://pulse-bay", "demos/pulse-bay/PulseBay.nes"},
    {"Trash Dash", "racknes://trash-dash-trails", "demos/trash-dash/TrashDash.nes"},
    {"Breakbeat Bandit", "racknes://breakbeat-bandit-flow", "demos/breakbeat-bandit/BreakbeatBandit.nes"},
    {"Radio 1985", "racknes://radio-1985", "demos/radio-1985/Radio1985.nes"},
    {"Raster Dreams", "racknes://raster-dreams-score", "demos/raster-dreams/RasterDreams.nes"},
    {"Chaos Cartridge", "racknes://chaos-cartridge", "demos/chaos-cartridge/ChaosCartridge.nes"},
    {"Bit Crusher", "racknes://bit-crusher-flow", "demos/bit-crusher/BitCrusher.nes"},
    {"Noise Department", "racknes://noise-department", "demos/noise-department/NoiseDepartment.nes"},
    {"Trash Dash 3", "racknes://trash-dash-3-cookie", "demos/trash-dash-3/TrashDash3.nes"},
    launcherROM
};

/// Menu order is independent of the patch registry.
struct ROMMenuEntry {
    const char* name;
    const char* description;
    const char* category;

    /// Only offer titles registered in this build.
    const BundledROM* cartridge() const {
        for (const auto& rom : bundledROMs) {
            if (rom.name && std::strcmp(rom.name, name) == 0) return &rom;
        }
        return nullptr;
    }
};

static constexpr ROMMenuEntry romMenu[] = {
    {"Orbit 16", "Sequencer", "Instruments"},
    {"Pulse Bay", "Synth & looper", "Instruments"},
    {"Bit Crusher", "Drum machine", "Instruments"},
    {"Breakbeat Bandit", "Beat slicer", "Instruments"},
    {"Chaos Cartridge", "Generative CV", "Generative & sound design"},
    {"Noise Department", "Sound effects", "Generative & sound design"},
    {"Radio 1985", "Shortwave radio", "Generative & sound design"},
    {"Raster Dreams", "Audio adventure", "Games & experiences"},
    {"Trash Dash", "Platformer", "Games & experiences"},
    {"Trash Dash 3", "Platformer & jukebox", "Games & experiences"}
};

/// Resolve plugin paths off the engine thread, including file-dialog loads.
static const BundledROM* bundledROMForPath(const std::string& path) {
    if (!plugin_instance) return nullptr;
    if (path == launcherROM.path()) return &launcherROM;
    for (const auto& rom : bundledROMs) {
        if (rom.name && rom.path() == path) return &rom;
    }
    return nullptr;
}

static json_t* cartridgeData(json_t* state) {
    return json_object_get(state, "cartridge");
}

static bool hasPath(json_t* state, const std::string& path) {
    json_t* value = json_object_get(cartridgeData(state), "rom_path");
    return json_is_string(value) && json_string_length(value) == path.size() &&
        path == json_string_value(value);
}

/// Retired programs have incompatible CPU addresses and RAM layouts.
static const BundledROM* replacementROM(json_t* state) {
    static constexpr struct {
        const char* uri;
        const char* title;
    } retired[] = {
        {"racknes://bit-crusher", "Bit Crusher"},
        {"racknes://breakbeat-bandit", "Breakbeat Bandit"},
        {"racknes://raster-dreams", "Raster Dreams"},
        {"racknes://raster-dreams-sonar", "Raster Dreams"},
        {"racknes://trash-dash", "Trash Dash"},
        {"racknes://trash-dash-coop", "Trash Dash"},
        {"racknes://trash-dash-dens", "Trash Dash"},
        {"racknes://trash-dash-wild", "Trash Dash"},
        {"racknes://trash-dash-showtime", "Trash Dash"},
        {"racknes://trash-dash-worlds", "Trash Dash"},
        {"racknes://trash-dash-jukebox", "Trash Dash"},
        {"racknes://trash-dash-mask", "Trash Dash"},
        {"racknes://trash-dash-cv", "Trash Dash"},
        {"racknes://trash-dash-cookie", "Trash Dash"},
        {"racknes://trash-dash-burger", "Trash Dash"},
        {"racknes://trash-dash-sprint", "Trash Dash"},
        {"racknes://trash-dash-3-dens", "Trash Dash 3"},
        {"racknes://trash-dash-3-hints", "Trash Dash 3"},
        {"racknes://trash-dash-3-waypoints", "Trash Dash 3"},
        {"racknes://trash-dash-3-pickup", "Trash Dash 3"},
        {"racknes://trash-dash-3-scoreboard", "Trash Dash 3"},
        {"racknes://trash-dash-campaign", "Trash Dash"},
        {"racknes://trash-dash-menus", "Trash Dash"},
        {"racknes://trash-dash-hints", "Trash Dash"},
        {"racknes://trash-dash-cues", "Trash Dash"},
        {"racknes://trash-dash-penny", "Trash Dash"},
        {"racknes://trash-dash-scenery", "Trash Dash"},
        {"racknes://trash-dash-story", "Trash Dash"},
        {"racknes://trash-dash-3-menus", "Trash Dash 3"},
        {"racknes://trash-dash-3-atlas", "Trash Dash 3"},
        {"racknes://trash-dash-3-midnight", "Trash Dash 3"},
        {"racknes://trash-dash-3-burger", "Trash Dash 3"},
        {"racknes://trash-dash-3-sprint", "Trash Dash 3"},
        {"racknes://trash-dash-3-roads", "Trash Dash 3"},
    };
    for (const auto& entry : retired) {
        if (!hasPath(state, entry.uri)) continue;
        for (const auto& rom : bundledROMs) {
            if (rom.name && std::strcmp(rom.name, entry.title) == 0) return &rom;
        }
    }
    return nullptr;
}

/// a trigger for a button with a CV input.
struct CVButtonTrigger {
    /// the trigger for the button
    dsp::SchmittTrigger buttonTrigger;
    /// the trigger for the CV
    dsp::SchmittTrigger cvTrigger;

    /// Process the input signals.
    ///
    /// @param button the value of the button signal [0, 1]
    /// @param cv the value of the CV signal [-10, 10]
    /// @returns true if either signal crossed a rising edge
    ///
    inline bool process(float button, float cv) {
        bool buttonPress = buttonTrigger.process(button);
        bool cvGate = cvTrigger.process(rescale(cv, 0.1, 2.0f, 0.f, 1.f));
        return buttonPress or cvGate;
    }

    /// Return a boolean determining if either the button or CV gate is high.
    inline bool isHigh() {
        return buttonTrigger.isHigh() or cvTrigger.isHigh();
    }
};

// ---------------------------------------------------------------------------
// MARK: Module
// ---------------------------------------------------------------------------

/// Per-patch physical keys in NES serial order. Escape always exits play.
struct KeyboardMapping {
    int player = 0;
    bool shared = false;
    std::array<int, 8> keys{{
        GLFW_KEY_O, GLFW_KEY_P, GLFW_KEY_RIGHT_SHIFT, GLFW_KEY_ENTER,
        GLFW_KEY_W, GLFW_KEY_S, GLFW_KEY_A, GLFW_KEY_D
    }};

    static bool accepts(int key) {
        return (key >= GLFW_KEY_A && key <= GLFW_KEY_Z) ||
            (key >= GLFW_KEY_0 && key <= GLFW_KEY_9) ||
            (key >= GLFW_KEY_RIGHT && key <= GLFW_KEY_UP) ||
            key == GLFW_KEY_ENTER || key == GLFW_KEY_SPACE ||
            key == GLFW_KEY_LEFT_SHIFT || key == GLFW_KEY_RIGHT_SHIFT;
    }

    /// Swap existing assignments so every button remains playable.
    void assign(int button, int key) {
        for (int& existing : keys) {
            if (existing == key) {
                existing = keys[button];
                break;
            }
        }
        keys[button] = key;
    }

    json_t* toJson() const {
        json_t* settings = json_object();
        json_object_set_new(settings, "player", json_integer(player));
        if (shared) json_object_set_new(settings, "shared", json_true());
        json_t* bindings = json_array();
        for (int key : keys) json_array_append_new(bindings, json_integer(key));
        json_object_set_new(settings, "keys", bindings);
        return settings;
    }

    /// Older patches and invalid or ambiguous bindings use all defaults.
    static KeyboardMapping fromJson(json_t* settings) {
        KeyboardMapping mapping;
        json_t* player = json_object_get(settings, "player");
        json_t* bindings = json_object_get(settings, "keys");
        if (!json_is_integer(player) || json_integer_value(player) < 0 ||
            json_integer_value(player) > 1 || json_array_size(bindings) != 8)
            return {};
        mapping.player = json_integer_value(player);
        mapping.shared = json_is_true(json_object_get(settings, "shared"));
        for (int i = 0; i < 8; ++i) {
            const auto key = json_integer_value(json_array_get(bindings, i));
            if (key < 0 || key > GLFW_KEY_LAST || !accepts(key)) return {};
            for (int j = 0; j < i; ++j)
                if (mapping.keys[j] == key) return {};
            mapping.keys[i] = key;
        }
        return mapping;
    }
};

/// A Nintendo Entertainment System (NES) module.
struct RackNES : Module {
    enum ParamIds {
        PARAM_CLOCK,
        PARAM_CLOCK_ATT,
        ENUMS(PARAM_CH, NES::APU::NUM_CHANNELS),
        PARAM_MIX,
        PARAM_SAVE, PARAM_LOAD, PARAM_HANG, PARAM_RESET,
        PARAM_PLAYER1_A, PARAM_PLAYER1_B, PARAM_PLAYER1_SELECT, PARAM_PLAYER1_START,
        PARAM_PLAYER1_UP, PARAM_PLAYER1_DOWN, PARAM_PLAYER1_LEFT, PARAM_PLAYER1_RIGHT,
        PARAM_PLAYER2_A, PARAM_PLAYER2_B, PARAM_PLAYER2_SELECT, PARAM_PLAYER2_START,
        PARAM_PLAYER2_UP, PARAM_PLAYER2_DOWN, PARAM_PLAYER2_LEFT, PARAM_PLAYER2_RIGHT,
        NUM_PARAMS
    };
    enum InputIds {
        INPUT_PLAYER1_A, INPUT_PLAYER1_B, INPUT_PLAYER1_SELECT, INPUT_PLAYER1_START,
        INPUT_PLAYER1_UP, INPUT_PLAYER1_DOWN, INPUT_PLAYER1_LEFT, INPUT_PLAYER1_RIGHT,
        INPUT_PLAYER2_A, INPUT_PLAYER2_B, INPUT_PLAYER2_SELECT, INPUT_PLAYER2_START,
        INPUT_PLAYER2_UP, INPUT_PLAYER2_DOWN, INPUT_PLAYER2_LEFT, INPUT_PLAYER2_RIGHT,
        INPUT_CLOCK, INPUT_SAVE, INPUT_LOAD, INPUT_HANG, INPUT_RESET,
        NUM_INPUTS
    };
    enum OutputIds {
        OUTPUT_CLOCK,
        ENUMS(OUTPUT_CH, NES::APU::NUM_CHANNELS),
        OUTPUT_MIX,
        NUM_OUTPUTS
    };
    enum LightIds {
        ENUMS(INPUT_LINK, 2),
        ENUMS(OUTPUT_LINK, 2),
        NUM_LIGHTS
    };

    /// Shared service retained by UI actions, never a shared emulator pointer.
    std::shared_ptr<SRAMTransfer> sram = std::make_shared<SRAMTransfer>();

    /// NROM mapper clones reference this original ROM, so it outlives the emulator.
    std::unique_ptr<NES::Cartridge> boot_rom;

    /// the NES emulator
    NES::Emulator emulator;
    /// One frame each for the engine, the UI and the exchange slot. The high
    /// bit marks a new frame for the UI. Only its owner touches a frame.
    static constexpr unsigned READY = 4;
    uint8_t frames[3][NES::Emulator::SCREEN_BYTES] = {};
    unsigned writer = 0;
    unsigned reader = 1;
    std::atomic<unsigned> middle{2};

    NES::CycleScheduler scheduler;

    /// Low byte for Player 1, high byte for Player 2. Only this word
    /// crosses from display events to processCV().
    std::atomic<unsigned> keyboardButtons{0};
    /// Shared by the UI and patch I/O only.
    std::mutex mappingMutex;
    KeyboardMapping mapping;

    KeyboardMapping getMapping() {
        std::lock_guard<std::mutex> lock(mappingMutex);
        return mapping;
    }

    void setMapping(const KeyboardMapping& value) {
        std::lock_guard<std::mutex> lock(mappingMutex);
        mapping = value;
        keyboardButtons.store(0, std::memory_order_relaxed);
    }

    /// Keep lookup and publication together so a patch load cannot clear
    /// the old mapping just before a press is published against it.
    bool handleKey(int key, int action) {
        std::lock_guard<std::mutex> lock(mappingMutex);
        // A fixed split layout leaves the user's single-controller bindings intact.
        static constexpr int split[] = {
            GLFW_KEY_F, GLFW_KEY_G, GLFW_KEY_RIGHT_SHIFT, GLFW_KEY_ENTER,
            GLFW_KEY_W, GLFW_KEY_S, GLFW_KEY_A, GLFW_KEY_D,
            GLFW_KEY_K, GLFW_KEY_L, GLFW_KEY_LEFT_SHIFT, GLFW_KEY_SPACE,
            GLFW_KEY_UP, GLFW_KEY_DOWN, GLFW_KEY_LEFT, GLFW_KEY_RIGHT
        };
        const int* keys = mapping.shared ? split : mapping.keys.data();
        const int offset = mapping.shared ? 0 : 8 * mapping.player;
        for (int i = 0; i < (mapping.shared ? 16 : 8); ++i) {
            if (keys[i] != key) continue;
            const unsigned bit = 1u << (offset + i);
            if (action == GLFW_PRESS) keyboardButtons.fetch_or(bit, std::memory_order_relaxed);
            // A key pressed before focus still owes Rack MIDI its release.
            else if (action == GLFW_RELEASE) {
                if (!(keyboardButtons.fetch_and(~bit, std::memory_order_relaxed) & bit)) return false;
            }
            return true;
        }
        return false;
    }

    /// a Schmitt Trigger for handling player 1 button inputs
    CVButtonTrigger player1Triggers[8];
    /// a Schmitt Trigger for handling player 2 button inputs
    CVButtonTrigger player2Triggers[8];

    /// triggers for handling button presses and CV inputs for the save input
    CVButtonTrigger saveButton;
    /// triggers for handling button presses and CV inputs for the load input
    CVButtonTrigger loadButton;
    /// triggers for handling button presses and CV inputs for the hang input
    CVButtonTrigger hangButton;
    /// triggers for handling button presses and CV inputs for the reset input
    CVButtonTrigger resetButton;

    /// UI owns the worker, path and completed requests. The engine only
    /// exchanges prepared cartridges, never paths or futures.
    struct ROMRequest {
        unsigned epoch;
        std::unique_ptr<NES::Cartridge> game;
        const BundledROM* bundled = nullptr;
        uint16_t radioSeed = 0;
        bool valid = false;
    };
    using Request = std::unique_ptr<ROMRequest>;
    std::future<Request> loading;
    /// Publish only installed cartridges. Registry entries have static lifetime.
    std::atomic<const BundledROM*> activeBundledROM{nullptr};
    std::string last_path;
    std::string queued_path;
    std::atomic<unsigned> epoch{0};
    unsigned request_epoch = 0;
    std::atomic<ROMRequest*> pending{nullptr};
    std::atomic<ROMRequest*> retired{nullptr};
    std::atomic<bool> mapper_not_found_signal{false};
    std::atomic<bool> rom_load_failed_signal{false};
    std::atomic<bool> rom_reload_failed_signal{false};

    /// a clock divider for running CV acquisition slower than audio rate
    dsp::ClockDivider cvDivider;

    /// Read requests from Output Genie and writes from Input Genie.
    GenieRequest leftMessages[2];
    GenieRequest rightMessages[2];

    /// Engine owns launcher RAM. The UI consumes only the one-based selection.
    bool isLauncher() const { return activeBundledROM.load() == &launcherROM; }
    std::atomic<unsigned> launch_request{0};
    unsigned held_buttons = 0;
    unsigned suppressed_buttons = 0;

    std::array<uint8_t, 1024> launcher_names{};
    static_assert(sizeof(romMenu) / sizeof(ROMMenuEntry) <= 28,
                  "Launcher RAM holds 28 titles and four wraparound rows");
    std::array<const BundledROM*, 28> titles{};
    unsigned title_count = 0;

    /// Center each ASCII title and repeat two rows at each end for scrolling.
    void prepareLauncher() {
        boot_rom.reset(emulator.prepare_game(launcherROM.path()));
        for (const auto& entry : romMenu) {
            if (const auto* rom = entry.cartridge()) titles[title_count++] = rom;
        }
        if (!title_count) return;
        for (unsigned i = 0; i < title_count + 4; ++i) {
            const auto* name = titles[(i + 2 * title_count - 2) % title_count]->name;
            auto* row = launcher_names.data() + i * 32;
            unsigned length = 0;
            while (length < 20 && name[length]) ++length;
            row += (20 - length) / 2;
            for (unsigned j = 0; j < length; ++j) {
                const char c = name[j];
                row[j] = c >= 'a' && c <= 'z' ? c - 'a' + 'A' : c;
            }
        }
    }

    /// Refresh the catalog after installation or snapshot restore.
    void populateLauncher() {
        auto* ram = emulator.get_memory_buffer();
        ram[0x3fe] = title_count;
        ram[0x3ff] = 0;
        std::memcpy(ram + 0x400, launcher_names.data(), launcher_names.size());
    }

    /// Rack restores patch data before adding the module to the engine.
    void onAdd(const AddEvent&) override {
        if (!plugin_instance || epoch.load() || emulator.has_game()) return;
        bootLauncher();
    }

    /// Initialize can run repeatedly under the engine lock. Avoid disk access.
    void bootLauncher() {
        if (!boot_rom) {
            rom_load_failed_signal = true;
            return;
        }
        std::unique_ptr<NES::Cartridge> game(boot_rom->clone());
        game->saved_mapper.reset(game->get_mapper()->clone());
        delete emulator.install_game(game.release());
        std::memset(emulator.get_memory_buffer(), 0, 0x800);
        emulator.set_controllers(0, 0);
        activeBundledROM.store(&launcherROM);
        populateLauncher();
        sram->publish(emulator);
    }

    /// Initialize a new Nintendo Entertainment System (NES) module.
    RackNES() {
        config(NUM_PARAMS, NUM_INPUTS, NUM_OUTPUTS, NUM_LIGHTS);
        configParam(PARAM_CLOCK, -4.f, 4.f, 0.f, "Clock Speed", " MHz", 2.f, NES::CLOCK_RATE / 1000000.f);
        configParam(PARAM_CLOCK_ATT, -1.f, 1.f, 0.f, "Clock Speed CV Attenuverter", "%", 0.f, 100.f);
        configParam(PARAM_CH + 0, 0.f, 2.f, 1.f, "Square 1 Volume", "%", 0.f, 100.f);
        configParam(PARAM_CH + 1, 0.f, 2.f, 1.f, "Square 2 Volume", "%", 0.f, 100.f);
        configParam(PARAM_CH + 2, 0.f, 2.f, 1.f, "Triangle Volume", "%", 0.f, 100.f);
        configParam(PARAM_CH + 3, 0.f, 2.f, 1.f, "Noise Volume", "%",    0.f, 100.f);
        configParam(PARAM_CH + 4, 0.f, 2.f, 1.f, "DMC Volume", "%",      0.f, 100.f);
        configParam(PARAM_MIX,    0.f, 2.f, 1.f, "Mix Volume", "%",      0.f, 100.f);
        configButton(PARAM_SAVE,           "Save State");
        configButton(PARAM_LOAD,           "Load State");
        configButton(PARAM_HANG,           "Hang Emulation");
        configButton(PARAM_RESET,          "Reset NES");
        configButton(PARAM_PLAYER1_A,      "Player 1 A");
        configButton(PARAM_PLAYER1_B,      "Player 1 B");
        configButton(PARAM_PLAYER1_SELECT, "Player 1 Select");
        configButton(PARAM_PLAYER1_START,  "Player 1 Start");
        configButton(PARAM_PLAYER1_UP,     "Player 1 Up");
        configButton(PARAM_PLAYER1_DOWN,   "Player 1 Down");
        configButton(PARAM_PLAYER1_LEFT,   "Player 1 Left");
        configButton(PARAM_PLAYER1_RIGHT,  "Player 1 Right");
        configButton(PARAM_PLAYER2_A,      "Player 2 A");
        configButton(PARAM_PLAYER2_B,      "Player 2 B");
        configButton(PARAM_PLAYER2_SELECT, "Player 2 Select");
        configButton(PARAM_PLAYER2_START,  "Player 2 Start");
        configButton(PARAM_PLAYER2_UP,     "Player 2 Up");
        configButton(PARAM_PLAYER2_DOWN,   "Player 2 Down");
        configButton(PARAM_PLAYER2_LEFT,   "Player 2 Left");
        configButton(PARAM_PLAYER2_RIGHT,  "Player 2 Right");
        // Configure metadata for the input and output ports
        configInput(INPUT_PLAYER1_A,       "Player 1 \"A\" gate");
        configInput(INPUT_PLAYER1_B,       "Player 1 \"B\" gate");
        configInput(INPUT_PLAYER1_SELECT,  "Player 1 \"Select\" gate");
        configInput(INPUT_PLAYER1_START,   "Player 1 \"Start\" gate");
        configInput(INPUT_PLAYER1_UP,      "Player 1 \"Up\" gate");
        configInput(INPUT_PLAYER1_DOWN,    "Player 1 \"Down\" gate");
        configInput(INPUT_PLAYER1_LEFT,    "Player 1 \"Left\" gate");
        configInput(INPUT_PLAYER1_RIGHT,   "Player 1 \"Right\" gate");
        configInput(INPUT_PLAYER2_A,       "Player 2 \"A\" gate");
        configInput(INPUT_PLAYER2_B,       "Player 2 \"B\" gate");
        configInput(INPUT_PLAYER2_SELECT,  "Player 2 \"Select\" gate");
        configInput(INPUT_PLAYER2_START,   "Player 2 \"Start\" gate");
        configInput(INPUT_PLAYER2_UP,      "Player 2 \"Up\" gate");
        configInput(INPUT_PLAYER2_DOWN,    "Player 2 \"Down\" gate");
        configInput(INPUT_PLAYER2_LEFT,    "Player 2 \"Left\" gate");
        configInput(INPUT_PLAYER2_RIGHT,   "Player 2 \"Right\" gate");
        configInput(INPUT_CLOCK,           "CPU clock speed");
        configInput(INPUT_SAVE,            "Save state trigger");
        configInput(INPUT_LOAD,            "Load state trigger");
        configInput(INPUT_HANG,            "Hang gate");
        configInput(INPUT_RESET,           "Reset trigger");
        configOutput(OUTPUT_CLOCK,         "Frame clock")->description =
            "0/10 V frame-counter clock; follows emulation speed.";
        configOutput(OUTPUT_CH + 0,        "Square voice 1");
        configOutput(OUTPUT_CH + 1,        "Square voice 2");
        configOutput(OUTPUT_CH + 2,        "Triangle voice");
        configOutput(OUTPUT_CH + 3,        "Noise voice");
        configOutput(OUTPUT_CH + 4,        "DMC sample voice");
        configOutput(OUTPUT_MIX,           "Audio mix");
        for (std::size_t channel = 0; channel < NES::APU::NUM_CHANNELS; channel++) {
            getOutputInfo(OUTPUT_CH + channel)->description =
                "Connecting this voice removes it from the mix.";
        }
        getOutputInfo(OUTPUT_MIX)->description =
            "Sum of voices whose individual outputs are not connected.";
        // set the division for the CV processing
        cvDivider.setDivision(16);
        // set the emulator's clock rate to the Rack rate
        emulator.set_clock_rate(768000);
        emulator.set_sample_rate(APP->engine->getSampleRate());
        if (plugin_instance) prepareLauncher();
        // initialize expander messages
        leftExpander.producerMessage = &leftMessages[0];
        leftExpander.consumerMessage = &leftMessages[1];
        rightExpander.producerMessage = &rightMessages[0];
        rightExpander.consumerMessage = &rightMessages[1];
    }

    ~RackNES() override {
        sram->close();
        if (loading.valid()) loading.wait();
        delete pending.exchange(nullptr);
        delete retired.exchange(nullptr);
    }

    /// Publish cancellation before lifecycle work can overlap a UI file commit.
    void invalidateSRAM() {
        emulator.invalidate_sram_requests();
        sram->publish(emulator);
    }

    /// UI only. Coalesce rapid drops without waiting for an older read.
    void requestROM(const std::string& path) {
        launch_request.store(0);
        request_epoch = epoch.load();
        if (loading.valid()) {
            queued_path = path;
            return;
        }
        const unsigned generation = request_epoch;
        try {
            loading = std::async(std::launch::async, [this, path, generation]() {
                Request result(new ROMRequest);
                result->epoch = generation;
                result->valid = NES::Cartridge::is_valid_rom(path);
                if (result->valid) result->game.reset(emulator.prepare_game(path));
                if (result->game && result->game->get_payload_crc() == 0x66DCBAC3)
                    result->radioSeed = static_cast<uint16_t>(std::random_device{}() | 1u);
                return result;
            });
        } catch (const std::exception&) {
            rom_load_failed_signal = true;
        }
    }

    /// UI only. Reclaim old ROMs here, including superseded requests.
    void pollROM() {
        delete retired.exchange(nullptr);
        const unsigned selection = launch_request.exchange(0);
        if (selection && selection <= title_count && !loading.valid() && !pending.load())
            requestROM(titles[selection - 1]->path());
        if (!loading.valid() || loading.wait_for(std::chrono::seconds(0)) !=
            std::future_status::ready) return;
        Request result;
        try {
            result = loading.get();
        } catch (const std::exception&) {
            rom_load_failed_signal = true;
        }
        if (request_epoch != epoch.load()) {
            queued_path.clear();
            return;
        }
        if (!queued_path.empty()) {
            std::string path;
            path.swap(queued_path);
            requestROM(path);
            return;
        }
        if (!result) return;
        if (result->game) {
            last_path = result->game->get_rom_path();
            result->bundled = bundledROMForPath(last_path);
            delete pending.exchange(result.release());
        } else if (result->valid) {
            mapper_not_found_signal = true;
        } else {
            rom_load_failed_signal = true;
        }
    }

    /// Engine only. Leave a second request queued until the UI reclaims
    /// the previous cartridge, even if the module is temporarily hidden.
    void handleNewROM() {
        if (!pending.load() || retired.load()) return;
        auto* request = pending.exchange(nullptr);
        if (!request) return;
        if (request->epoch == epoch.load()) {
            invalidateSRAM();
            auto* previous = emulator.install_game(request->game.release());
            if (isLauncher()) {
                // Main bus RAM otherwise survives a cartridge change.
                std::memset(emulator.get_memory_buffer(), 0, 0x800);
                // A held launch gate must not pause or retrigger the new game.
                suppressed_buttons = held_buttons & 0x0909;
                emulator.set_controllers(0, 0);
            }
            launch_request.store(0);
            activeBundledROM.store(request->bundled);
            if (isLauncher()) populateLauncher();
            // Only fresh Radio 1985 loads receive a seed. Saved games resume
            // the receiver's own generator from RAM.
            if (request->radioSeed) {
                auto* ram = emulator.get_memory_buffer();
                ram[0x300] = static_cast<uint8_t>(request->radioSeed);
                ram[0x301] = static_cast<uint8_t>(request->radioSeed >> 8);
            }
            request->game.reset(previous);
            scheduler = NES::CycleScheduler();
            sram->publish(emulator);
        }
        retired.store(request);
    }

    void publishScreen() { writer = middle.exchange(writer | READY) & ~READY; }

    void copyScreen() {
        if (isLauncher()) {
            auto* ram = emulator.get_memory_buffer();
            if (ram[0x3ff]) {
                launch_request.store(ram[0x3ff]);
                ram[0x3ff] = 0;
            }
        }
        std::memcpy(frames[writer], emulator.get_screen_buffer(), NES::Emulator::SCREEN_BYTES);
        publishScreen();
    }

    /// UI retains ownership until the next successful exchange.
    const uint8_t* readScreen() {
        if (middle.load() & READY) reader = middle.exchange(reader) & ~READY;
        return frames[reader];
    }

    /// Return the clock speed of the NES.
    inline uint64_t getClockSpeed() {
        // get the control voltage scaled in [-2, 2]
        auto cv = inputs[INPUT_CLOCK].getVoltage() / 5.f;
        // apply the attenuverter to the CV signal
        cv *= params[PARAM_CLOCK_ATT].getValue();
        // get the parameter in [-4, 4]
        auto param = params[PARAM_CLOCK].getValue();
        // calculate the exponential frequency
        return NES::CLOCK_RATE * powf(2.f, clamp(param + cv, -4.f, 4.f));
    }

    unsigned cyclesForSample(double rate) {
        return scheduler.advance(getClockSpeed(), rate);
    }

    /// Process the inputs from the panel.
    void processCV() {
        // process the hang input for hanging the emulation
        hangButton.process(
            params[PARAM_HANG].getValue(),
            inputs[INPUT_HANG].getVoltage()
        );

        // NOTE: process the save, reset, restore in given order to ensure
        // that when all go high on the same frame, the emulator stays in its
        // current state
        // handle inputs to the save button and CV
        if (saveButton.process(
            params[PARAM_SAVE].getValue(),
            inputs[INPUT_SAVE].getVoltage()
        )) {
            emulator.save();
        }
        // handle inputs to the reset button and CV
        if (resetButton.process(
            params[PARAM_RESET].getValue(),
            inputs[INPUT_RESET].getVoltage()
        )) {
            invalidateSRAM();
            emulator.reset();
            launch_request.store(0);
        }
        // handle inputs to the load button and CV
        if (loadButton.process(
            params[PARAM_LOAD].getValue(),
            inputs[INPUT_LOAD].getVoltage()
        ) && emulator.has_backup()) {
            invalidateSRAM();
            emulator.restore();
            launch_request.store(0);
            if (isLauncher()) populateLauncher();
        }

        sram->publish(emulator);

        // get the controller for both players as a byte where each bit
        // represents the gate signal for whether one of the 8 buttons are
        // held
        NES::NES_Byte player1 = 0;
        NES::NES_Byte player2 = 0;
        // iterate over the buttons
        for (std::size_t button = 0; button < 8; button++) {
            {  // player 1 scope
                // process the voltage with the Schmitt Trigger
                player1Triggers[button].process(
                    params[PARAM_PLAYER1_A + button].getValue(),
                    inputs[INPUT_PLAYER1_A + button].getVoltage()
                );
                // the position for the current button's index
                player1 += player1Triggers[button].isHigh() << button;
            } {  // player 2 scope
                // process the voltage with the Schmitt Trigger
                player2Triggers[button].process(
                    params[PARAM_PLAYER2_A + button].getValue(),
                    inputs[INPUT_PLAYER2_A + button].getVoltage()
                );
                // the position for the current button's index
                player2 += player2Triggers[button].isHigh() << button;
            }
        }
        const unsigned keys = keyboardButtons.load(std::memory_order_relaxed);
        held_buttons = player1 | (static_cast<unsigned>(player2) << 8) | keys;
        suppressed_buttons &= held_buttons;
        const unsigned buttons = held_buttons & ~suppressed_buttons;
        emulator.set_controllers(buttons & 0xff, buttons >> 8);
    }

    /// Consume the previous sample's request and return status to the same side.
    void processGenie(Expander& side, bool writing, int64_t frame) {
        auto* neighbor = side.module;
        const bool connected = neighbor && !neighbor->isBypassed() &&
            neighbor->model == (writing ? modelInputGenie : modelOutputGenie);
        auto* request = static_cast<GenieRequest*>(side.consumerMessage);
        const uint64_t rom = emulator.rom_identity();
        const bool fresh = connected && request->romIdentity == rom &&
            request->source == neighbor->id &&
            request->frame == frame - 1;
        const bool ready = fresh && request->selected && emulator.has_game();
        setGenieLink(&lights[writing ? INPUT_LINK : OUTPUT_LINK], connected, ready);
        if (!connected) return;

        auto& receiver = writing ? neighbor->rightExpander : neighbor->leftExpander;
        auto* reply = static_cast<GenieReply*>(receiver.producerMessage);
        if (!reply) return;
        reply->romIdentity = rom;
        reply->source = id;
        reply->frame = frame;
        reply->ready = ready;
        auto* ram = emulator.get_memory_buffer();
        for (int row = 0; row < 8; row++) {
            const uint16_t address = request->pairs[2 * row];
            const bool valid = fresh && address > 0 && address < 0x800;
            if (writing) {
                if (valid) ram[address] = static_cast<uint8_t>(request->pairs[2 * row + 1]);
                request->pairs[2 * row] = 0;
            } else {
                reply->address[row] = ready && valid ? address : 0;
                reply->value[row] = ready && valid ? ram[address] : 0;
            }
        }
        receiver.messageFlipRequested = true;
    }

    /// Sample after writes and before Hang or CPU stepping.
    void processExpanders(int64_t frame) {
        processGenie(leftExpander, true, frame);
        processGenie(rightExpander, false, frame);
    }

    /// Process a sample.
    void process(const ProcessArgs &args) override {
        handleNewROM();
        // process CV if the CV clock divider is high
        if (cvDivider.process())
            processCV();
        // process expanders at every sample step
        processExpanders(args.frame);

        sram->process(emulator);

        // stop processing if the hang button is high
        if (hangButton.isHigh()) return;

        // run the number of cycles through the NES that are required. pass a
        // callback to copy the screen every time a new frame renders
        const unsigned count = emulator.has_game() ? cyclesForSample(args.sampleRate) : 0;
        for (unsigned i = 0; i < count; ++i)
            emulator.cycle([&]() { copyScreen(); });

        // set the clock output based on the NES frame-rate
        outputs[OUTPUT_CLOCK].setVoltage(10.f * emulator.is_clock_high());
        // create a placeholder for the mix output
        float mix = 0.f;
        // iterate over the synthesis channels on the NES
        for (std::size_t i = 0; i < NES::APU::NUM_CHANNELS; i++) {
            // get the level of the channel from the knob's position
            auto level = params[PARAM_CH + i].getValue();
            // get the voltage for this channel
            auto voltage = level * emulator.get_audio_voltage(i);
            // integrate the voltage to the mix if the channel is not connected
            if (!outputs[OUTPUT_CH + i].isConnected()) mix += voltage;
            // set the output voltage for the channel
            outputs[OUTPUT_CH + i].setVoltage(voltage);
        }
        // set the output voltage for the channel mix
        outputs[OUTPUT_MIX].setVoltage(params[PARAM_MIX].getValue() * mix);
    }

    /// @brief Respond to sample rate of the host environment changing.
    void onSampleRateChange() override {
        emulator.set_sample_rate(APP->engine->getSampleRate());
    }

    /// @brief Respond to the module being reset by the host environment.
    void onReset() override {
        invalidateSRAM();
        emulator.remove_game();
        suppressed_buttons = 0;
        launch_request.store(0);
        activeBundledROM.store(nullptr);
        sram->publish(emulator);
        epoch.fetch_add(1);
        delete pending.exchange(nullptr);
        scheduler = NES::CycleScheduler();
        if (plugin_instance) bootLauncher();
        std::memset(frames[writer], 0, NES::Emulator::SCREEN_BYTES);
        publishScreen();
    }

    // Read before widget construction so legacy patches retain Genie adjacency.
    // Loading a preset into a mounted module must not change its footprint.
    bool compact_panel = false;
    bool panel_mounted = false;

    /// @brief Convert the module's state to a JSON object.
    ///
    /// @returns a pointer to a new json_t object with the module's state
    ///
    json_t* dataToJson() override {
        json_t* rootJ = json_object();
        json_object_set_new(rootJ, "widePanel", json_boolean(!compact_panel));
        json_object_set_new(rootJ, "keyboard", getMapping().toJson());
        json_object_set_new(rootJ, "emulator", emulator.dataToJson());
        if (emulator.has_backup()) json_object_set_new(rootJ, "backup", emulator.backup_json());
        if (!plugin_instance) return rootJ;
        for (const auto& rom : bundledROMs) {
            const auto path = rom.path();
            if (emulator.get_rom_path() != path) continue;
            for (auto key : {"emulator", "backup"}) {
                auto* state = json_object_get(rootJ, key);
                if (hasPath(state, path))
                    json_object_set_new(cartridgeData(state), "rom_path", json_string(rom.uri));
            }
            break;
        }
        return rootJ;
    }

    /// @brief Load the module's state from a JSON object.
    ///
    /// @param rootJ a pointer to a json_t with state data for this module
    ///
    void dataFromJson(json_t* rootJ) override {
        if (!panel_mounted)
            compact_panel = !json_is_true(json_object_get(rootJ, "widePanel"));
        // Keep the caller's JSON untouched, including any saved snapshot.
        std::unique_ptr<json_t, decltype(&json_decref)> resolved(nullptr, json_decref);
        for (const auto& rom : bundledROMs) {
            if (!plugin_instance || !hasPath(json_object_get(rootJ, "emulator"), rom.uri)) continue;
            resolved.reset(json_deep_copy(rootJ));
            if (!resolved) {
                rom_reload_failed_signal = true;
                return;
            }
            rootJ = resolved.get();
            const auto path = rom.path();
            for (auto key : {"emulator", "backup"}) {
                auto* state = json_object_get(rootJ, key);
                if (hasPath(state, rom.uri))
                    json_object_set_new(cartridgeData(state), "rom_path", json_string(path.c_str()));
            }
            break;
        }
        setMapping(KeyboardMapping::fromJson(json_object_get(rootJ, "keyboard")));
        json_t* emulator_data = json_object_get(rootJ, "emulator");
        invalidateSRAM();
        epoch.fetch_add(1);
        delete pending.exchange(nullptr);
        launch_request.store(0);
        suppressed_buttons = 0;
        const auto* replacement = plugin_instance ? replacementROM(emulator_data) : nullptr;
        if (replacement) {
            rom_reload_failed_signal = !emulator.load_game(replacement->path());
            if (!rom_reload_failed_signal) {
                std::memset(emulator.get_memory_buffer(), 0, 0x800);
                activeBundledROM.store(replacement);
                scheduler = NES::CycleScheduler();
            }
            sram->publish(emulator);
            return;
        }
        if (emulator_data && !emulator.dataFromJson(emulator_data)) {
            rom_reload_failed_signal = true;
            sram->publish(emulator);
            return;
        }
        sram->publish(emulator);
        activeBundledROM.store(bundledROMForPath(emulator.get_rom_path()));
        if (isLauncher()) populateLauncher();
        json_t* backup_data = json_object_get(rootJ, "backup");
        const bool restored = emulator.read_backup(backup_data);
        rom_reload_failed_signal = backup_data && !restored &&
            (!json_is_object(backup_data) || json_object_size(backup_data));
    }
};

// ---------------------------------------------------------------------------
// MARK: Widget
// ---------------------------------------------------------------------------

/// Build one submenu, skipping absent titles and empty categories.
static void appendBundledROMs(ui::Menu* menu, RackNES* instance) {
    const char* category = nullptr;
    for (const auto& entry : romMenu) {
        const auto* rom = entry.cartridge();
        if (!rom) continue;
        if (!category || std::strcmp(category, entry.category)) {
            if (category) menu->addChild(new MenuSeparator);
            category = entry.category;
            menu->addChild(createMenuLabel(category));
        }
        menu->addChild(createCheckMenuItem(rom->name, entry.description,
            [instance, rom]() { return instance->activeBundledROM.load() == rom; },
            [instance, rom]() { instance->requestROM(rom->path()); }));
    }
}

/// A menu item for loading ROMs into the emulator.
struct ROMMenuItem : MenuItem {
    /// the module associated with the menu item
    RackNES* module = nullptr;

    /// Respond to an action on the menu item.
    void onAction(const event::Action &e) override {
        if (!module) return;
        // check for a ROM path to use as an existing directory
        auto rom_path = module->last_path;
        // if the ROM path is empty, fall back on the user's home directory
        auto dir = rom_path.empty() ?
            asset::user("") : rack::system::getDirectory(rom_path);
        // filter to for files with a ".nes" or ".NES" extension
        auto filter = osdialog_filters_parse("NES ROM:nes,NES");
        auto path = osdialog_file(OSDIALOG_OPEN, dir.c_str(), NULL, filter);
        osdialog_filters_free(filter);
        if (path) {  // the user selected a path
            module->requestROM(path);
            free(path);
        }
    }
};

/// Dialog and file work stay on the UI thread; only the service is retained.
struct SRAMMenuItem : MenuItem {
    std::shared_ptr<SRAMTransfer> transfer;
    bool importing = false;

    void onAction(const event::Action& e) override {
        if (!transfer || !transfer->begin(importing)) {
            osdialog_message(OSDIALOG_ERROR, OSDIALOG_OK,
                "SRAM transfer busy or cartridge layout unsupported (requires 8192 bytes).");
            return;
        }
        auto filter = osdialog_filters_parse("Raw SRAM:sav,SAV");
        char* path = osdialog_file(importing ? OSDIALOG_OPEN : OSDIALOG_SAVE,
            nullptr, importing ? nullptr : "cartridge.sav", filter);
        osdialog_filters_free(filter);
        if (!path) { transfer->release(); return; }
        const std::string selected(path);
        free(path);
        if (importing && !SRAMFiles::read(selected, *transfer)) {
            transfer->release();
            osdialog_message(OSDIALOG_ERROR, OSDIALOG_OK,
                "Cannot import SRAM: expected exactly 8192 readable bytes. Live RAM and SAVE are unchanged.");
            return;
        }
        transfer->destination = selected;
        transfer->submit();
    }
};

/// Also used by headless checks for empty modules and browser previews.
static void appendSRAMMenu(ui::Menu* menu, std::shared_ptr<SRAMTransfer> transfer) {
    for (bool importing : {true, false}) {
        auto* item = new SRAMMenuItem;
        item->text = importing ? "Import SRAM..." : "Export SRAM...";
        item->importing = importing;
        item->transfer = transfer;
        item->disabled = !item->transfer || !item->transfer->supported() ||
            item->transfer->busy();
        menu->addChild(item);
    }
    menu->addChild(createMenuLabel("SRAM: supported 8 KiB battery RAM only; match ROM revision."));
    menu->addChild(createMenuLabel("Import keeps SAVE; LOAD can undo it. Use game load or NES reset."));
}

/// Rack selects the left-click target and sends it keys before hover and MIDI.
struct PlayDisplay : Display {
    using Display::Display;
    RackNES* instance = nullptr;
    /// Button awaiting a new assignment, or -1 during play.
    int learning = -1;

    static const char* buttonName(int button) {
        static const char* names[] = {"A", "B", "Select", "Start", "Up", "Down", "Left", "Right"};
        return names[button];
    }

    void onButton(const ButtonEvent& e) override {
        if (instance && e.button == GLFW_MOUSE_BUTTON_LEFT && !(e.mods & RACK_MOD_MASK))
            e.consume(this);
    }

    void onDeselect(const DeselectEvent&) override {
        learning = -1;
        if (instance) instance->keyboardButtons.store(0, std::memory_order_relaxed);
    }

    void step() override {
        Display::step();
        if (APP->event->getSelectedWidget() != this) return;
        if (APP->window->win && !glfwGetWindowAttrib(APP->window->win, GLFW_FOCUSED)) {
            APP->event->setSelectedWidget(nullptr);
            return;
        }
        // Right-click opens Rack menus without changing left-click selection.
        if (learning < 0) {
            for (auto* child : APP->scene->children) {
                if (child->isVisible() && dynamic_cast<ui::MenuOverlay*>(child)) {
                    APP->event->setSelectedWidget(nullptr);
                    return;
                }
            }
        }
    }

    void onSelectKey(const SelectKeyEvent& e) override {
        if (!instance) return;
        if (e.key == GLFW_KEY_ESCAPE && e.action == GLFW_PRESS) {
            e.consume(this);
            APP->event->setSelectedWidget(nullptr);
            return;
        }
        const bool shortcut = e.mods & (GLFW_MOD_CONTROL | GLFW_MOD_SUPER | GLFW_MOD_ALT);
        if (shortcut && e.action != GLFW_RELEASE) return;
        if (!KeyboardMapping::accepts(e.key)) return;
        if (learning >= 0) {
            if (e.action == GLFW_PRESS) {
                auto mapping = instance->getMapping();
                mapping.assign(learning, e.key);
                instance->setMapping(mapping);
                learning = -1;
                e.consume(this);
            }
            return;
        }
        if (instance->handleKey(e.key, e.action)) e.consume(this);
    }

    void drawLayer(const DrawArgs& args, int layer) override {
        Display::drawLayer(args, layer);
        if (layer != 1 || !instance || APP->event->getSelectedWidget() != this) return;
        auto* vg = args.vg;
        nvgBeginPath(vg);
        // Keep the stroke concentric with the bezel and its two-pixel inset.
        constexpr float radius = RackNESLayout::BEZEL_RADIUS - RackNESLayout::BEZEL - 1;
        nvgRoundedRect(vg, 1, 1, box.size.x - 2, box.size.y - 2, radius);
        nvgStrokeWidth(vg, 2);
        nvgStrokeColor(vg, nvgRGB(61, 235, 194));
        nvgStroke(vg);
        if (learning < 0) return;
        nvgBeginPath(vg);
        nvgRoundedRectVarying(vg, 2, 2, box.size.x - 4, 28, radius - 1, radius - 1, 0, 0);
        nvgFillColor(vg, nvgRGBA(0, 0, 0, 220));
        nvgFill(vg);
        nvgFontFaceId(vg, APP->window->uiFont->handle);
        nvgFontSize(vg, 14);
        nvgTextAlign(vg, NVG_ALIGN_CENTER | NVG_ALIGN_MIDDLE);
        nvgFillColor(vg, nvgRGB(255, 255, 255));
        const auto prompt = string::f("Press a key for %s (Esc cancels)", buttonName(learning));
        nvgText(vg, box.size.x / 2, 16, prompt.c_str(), nullptr);
    }

    void appendKeyboardMenu(ui::Menu* menu) {
        for (int player = 0; player < 2; ++player) {
            menu->addChild(createCheckMenuItem(string::f("Player %d", player + 1), "",
                [=]() {
                    const auto mapping = instance->getMapping();
                    return !mapping.shared && mapping.player == player;
                },
                [=]() {
                    auto mapping = instance->getMapping();
                    mapping.player = player;
                    mapping.shared = false;
                    instance->setMapping(mapping);
                }));
        }
        menu->addChild(createCheckMenuItem("Two players", "",
            [=]() { return instance->getMapping().shared; },
            [=]() {
                auto layout = instance->getMapping();
                layout.shared = !layout.shared;
                instance->setMapping(layout);
            }));
        const auto mapping = instance->getMapping();
        if (mapping.shared) {
            menu->addChild(createMenuLabel("P1  WASD / F G / Right Shift / Enter"));
            menu->addChild(createMenuLabel("P2  Arrows / K L / Left Shift / Space"));
        } else {
            menu->addChild(createMenuLabel("Choose a button, then press a key"));
        }
        for (int i = 0; !mapping.shared && i < 8; ++i) {
            const int key = mapping.keys[i];
            const std::string label = key == GLFW_KEY_RIGHT_SHIFT ? "Right Shift" :
                key == GLFW_KEY_LEFT_SHIFT ? "Left Shift" : widget::getKeyName(key);
            menu->addChild(createMenuItem(buttonName(i), label, [=]() {
                APP->event->setSelectedWidget(this);
                learning = i;
            }, false, true));
        }
        menu->addChild(createMenuItem("Restore defaults", "", [=]() {
            instance->setMapping(KeyboardMapping{});
        }));
    }
};

/// Render once on the UI thread. Browser widgets share only the finished pixels.
static const uint8_t* launcherPreview() {
    if (!plugin_instance) return nullptr;
    static const auto pixels = []() {
        std::unique_ptr<RackNES> preview(new RackNES);
        preview->emulator.set_sample_rate(48000);
        preview->onAdd({});
        Module::ProcessArgs args = {};
        args.sampleRate = 48000.f;
        args.sampleTime = 1.f / args.sampleRate;
        // Allow a quarter second for the launcher to draw the title and menu.
        for (args.frame = 0; args.frame < 12000; ++args.frame)
            preview->process(args);
        std::unique_ptr<uint8_t[]> frame(new uint8_t[NES::Emulator::SCREEN_BYTES]);
        std::memcpy(frame.get(), preview->readScreen(), NES::Emulator::SCREEN_BYTES);
        return frame;
    }();
    return pixels.get();
}

/// The widget structure that lays out the panel of the module and the UI menus.
struct RackNESWidget : ModuleWidget {
    /// a pointer to the display to render the NES screen to
    PlayDisplay* display = nullptr;

    /// Create a new NES widget for the given NES module.
    ///
    /// @param module the module to create a widget for
    ///
    explicit RackNESWidget(RackNES* module) {
        setModule(module);
        const RackNESLayout layout(module && module->compact_panel);
        if (module) module->panel_mounted = true;
        setPanel(new CachedPanel(new RackNESArtwork(layout)));
        addChild(createLight<GenieLink>(Vec(0.5f, 46.5f), module, RackNES::INPUT_LINK));
        addChild(createLight<GenieLink>(Vec(layout.width - 8.5f, 46.5f), module, RackNES::OUTPUT_LINK));
        display = new PlayDisplay(
            layout.screen.pos, module ? module->readScreen() : launcherPreview(),
            Vec(NES::Emulator::WIDTH, NES::Emulator::HEIGHT), layout.screen.size
        );
        display->instance = module;
        display->is_on = true;
        addChild(display);

        addOutput(createOutputCentered<PJ301MPort>(layout.clock(), module, RackNES::OUTPUT_CLOCK));
        addParam(createParamCentered<Rogan3PSNES>(layout.rate(), module, RackNES::PARAM_CLOCK));
        addParam(createParamCentered<Rogan1PRed>(layout.amount(), module, RackNES::PARAM_CLOCK_ATT));
        addInput(createInputCentered<PJ301MPort>(layout.mod(), module, RackNES::INPUT_CLOCK));
        for (int row = 0; row < 4; ++row) {
            const float y = layout.stateY(row);
            addInput(createInputCentered<PJ301MPort>(
                Vec(layout.bank(1) - 10, y + 3), module, RackNES::INPUT_SAVE + row));
            addParam(createParamCentered<NESSwitchVertical>(
                Vec(layout.bank(1) + 18, y - 2), module, RackNES::PARAM_SAVE + row));
        }

        for (int side = 0; side < 2; ++side) {
            const float x = layout.player(side);
            const float offset = side ? -16 : 16;
            const int input = side ? RackNES::INPUT_PLAYER2_A : RackNES::INPUT_PLAYER1_A;
            const int param = side ? RackNES::PARAM_PLAYER2_A : RackNES::PARAM_PLAYER1_A;
            for (int row = 0; row < 8; ++row) {
                const float y = layout.playerY(row);
                const int button = layout.button(row).offset;
                addInput(createInputCentered<PJ301MPort>(
                    Vec(x + offset, y + 5), module, input + button));
                const Vec center(x - offset, y);
                if (button < 2)
                    addParam(createParamCentered<CKD6_NES_Red>(center, module, param + button));
                else
                    addParam(createParamCentered<CKD6>(center, module, param + button));
            }
            for (int row = 0; row < 3; ++row) {
                const int channel = side * 3 + row;
                const bool mix = channel == NES::APU::NUM_CHANNELS;
                const float y = layout.channelY(row);
                addOutput(createOutputCentered<PJ301MPort>(
                    Vec(layout.bank(side) - 16, y + 3), module,
                    mix ? RackNES::OUTPUT_MIX : RackNES::OUTPUT_CH + channel));
                addParam(createParamCentered<Rogan2PRed>(
                    Vec(layout.bank(side) + 15, y), module,
                    mix ? RackNES::PARAM_MIX : RackNES::PARAM_CH + channel));
            }
        }
    }

    /// Complete acknowledged transfers on the UI, including disk errors.
    void step() override {
        ModuleWidget::step();
        if (!module) return;
        auto* instance = static_cast<RackNES*>(module);
        instance->pollROM();
        display->setPixels(instance->readScreen());
        auto transfer = instance->sram;
        if (!transfer->ready()) return;
        const char* error = nullptr;
        if (transfer->outcome() != SRAMTransfer::Result::Success || !transfer->current())
            error = "SRAM transfer canceled: cartridge was reset, replaced, or restored.";
        else if (!transfer->is_import() && !SRAMFiles::write(transfer->destination, *transfer))
            error = "Cannot export SRAM. The previous destination has been preserved.";
        transfer->release();
        if (error) osdialog_message(OSDIALOG_ERROR, OSDIALOG_OK, error);
    }

    /// Draw the widget in the rack window.
    ///
    /// @param args the draw arguments for this render call
    ///
    void draw(const DrawArgs& args) override {
        // call the super call to get all default behaviors of the superclass
        ModuleWidget::draw(args);
        // make sure the module has been initialized before proceeding. module
        // will be null when viewing the module in the browser
        if (module == nullptr) return;
        // re-scope the module as the RackNES subtype (guaranteed) for signal
        // handling in this UI context
        auto module = static_cast<RackNES*>(this->module);
        // handle signal from module that ROM file has unimplemented mapper
        if (module->mapper_not_found_signal.exchange(false)) {
            static constexpr auto MSG = "ASIC mapper not implemented for ROM!";
            osdialog_message(OSDIALOG_ERROR, OSDIALOG_OK, MSG);
        }
        // handle signal from module that ROM load failed for unknown reason
        if (module->rom_load_failed_signal.exchange(false)) {
            static constexpr auto MSG = "ROM file failed to load!";
            osdialog_message(OSDIALOG_ERROR, OSDIALOG_OK, MSG);
        }
        // handle signal from module that ROM in JSON was not found
        if (module->rom_reload_failed_signal.exchange(false)) {
            static constexpr auto MSG = "Cannot restore patch. Check the ROM path and saved state.";
            osdialog_message(OSDIALOG_ERROR, OSDIALOG_OK, MSG);
        }
    }

    /// Add context items for the module to a menu on the UI.
    ///
    /// @param menu the menu to add the context items to
    ///
    inline void appendContextMenu(ui::Menu* menu) override {
        menu->addChild(new MenuSeparator);
        menu->addChild(construct<ROMMenuItem>(
            &ROMMenuItem::text,
            "Load ROM...",
            &ROMMenuItem::module,
            static_cast<RackNES*>(this->module)
        ));
        auto* instance = static_cast<RackNES*>(module);
        if (instance) {
            menu->addChild(createMenuItem("Return to launcher", "", [instance]() {
                instance->requestROM(launcherROM.path());
            }));
            menu->addChild(createSubmenuItem("Load bundled ROM", "", [instance](ui::Menu* examples) {
                appendBundledROMs(examples, instance);
            }));
        }
        appendSRAMMenu(menu, instance ? instance->sram : nullptr);
        if (instance) menu->addChild(createSubmenuItem("Keyboard", "", [this](ui::Menu* keys) {
            display->appendKeyboardMenu(keys);
        }));
    }

    /// Respond to a path being dropped onto the module.
    ///
    /// @param event the event data for the path drop event
    ///
    inline void onPathDrop(const event::PathDrop& event) override {
        if (module && !event.paths.empty())
            static_cast<RackNES*>(module)->requestROM(event.paths[0]);
    }
};

Model *modelRackNES = createModel<RackNES, RackNESWidget>("RackNES");
