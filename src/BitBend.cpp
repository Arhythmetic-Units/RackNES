// Bit Bend circuit-bending expander.
// Copyright 2026 Arhythmetic Units
// SPDX-License-Identifier: GPL-3.0-or-later

#include <cmath>
#include <string>
#include "components.hpp"
#include "theme.hpp"

struct BitBend : Module {
    enum ParamIds {
        TARGET, ENUMS(BIT, 8), MODE, CHANCE, BURST, BEND, RESTORE, FILTER, NUM_PARAMS
    };
    enum InputIds { CHANCE_CV, BURST_CV, BEND_GATE, RESTORE_GATE, NUM_INPUTS };
    enum LightIds { ENUMS(LEFT_LINK, 2), ENUMS(RIGHT_LINK, 2), NUM_LIGHTS };
    BendStatus replies[2][2];

    /// Independent button and jack edges for Bend and Restore.
    dsp::SchmittTrigger gates[2];
    dsp::BooleanTrigger buttons[2];

    BitBend() {
        config(NUM_PARAMS, NUM_INPUTS, 0, NUM_LIGHTS);
        leftExpander.producerMessage = &replies[0][0];
        leftExpander.consumerMessage = &replies[0][1];
        rightExpander.producerMessage = &replies[1][0];
        rightExpander.consumerMessage = &replies[1][1];
        configSwitch(TARGET, 0, 4, 0, "Target",
            {"Video RAM", "Palette RAM", "Sprite RAM", "CPU RAM", "APU writes"});
        for (int i = 0; i < 8; ++i)
            configSwitch(BIT + i, 0, 1, (0x25 >> i) & 1, string::f("Bit %d", i), {"Off", "On"});
        configSwitch(MODE, 0, 2, 0, "Operation", {"Flip", "Force 0", "Force 1"});
        configParam(CHANCE, 0, 100, 75, "Chance", "%");
        configParam(BURST, 1, 32, 8, "Burst", " bytes")->snapEnabled = true;
        configButton(BEND, "Bend");
        configButton(RESTORE, "Restore RackNES SAVE");
        configSwitch(FILTER, 0, 4, 0, "NTSC filter",
            {"Composite", "S-Video", "RGB", "Monochrome", "Color bleed"});
        configInput(CHANCE_CV, "Chance (+10 V adds 100%)");
        configInput(BURST_CV, "Burst (+10 V adds 31 bytes)");
        configInput(BEND_GATE, "Bend trigger");
        configInput(RESTORE_GATE, "Restore trigger");
    }

    /// Process both edges even when one is already active.
    bool triggered(int index) {
        const bool button = buttons[index].process(params[BEND + index].getValue() >= 0.5f);
        const bool gate = gates[index].process(inputs[BEND_GATE + index].getVoltage(), 0.1f, 2.f);
        return button || gate;
    }

    /// One full knob range per 10 V.
    float modulation(int input) {
        const float volts = inputs[input].getVoltage();
        return std::isfinite(volts) ? clamp(volts, -10.f, 10.f) / 10.f : 0.f;
    }

