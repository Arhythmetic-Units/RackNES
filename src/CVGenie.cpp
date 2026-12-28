// Memory map data from https://datacrystal.romhacking.net
// CV Genie originally developed by Lejandra Matos-Rodríguez (System Delexandra).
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

#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstring>
#include <numeric>
#include <string>

#include "plugin.hpp"
#include "GameMaps.hpp"
#include "theme.hpp"

// ---------------------------------------------------------------------------
// MARK: Module
// ---------------------------------------------------------------------------

/// An Expander Module for reading from and writing to RackNES emulator RAM
/// @tparam INPUTS the number of inputs
/// @tparam OUTPUTS the number of outputs
/// @details
/// INPUTS, OUTPUTS only valid as either <0, 8> or <8, 0>
template <int INPUTS, int OUTPUTS>
struct CVGenie : Module {
    enum ParamIds {
        NUM_PARAMS
    };
    enum InputIds {
        ENUMS(INPUT_MEMVAL, INPUTS),
        NUM_INPUTS
    };
    enum OutputIds {
        ENUMS(OUTPUT_MEMVAL, OUTPUTS),
        NUM_OUTPUTS
    };
    enum LightIds {
        ENUMS(LINK, 2),
        ENUMS(BEND_LINK, 2),
        NUM_LIGHTS
    };

    /// Container for maps of game-specific memory locations
    GameMap gameMap{OUTPUTS != 0};
    /// Engine-owned binding. A manual or legacy selection can precede a ROM.
    uint64_t boundROM = 0;
    /// Engine-owned selections, published atomically for UI labels and menus.
    std::atomic<int> memLoc[8];

    /// A Schmitt Trigger used when a memory location is marked as a boolean
    /// toggle (i.e., with only two valid values)
    dsp::SchmittTrigger cvTrigger[8];
    /// Engine-owned choice of the first (false) or second (true) endpoint.
    bool toggleState[8] = {0, 0, 0, 0, 0, 0, 0, 0};

    /// A row menu request carries its game so stale menus cannot change a new map.
    struct SelectionRequest {
        int game;
        int element;
    };

    /// UI requests are applied on the engine thread; -2 means no pending change.
    std::atomic<int> requestedGame{-2};
    std::atomic<SelectionRequest> requestedElement[8];

    /// Rack flips replies into this module's consumer buffer between samples.
    GenieReply replies[2];
    /// The outer edge only receives Bit Bend commands.
    GenieRequest incoming[2];
    std::atomic<bool> triggerOnChange[8];

    /// A negative byte establishes a fresh baseline on the next valid reply.
    struct ChangeDetector {
        int previous = -1;
        dsp::PulseGenerator pulse;
    };
    ChangeDetector changes[8];

    /// Describe the two byte endpoints in map order, including descending gates.
    static std::string elementDescription(const GameParameter* parameter) {
        if (OUTPUTS) {
            if (!parameter) return "Unassigned: 0 V";
            if (parameter->mapping == Mapping::Pitch) return "1 V/oct, C4 = 0 V";
            return parameter->toggle
                ? string::f("Gate: 10 V at %d, otherwise 0 V", parameter->maximum)
                : string::f("Continuous: %d to %d maps to 0-10 V",
                    parameter->minimum, parameter->maximum);
        }
        if (!parameter) return "Unassigned: no memory writes";
        if (parameter->mapping == Mapping::Gate) return "High at 2 V or above";
        if (parameter->mapping == Mapping::Trigger) return "Rising trigger at 2 V";
        if (parameter->mapping == Mapping::Stepped)
            return string::f("Stepped 0-10 V: %d to %d", parameter->minimum, parameter->maximum);
        return parameter->toggle
            ? string::f("Trigger toggle: %d / %d", parameter->minimum, parameter->maximum)
            : string::f("Continuous 0-10 V: %d to %d", parameter->minimum, parameter->maximum);
    }