    void process(const ProcessArgs& args) override {
        const bool bend = triggered(0);
        const bool restore = triggered(1);
        // Only the outward-facing Genie port owns a request buffer.
        // Prefer the chain to our right if placed between two systems.
        auto* right = rightExpander.module;
        auto* left = leftExpander.module;
        Expander* receiver = nullptr;
        if (right && !right->isBypassed() &&
            (right->model == modelRackNES || right->model == modelInputGenie))
            receiver = &right->leftExpander;
        else if (left && !left->isBypassed() &&
                 (left->model == modelRackNES || left->model == modelOutputGenie))
            receiver = &left->rightExpander;
        const bool toRight = right && receiver == &right->leftExpander;
        auto& side = toRight ? rightExpander : leftExpander;
        const auto& status = *static_cast<const BendStatus*>(side.consumerMessage);
        const bool fresh = receiver && status.source == side.module->id &&
            status.frame == args.frame - 1;
        setGenieLink(&lights[LEFT_LINK], fresh && !toRight, status.ready);
        setGenieLink(&lights[RIGHT_LINK], fresh && toRight, status.ready);
        if (!receiver) return;
        auto* request = static_cast<GenieRequest*>(receiver->producerMessage);
        if (!request) return;
        *request = {};
        auto& message = request->bend;
        message.frame = args.frame;
        message.source = id;
        message.filter = static_cast<unsigned>(params[FILTER].getValue());
        message.restore = restore;
        if (bend && !restore) {
            const float chance = params[CHANCE].getValue() / 100.f + modulation(CHANCE_CV);
            if (chance >= 1.f || (chance > 0.f && random::uniform() < chance)) {
                auto& burst = message.burst;
                burst.target = static_cast<int>(params[TARGET].getValue());
                burst.operation = static_cast<int>(params[MODE].getValue());
                for (int i = 0; i < 8; ++i)
                    if (params[BIT + i].getValue() >= 0.5f) burst.mask |= 1 << i;
                burst.count = static_cast<int>(std::round(clamp(
                    params[BURST].getValue() + 31.f * modulation(BURST_CV), 1.f, 32.f)));
                burst.start = random::u32();
            }
        }
        receiver->messageFlipRequested = true;
    }
};

namespace {
/// Render panel text using Rack's own UI font in both themes.
void bendLabel(NVGcontext* vg, float x, float y, const std::string& text,
               float size, NVGcolor color) {
    nvgFontFaceId(vg, APP->window->uiFont->handle);
    nvgFontSize(vg, size);
    nvgTextAlign(vg, NVG_ALIGN_CENTER | NVG_ALIGN_MIDDLE);
    nvgFillColor(vg, color);
    nvgText(vg, x, y, text.c_str(), nullptr);
}

void bendKey(NVGcontext* vg, float x, float width, float height,
             const std::string& text, bool active) {
    nvgBeginPath(vg);
    nvgRoundedRect(vg, x, 0, width, height, 2);
    nvgFillColor(vg, active ? nvgRGB(235, 38, 22) : nvgRGB(38, 38, 38));
    nvgFill(vg);
    bendLabel(vg, x + width / 2, height / 2, text, 10, nvgRGB(255, 255, 255));
}

struct BitKey : app::Switch {
    BitKey() { box.size = Vec(17, 19); }
    void draw(const DrawArgs& args) override {
        const int bit = paramId - BitBend::BIT;
        const bool active = module ? module->params[paramId].getValue() >= 0.5f : (0x25 >> bit) & 1;
        bendKey(args.vg, 0, 17, 19, std::to_string(bit), active);
    }
};

/// Select discrete values with a menu or three directly clickable segments.
struct BendChoice : app::ParamWidget {
    BendChoice() { box.size = Vec(160, 22); }

    void select(int value) {
        auto* quantity = getParamQuantity();
        if (!quantity || quantity->getValue() == value) return;
        auto* change = new history::ParamChange;
        change->name = "select Bit Bend setting";
        change->moduleId = module->id;
        change->paramId = paramId;
        change->oldValue = quantity->getValue();
        change->newValue = value;
        quantity->setValue(value);
        APP->history->push(change);
    }

    void onButton(const ButtonEvent& e) override {
        if (!module || e.button != GLFW_MOUSE_BUTTON_LEFT || e.action != GLFW_PRESS)
            return ParamWidget::onButton(e);
        e.consume(this);
        if (paramId == BitBend::MODE)
            return select(clamp(static_cast<int>(e.pos.x / 54), 0, 2));
        auto* menu = createMenu();
        auto* q = static_cast<engine::SwitchQuantity*>(getParamQuantity());
        for (int i = 0; i < static_cast<int>(q->labels.size()); ++i)
            menu->addChild(createMenuItem(q->labels[i], CHECKMARK(q->getValue() == i),
                [this, i]() { select(i); }));
    }

    void draw(const DrawArgs& args) override {
        auto* q = getParamQuantity();
        if (paramId == BitBend::MODE) {
            const int mode = q ? static_cast<int>(q->getValue()) : 0;
            static const char* names[] = {"FLIP", "FORCE 0", "FORCE 1"};
            for (int i = 0; i < 3; ++i)
                bendKey(args.vg, 54 * i, 52, 22, names[i], mode == i);
            return;
        }
        const bool video = paramId == BitBend::FILTER;
        const std::string label = q ? q->getDisplayValueString()
            : (video ? "Composite" : "Video RAM");
        bendLabel(args.vg, 80, 11, (video ? "NTSC   " : "") + label, 12, nvgRGB(255, 210, 0));
    }
};

struct BendLabels : TransparentWidget {
    BitBend* module = nullptr;
    void draw(const DrawArgs& args) override {
        const auto ink = settings::preferDarkPanels ? nvgRGB(245, 245, 245) : nvgRGB(20, 20, 20);
        bendLabel(args.vg, 90, 11, "BIT BEND", 16, ink);
        bendLabel(args.vg, 90, 59, "BIT MASK", 10, ink);
        bendLabel(args.vg, 49, 143, "CHANCE", 11, ink);
        bendLabel(args.vg, 131, 143, "BURST", 11, ink);
        const float chance = module ? module->params[BitBend::CHANCE].getValue() : 75.f;
        const float burst = module ? module->params[BitBend::BURST].getValue() : 8.f;
        bendLabel(args.vg, 49, 207, string::f("%.0f%%", chance), 10, ink);
        bendLabel(args.vg, 131, 207, string::f("%.0f bytes", burst), 10, ink);
        bendLabel(args.vg, 49, 266, "BEND", 11, ink);
        bendLabel(args.vg, 131, 266, "RESTORE", 11, ink);
        bendLabel(args.vg, 90, 370, "Arhythmetic Units", 11, ink);
    }
};
}  // namespace

struct BitBendWidget : ThemedWidget {
    explicit BitBendWidget(BitBend* module) : ThemedWidget("res/BitBend") {
        setModule(module);
        for (float x : {22.5f, 157.5f})
            for (float y : {7.5f, 372.5f})
                addChild(createWidgetCentered<ScrewSilver>(Vec(x, y)));
        addChild(createLight<ReverseLink>(Vec(0.5f, 46.5f), module, BitBend::LEFT_LINK));
        addChild(createLight<GenieLink>(Vec(171.5f, 46.5f), module, BitBend::RIGHT_LINK));
        auto* labels = new BendLabels;
        labels->module = module;
        labels->box.size = box.size;
        addChild(labels);
        addParam(createParam<BendChoice>(Vec(10, 22), module, BitBend::TARGET));
        for (int i = 0; i < 8; ++i)
            addParam(createParam<BitKey>(Vec(11.5f + 20 * i, 69), module, BitBend::BIT + 7 - i));
        addParam(createParam<BendChoice>(Vec(10, 103), module, BitBend::MODE));
        for (int i = 0; i < 2; ++i) {
            const float x = 49 + i * 82;
            auto* knob = createParamCentered<Rogan2PRed>(Vec(x, 175), module, BitBend::CHANCE + i);
            knob->snap = i == 1;
            addParam(knob);
            addInput(createInputCentered<PJ301MPort>(Vec(x, 232), module, BitBend::CHANCE_CV + i));
            addInput(createInputCentered<PJ301MPort>(Vec(x + 17, 294), module, BitBend::BEND_GATE + i));
        }
        addParam(createParamCentered<CKD6_NES_Red>(Vec(32, 294), module, BitBend::BEND));
        addParam(createParamCentered<CKD6>(Vec(114, 294), module, BitBend::RESTORE));
        addParam(createParam<BendChoice>(Vec(10, 328), module, BitBend::FILTER));
    }
};

Model* modelBitBend = createModel<BitBend, BitBendWidget>("BitBend");