    /// Build hover text on the UI thread from published selections and static maps.
    std::string rowDescription(int row) const {
        const auto* parameter = gameMap.getParameter(memLoc[row].load());
        if (!parameter) return elementDescription(nullptr);
        std::string text = parameter->name + "\n" + elementDescription(parameter);
        if (OUTPUTS && triggerOnChange[row].load())
            return parameter->name + "\nByte change: 10 V trigger for 1 ms";
        if (INPUTS && parameter->toggle)
            text += "\nTrigger at 2 V; rearm at 0.1 V or below.";
        return text;
    }

    /// Rack requests port descriptions on hover; no strings change in process().
    struct RowPortInfo : engine::PortInfo {
        std::string getDescription() override {
            return static_cast<CVGenie*>(module)->rowDescription(portId);
        }
    };

    /// Initialize a new CV Genie module.
    CVGenie() {
        config(NUM_PARAMS, NUM_INPUTS, NUM_OUTPUTS, NUM_LIGHTS);
        for (int row = 0; row < INPUTS; row++)
            configInput<RowPortInfo>(INPUT_MEMVAL + row, string::f("Row %d CV", row + 1));
        auto& side = INPUTS ? rightExpander : leftExpander;
        side.producerMessage = &replies[0];
        side.consumerMessage = &replies[1];
        auto& outer = INPUTS ? leftExpander : rightExpander;
        outer.producerMessage = &incoming[0];
        outer.consumerMessage = &incoming[1];
        if (OUTPUTS) {
            for (int row = 0; row < OUTPUTS; row++)
                configOutput<RowPortInfo>(OUTPUT_MEMVAL + row, string::f("Row %d CV", row + 1));
        }
        onReset();
    }

    /// @brief Clear row assignments and their engine-owned trigger state.
    void clearRows() {
        for (int row = 0; row < 8; row++) {
            memLoc[row].store(-1);
            changes[row] = {};
            toggleState[row] = false;
            cvTrigger[row].reset();
        }
    }

    /// @brief Apply a game change on the engine thread, clearing stale rows.
    void selectGame(int id) {
        const int nextGame = GameMap::isValidGame(id) ? id : -1;
        if (gameMap.gameId.load() == nextGame) return;
        clearRows();
        gameMap.setGame(nextGame);
    }

    /// @brief Apply a row selection on the engine thread and reset its toggle.
    void selectElement(int row, int id) {
        if (row < 0 || row >= 8) return;
        const int nextElement = gameMap.getParameter(id) ? id : -1;
        if (memLoc[row].load() == nextElement) return;
        memLoc[row].store(nextElement);
        changes[row] = {};
        toggleState[row] = false;
        cvTrigger[row].reset();
    }

    /// @brief Apply bounded UI requests before building any expander messages.
    void processSelections() {
        const int game = requestedGame.exchange(-2);
        if (game != -2) selectGame(game);
        for (int row = 0; row < 8; row++) {
            const auto request = requestedElement[row].exchange({-1, -2});
            if (request.element != -2 && request.game == gameMap.gameId.load())
                selectElement(row, request.element);
        }
    }

    /// Reset module to initialized state.
    void onReset() final {
        boundROM = 0;
        gameMap.setGame(-1);
        clearRows();
        for (auto& mode : triggerOnChange) mode.store(false);
        requestedGame.store(-2);
        for (auto& request : requestedElement) request.store({-1, -2});
    }

    /// Randomize selections only when a game has available entries.
    void onRandomize() final {
        processSelections();
        const unsigned count = gameMap.getNumCheats();
        if (count == 0) return;
        clearRows();
        for (int row = 0; row < 8; row++)
            selectElement(row, static_cast<int>(random::uniform() * count));
    }

    /// Convert a mapped byte or detect a change between consecutive valid samples.
    float readVoltage(int row, const GameParameter& parameter, uint8_t value, float dt) {
        auto& change = changes[row];
        if (triggerOnChange[row].load()) {
            if (change.previous >= 0 && change.previous != value)
                change.pulse.trigger(0.001f);
            change.previous = value;
            return change.pulse.process(dt) ? 10.f : 0.f;
        }
        change = {};
        if (parameter.mapping == Mapping::Pitch)
            return value ? (value - 60) / 12.f : 0.f;
        if (parameter.toggle) return value == parameter.maximum ? 10.f : 0.f;
        const int span = parameter.maximum - parameter.minimum;
        if (!span) return 0.f;
        return clamp(10.f * (value - parameter.minimum) / span, 0.f, 10.f);
    }

    /// Exchange a request and reply without reading another module's live state.
    void process(const ProcessArgs& args) final {
        auto& side = INPUTS ? rightExpander : leftExpander;
        auto* parent = side.module;
        const bool connected = parent && parent->model == modelRackNES && !parent->isBypassed();
        const auto* reply = static_cast<const GenieReply*>(side.consumerMessage);
        const bool fresh = connected && reply->source == parent->id &&
            reply->frame == args.frame - 1;
        const uint64_t rom = fresh ? reply->romIdentity : 0;
        if (rom && rom != boundROM) {
            // Preserve an explicit preselection or legacy patch on first attachment.
            if (boundROM || gameMap.gameId.load() < 0)
                selectGame(gameForCRC(static_cast<uint32_t>(rom - 1)));
            boundROM = rom;
        }
        processSelections();
        const bool ready = fresh && reply->ready && gameMap.gameId.load() >= 0;
        setGenieLink(&lights[LINK], connected, ready);
        auto& outer = INPUTS ? leftExpander : rightExpander;
        const bool bendReady = fresh && reply->bendReady;
        const auto* bend = acknowledgeBend(outer, INPUTS, id, args.frame, bendReady);
        setGenieLink(&lights[BEND_LINK], bend != nullptr, bendReady);
        if (!connected) {
            for (int row = 0; row < OUTPUTS; row++) {
                changes[row] = {};
                outputs[OUTPUT_MEMVAL + row].setVoltage(0.f);
            }
            return;
        }
        auto& receiver = INPUTS ? parent->leftExpander : parent->rightExpander;
        auto* request = static_cast<GenieRequest*>(receiver.producerMessage);
        if (!request) return;
        // Relay independently of map selection, before either row path.
        request->bend = {};
        if (bend) {
            request->bend = *bend;
            request->bend.source = id;
            request->bend.frame = args.frame;
        }
        request->romIdentity = rom;
        request->source = id;
        request->frame = args.frame;
        request->selected = gameMap.gameId.load() >= 0;
        receiver.messageFlipRequested = true;
        auto* message = request->pairs;
        if (INPUTS) return processInputs(message);
        for (int row = 0; row < OUTPUTS; row++) {
            const auto* parameter = gameMap.getParameter(memLoc[row].load());
            const uint16_t address = parameter ? parameter->address : 0;
            message[2 * row] = address;
            float voltage = 0.f;
            if (ready && address && reply->address[row] == address)
                voltage = readVoltage(row, *parameter, reply->value[row], args.sampleTime);
            else
                changes[row] = {};
            outputs[OUTPUT_MEMVAL + row].setVoltage(voltage);
        }
    }

    /// Produce at most one write per input row.
    void processInputs(uint16_t* message) {
        for (int row = 0; row < 8; row++) {
            // Never replay a previous write when this sample has no event.
            message[2 * row] = 0;
            message[2 * row + 1] = 0;
            const auto* parameter = gameMap.getParameter(memLoc[row].load());
            const float voltage = inputs[INPUT_MEMVAL + row].getVoltage();
            if (!parameter || !inputs[INPUT_MEMVAL + row].isConnected() ||
                !std::isfinite(voltage)) {
                cvTrigger[row].reset();
                continue;
            }
            uint8_t value;
            if (parameter->mapping == Mapping::Gate) {
                value = voltage >= 2.f;
            } else if (parameter->mapping == Mapping::Trigger) {
                if (!cvTrigger[row].process(rescale(voltage, 0.1f, 2.f, 0.f, 1.f)))
                    continue;
                value = 1;
            } else if (parameter->mapping == Mapping::Stepped) {
                const float normalized = clamp(voltage, 0.f, 10.f) / 10.f;
                value = static_cast<uint8_t>(std::round(rescale(normalized, 0.f, 1.f,
                    parameter->minimum, parameter->maximum)));
            } else if (parameter->toggle) {
                if (!cvTrigger[row].process(rescale(voltage, 0.1f, 2.f, 0.f, 1.f)))
                    continue;
                toggleState[row] = !toggleState[row];
                value = toggleState[row] ? parameter->maximum : parameter->minimum;
            } else {
                const float normalized = clamp(voltage, 0.f, 10.f) / 10.f;
                value = static_cast<uint8_t>(rescale(normalized, 0.f, 1.f,
                    parameter->minimum, parameter->maximum));
            }
            message[2 * row] = parameter->address;
            message[2 * row + 1] = value;
        }
    }

    /// Convert the module's state to a JSON object.
    json_t* dataToJson() override {
        processSelections();
        json_t* rootJ = json_object();
        const int game = gameMap.gameId.load();
        json_object_set_new(rootJ, "Game", json_integer(game == RADIO_1985 ? RADIO_PATCH_ID : game));
        if (boundROM)
            json_object_set_new(rootJ, "ROM CRC32", json_integer(boundROM - 1));
        json_t* memLocationsJ = json_array();
        for (int i = 0; i < 8; i++) {
            json_t* locationJ = json_object();
            json_object_set_new(locationJ, "Location", json_integer(memLoc[i].load()));
            if (OUTPUTS)
                json_object_set_new(locationJ, "Trigger On Change", json_boolean(triggerOnChange[i].load()));
            else
                json_object_set_new(locationJ, "Toggle State", json_boolean(toggleState[i]));
            json_array_append_new(memLocationsJ, locationJ);
        }
        json_object_set_new(rootJ, "Memory Locations", memLocationsJ);
        return rootJ;
    }

    /// Restore at most eight valid rows; legacy patches default toggles to false.
    void dataFromJson(json_t* rootJ) override {
        onReset();
        json_t* gameJ = json_object_get(rootJ, "Game");
        if (!json_is_integer(gameJ)) return;
        const json_int_t saved = json_integer_value(gameJ);
        if (saved == RADIO_1985 && saved != RADIO_PATCH_ID) return;
        const json_int_t game = saved == RADIO_PATCH_ID ? RADIO_1985 : saved;
        if (game < (OUTPUTS ? -1 : 0) || game >= NUM_GAMES) return;
        selectGame(static_cast<int>(game));
        json_t* crc = json_object_get(rootJ, "ROM CRC32");
        if (json_is_integer(crc) && json_integer_value(crc) >= 0 &&
            json_integer_value(crc) <= UINT32_MAX)
            boundROM = static_cast<uint64_t>(json_integer_value(crc)) + 1;
        json_t* locationsJ = json_object_get(rootJ, "Memory Locations");
        for (int row = 0; row < 8; row++) {
            json_t* locationJ = json_array_get(locationsJ, row);
            json_t* indexJ = json_object_get(locationJ, "Location");
            if (!json_is_integer(indexJ)) continue;
            const json_int_t index = json_integer_value(indexJ);
            if (OUTPUTS)
                triggerOnChange[row].store(json_is_true(json_object_get(locationJ, "Trigger On Change")));
            if (index < 0 || index >= gameMap.getNumCheats()) continue;
            selectElement(row, static_cast<int>(index));
            toggleState[row] = json_is_true(json_object_get(locationJ, "Toggle State"));
        }
    }

};

// ---------------------------------------------------------------------------
// MARK: Widget
// ---------------------------------------------------------------------------

/// A menu item for selecting a memory location
template <class TModule, int SELECTOR_ID>
struct ElementItem : ui::MenuItem {
    /// the module associated with the menu item
    TModule* module;
    /// the ID of the menu item
    int elementId;
    /// The map shown when this menu was opened.
    int gameId = -1;

    /// Respond to an action on the menu item
    void onAction(const event::Action& e) override {
		module->requestedElement[SELECTOR_ID].store({gameId, elementId});
	}

    /// Associate a module with the menu item
    void setModule(TModule* module) {
        this->module = module;
    }
};

/// An indicator which displays the currently selected memory location
/// On being clicked, spawns a menu containing selectable memory locations
template <class TModule, int SELECTOR_ID>
struct ElementChoice : LedDisplayChoice {
    /// the module associated with the indicator
    TModule* module = nullptr;

    /// Scene-owned hover text, detached when the selector leaves or is removed.
    struct RowTooltip : ui::Tooltip {
        ElementChoice* choice = nullptr;
        ~RowTooltip() override { choice->tooltip = nullptr; }
        void step() override {
            text = choice->module->rowDescription(SELECTOR_ID);
            Tooltip::step();
        }
    };
    RowTooltip* tooltip = nullptr;

    ~ElementChoice() override { destroyTooltip(); }

    /// Remove hover help before opening a menu or deleting this selector.
    void destroyTooltip() {
        if (!tooltip) return;
        if (tooltip->parent) tooltip->parent->removeChild(tooltip);
        delete tooltip;
        tooltip = nullptr;
    }

    void onEnter(const EnterEvent& e) override {
        if (!module || !settings::tooltips || tooltip) return;
        tooltip = new RowTooltip;
        tooltip->choice = this;
        APP->scene->addChild(tooltip);
    }

    void onLeave(const LeaveEvent& e) override { destroyTooltip(); }

    /// Set the module of the indicator
    void setModule(TModule* module) {
        this->module = module;
    }

    /// Respond to an action on the indicator (open the menu)
    void onAction(const event::Action& e) override {
        if (!module) return;
        destroyTooltip();
        /// create the menu
		ui::Menu* menu = createMenu();
        /// add a label to the top of the menu
		menu->addChild(createMenuLabel("Game Element"));
        if (TModule::NUM_OUTPUTS) {
            auto* mode = &module->triggerOnChange[SELECTOR_ID];
            menu->addChild(createBoolMenuItem("Trigger on byte change", "",
                [mode]() { return mode->load(); },
                [mode](bool enabled) { mode->store(enabled); }));
        }
        // Keep labels and requests tied to the map shown when this menu opens.
        const int gameId = module->gameMap.gameId.load();
        GameMap menuMap{TModule::NUM_OUTPUTS != 0};
        menuMap.setGame(gameId);
        for (int i = -1; i < static_cast<int>(menuMap.getNumCheats()); i++) {
            /// create a menu item for a memory location
			ElementItem<TModule, SELECTOR_ID>* item = new ElementItem<TModule, SELECTOR_ID>;
            item->setModule(module);
            item->elementId = i;
            item->gameId = gameId;
            /// set the first menu item to "Unassigned", and the rest to their specified names
			item->text = menuMap.getName(i);
            /// add a checkmark if an item is previously selected
            const auto* parameter = menuMap.getParameter(i);
            item->rightText = parameter ? TModule::elementDescription(parameter) : "";
            if (item->elementId == module->memLoc[SELECTOR_ID].load())
                item->rightText += " " + std::string(CHECKMARK_STRING);
            /// add the item to the menu
			menu->addChild(item);
		}
	}
    void step() override {
        /// Set the indicator's text to the specified name of the currently selected memory location
        /// Set to "Unassigned" if no memory location is selected
        const auto* parameter = module
            ? module->gameMap.getParameter(module->memLoc[SELECTOR_ID].load()) : nullptr;
        text = parameter ? parameter->name : "Unassigned";
        LedDisplayChoice::step();
    }
};

/// An LED display containing an indicator for the currently selected memory location
/// The display's child widget (the indicator) also spawns a selection menu upon being clicked
template <class TModule, int SELECTOR_ID>
struct GenieMemorySelectorWidget : LedDisplay {
    /// the child indicator widget for this display
    ElementChoice<TModule, SELECTOR_ID>* elementChoice;

    /// create the indicator, set its position & size, and set its associated module
    void setModule(TModule* module) {
        if (!module) return;

        Vec pos = Vec(-4, -2);
        elementChoice = createWidget<ElementChoice<TModule, SELECTOR_ID>>(pos);
        elementChoice->box.size = this->box.size;
        elementChoice->setModule(module);
        addChild(elementChoice);
    }
};

/// A menu item for selecting a game
template <class TModule>
struct GameItem : ui::MenuItem {
    /// the module associated with the menu item
    TModule* module;
    /// the ID of the menu item
    GameIds gameId;

    /// Respond to an action on the menu item
    void onAction(const event::Action& e) override {
		module->requestedGame.store(gameId);
	}

    /// Associate a module with the menu item
    void setModule(TModule* module) {
        this->module = module;
    }
};

/// An indicator which displays the currently selected game
/// On being clicked, spawns a menu containing selectable games
template <class TModule>
struct GameChoice : LedDisplayChoice {
    /// the module associated with the indicator
    TModule* module;

    /// associate a module with the indicator
    void setModule(TModule* module) {
        this->module = module;
    }

    /// Respond to an action on the indicator (open the menu)
    void onAction(const event::Action& e) override {
        appendGameItems(createMenu());
    }

    /// Populate the game menu independently of the graphical scene.
    void appendGameItems(ui::Menu* menu) {
        menu->addChild(createMenuLabel("Games"));
        int order[NUM_GAMES];
        std::iota(order, order + NUM_GAMES, 0);
        std::sort(order, order + NUM_GAMES, [](int left, int right) {
            return std::strcmp(games[left].name, games[right].name) < 0;
        });
        for (int id : order) {
            auto* item = new GameItem<TModule>;
            item->setModule(module);
            item->gameId = static_cast<GameIds>(id);
            item->text = games[id].name;
            item->rightText = CHECKMARK(id == module->gameMap.gameId);
            menu->addChild(item);
        }
    }

	void step() override {
        /// Set the indicator's text to the name of the currently selected game
        /// Set to "No Game Selected" if no game is selected
        /// Set to "CV Genie" if the module has not been created (we are in the module browser or library.vcvrack.com)
		text = module ? (module->gameMap.gameId.load() > -1 ? module->gameMap.getGameName(module->gameMap.gameId.load()) : "No Game Selected") : "CV Genie";
	}
};

/// An LED display containing an indicator for the currently selected game
/// The display's child widget (the indicator) also spawns a selection menu upon being clicked
template <class TModule>
struct GenieGameSelectorWidget : LedDisplay {
    /// the child indicator widget for this display
    GameChoice<TModule>* gameChoice;

    /// create the indicator, set its position & size, and set its associated module
    void setModule(TModule* module) {
        if (!module) return;

        Vec pos = Vec(-4, -2);
        gameChoice = createWidget<GameChoice<TModule>>(pos);
        gameChoice->box.size = this->box.size;
        gameChoice->setModule(module);
        addChild(gameChoice);
    }
};

/// The panel path shared by both Genie widgets.
const char GENIE_BASENAME[] = "res/CVGenie";

/// Contrast backing distinguishes outputs in live panels and browser previews.
struct GenieOutputPort : PJ301MPort {
    void draw(const DrawArgs& args) override {
        nvgBeginPath(args.vg);
        nvgRoundedRect(args.vg, -3.f, -3.f, box.size.x + 6.f, box.size.y + 6.f, 4.f);
        nvgFillColor(args.vg, settings::preferDarkPanels ? nvgRGB(220, 220, 220) : nvgRGB(30, 30, 30));
        nvgFill(args.vg);
        PJ301MPort::draw(args);
    }
};

/// Pixel lettering between the map display and the first assignment.
struct GenieLabel : widget::TransparentWidget {
    bool input = false;

    void draw(const DrawArgs& args) override {
        auto vg = args.vg;
        const NVGcolor ink = settings::preferDarkPanels ? nvgRGB(236, 236, 236) : nvgRGB(24, 24, 24);
        // Seven rows of five pixels for I, N, P, U, T and O.
        static const uint8_t glyphs[][7] = {
            {31, 4, 4, 4, 4, 4, 31}, {17, 25, 25, 21, 19, 19, 17},
            {30, 17, 17, 30, 16, 16, 16}, {17, 17, 17, 17, 17, 17, 14},
            {31, 4, 4, 4, 4, 4, 4}, {14, 17, 17, 17, 17, 17, 14}
        };
        static const int in[] = {0, 1, 2, 3, 4};
        static const int out[] = {5, 3, 4, 2, 3, 4};
        const int count = input ? 5 : 6;
        const float start = input ? 74.f : 70.f;
        nvgBeginPath(vg);
        nvgRect(vg, 11, 3, start - 16, 1);
        nvgRect(vg, 185 - start, 3, start - 16, 1);
        for (int i = 0; i < count; i++) {
            const auto* glyph = glyphs[input ? in[i] : out[i]];
            for (int y = 0; y < 7; y++)
                for (int x = 0; x < 5; x++)
                    if (glyph[y] & (16 >> x)) nvgRect(vg, start + 7 * i + x, y, 1, 1);
        }
        nvgFillColor(vg, ink);
        nvgFill(vg);
    }
};

/// Mirror the rows so both banks of cables sit outside the displays.
template <class TModule>
struct GenieWidget : ThemedWidget {
    template <int ROW>
    void addRow(TModule* module, float y) {
        auto* selector = createWidget<GenieMemorySelectorWidget<TModule, ROW>>(Vec(TModule::NUM_OUTPUTS ? 13.f : 66.5895f, y));
        selector->box.size = mm2px(Vec(34.f, 7.809f));
        selector->setModule(module);
        addChild(selector);
        const Vec pos(TModule::NUM_OUTPUTS ? 142.f : 14.007f, ROW == 0 ? 57.397 : y);
        if (TModule::NUM_OUTPUTS)
            addOutput(createOutput<GenieOutputPort>(pos, module, TModule::OUTPUT_MEMVAL + ROW));
        else
            addInput(createInput<PJ301MPort>(pos, module, TModule::INPUT_MEMVAL + ROW));
    }

    explicit GenieWidget(TModule* module) : ThemedWidget(GENIE_BASENAME) {
        setModule(module);
        addChild(createWidget<ScrewSilver>(Vec(15, 0)));
        addChild(createWidget<ScrewSilver>(Vec(box.size.x - 30, 0)));
        addChild(createWidget<ScrewSilver>(Vec(15, 365)));
        addChild(createWidget<ScrewSilver>(Vec(box.size.x - 30, 365)));
        auto* game = createWidget<GenieGameSelectorWidget<TModule>>(Vec(9.507, 22));
        game->box.size = mm2px(Vec(55.f, 7.809f));
        game->setModule(module);
        addChild(game);
        auto* label = createWidget<GenieLabel>(Vec(0, 48));
        label->box.size = Vec(180, 7);
        label->input = TModule::NUM_INPUTS != 0;
        addChild(label);
        const float edge = TModule::NUM_INPUTS ? 171.5f : 0.5f;
        addChild(createLight<GenieLink>(Vec(edge, 46.5f), module, TModule::LINK));
        if (TModule::NUM_INPUTS)
            addChild(createLight<GenieLink>(Vec(0.5f, 46.5f), module, TModule::BEND_LINK));
        else
            addChild(createLight<ReverseLink>(Vec(171.5f, 46.5f), module, TModule::BEND_LINK));
        addRow<0>(module, 58.397);
        addRow<1>(module, 96.842);
        addRow<2>(module, 135.283);
        addRow<3>(module, 173.728);
        addRow<4>(module, 212.173);
        addRow<5>(module, 250.614);
        addRow<6>(module, 289.059);
        addRow<7>(module, 327.504);
    }
};

using InputGenie = CVGenie<8, 0>;
using OutputGenie = CVGenie<0, 8>;
Model* modelInputGenie = createModel<InputGenie, GenieWidget<InputGenie>>("InputGenie");
Model* modelOutputGenie = createModel<OutputGenie, GenieWidget<OutputGenie>>("OutputGenie");
