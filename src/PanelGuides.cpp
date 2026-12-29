// Passive RackNES and CV Genie reference panels.
// Copyright 2026 Arhythmetic Units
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

#include <cmath>
#include <initializer_list>
#include "plugin.hpp"
#include "theme.hpp"

namespace {

/// Drawing primitives in Rack pixels, valid only during the cached draw pass.
struct Guide {
    NVGcontext* vg;
    const PanelArtwork::Palette& c;
    const NVGcolor accent;

    Guide(NVGcontext* vg, const PanelArtwork::Palette& colors, const char* wordmark) :
        vg(vg), c(colors), accent(c.dark ? nvgRGB(255, 87, 77) : nvgRGB(193, 24, 22)) {
        auto logo = APP->window->loadSvg(asset::plugin(plugin_instance, wordmark));
        if (logo) {
            nvgSave(vg);
            nvgTranslate(vg, 17, 10);
            const float scale = 106 / logo->getSize().x;
            nvgScale(vg, scale, scale);
            logo->draw(vg);
            nvgRestore(vg);
        }
        text(189, 18, "PANEL GUIDE", 15);
        line({{254, 18}, {495, 18}, {495, 12}, {506, 12}, {506, 24}, {517, 24}, {517, 12},
              {528, 12}, {528, 18}, {560, 18}}, accent);
        text(636, 18, "ARHYTHMETIC UNITS", 12);
    }

    void text(float x, float y, const char* value, float size = 12) const {
        PanelArtwork::label(vg, x, y, value, size, c.ink);
    }

    void tile(float x, float y, float w, float h, NVGcolor fill) const {
        nvgBeginPath(vg);
        nvgRoundedRect(vg, x, y, w, h, 2);
        nvgFillColor(vg, fill);
        nvgFill(vg);
    }

    void heading(float x, float y, float width, const char* title) const {
        tile(x, y, width, 21, c.ink);
        PanelArtwork::label(vg, x + width / 2, y + 10, title, 13, c.base);
    }

    void line(std::initializer_list<Vec> points, NVGcolor color) const {
        nvgBeginPath(vg);
        nvgMoveTo(vg, points.begin()->x, points.begin()->y);
        for (auto p = points.begin() + 1; p != points.end(); ++p)
            nvgLineTo(vg, p->x, p->y);
        nvgStrokeWidth(vg, 1.3f);
        nvgStrokeColor(vg, color);
        nvgStroke(vg);
    }

    void dot(float x, float y, float radius, NVGcolor color) const {
        nvgBeginPath(vg);
        nvgCircle(vg, x, y, radius);
        nvgFillColor(vg, color);
        nvgFill(vg);
    }

    void jack(float x, float y, float radius = 5) const {
        dot(x, y, radius, c.ink);
        dot(x, y, radius * .72f, c.base);
        dot(x, y, radius * .46f, c.ink);
    }

    void pulse(float x, float y, float width) const {
        line({{x, y}, {x + 6, y}, {x + 6, y - 10},
              {x + 6 + width, y - 10}, {x + 6 + width, y}, {x + 32, y}}, accent);
    }
};

/// The illustration uses the screen for the default single-player bindings.
void drawConsole(const Guide& g) {
    const auto& c = g.c;
    g.text(360, 49, "CONTROLLER GATES", 13);
    g.text(360, 64, "2 V press    /    0.1 V re-arm", 11);
    for (int side = 0; side < 2; ++side) {
        const float x = side ? 499 : 221;
        const float sign = side ? -1 : 1;
        g.text(x, 58, side ? "P2" : "P1");
        g.tile(x - 15, 74, 30, 166, c.ink);
        for (int row = 0; row < 8; ++row) {
            const float y = 85 + 20.5f * row;
            g.tile(x - 13, y - 9, 26, 18, c.surface);
            g.dot(x - 6 * sign, y, 5, row >= 6 ? c.red : c.ink);
            g.jack(x + 6 * sign, y, 4.5f);
        }
        const float bank = x + 35 * sign;
        PanelArtwork::field(g.vg, bank - 16, 74, 32, 166, 3, c.surface, c.edge);
        for (int row = 0; row < 3; ++row) {
            const float y = 181 + row * 23;
            g.jack(bank - 7, y);
            g.dot(bank + 7, y, 6, c.red);
            g.line({{bank + 7, y - 6}, {bank + 7, y - 2}}, c.white);
        }
        g.line({{bank, 240}, {bank, 260}}, g.accent);
        g.dot(bank, 260, 2.5f, g.accent);
    }
    g.line({{178, 87}, {191, 87}, {191, 36}, {256, 36}, {256, 86}}, g.accent);
    g.jack(256, 93);
    g.dot(256, 115, 10, c.ink);
    g.dot(256, 109, 2, c.base);
    g.dot(256, 137, 7, c.red);
    g.jack(256, 158);
    g.line({{542, 87}, {529, 87}, {529, 36}, {457, 36}, {457, 80}}, g.accent);
    for (int row = 0; row < 4; ++row) {
        const float y = 87 + row * 23;
        g.jack(457, y);
        g.tile(468, y - 6, 5, 12, c.ink);
    }
    g.tile(276, 74, 168, 166, c.black);
    auto key = [&](float x, float y, float width, const char* name) {
        g.tile(x - width / 2, y - 9, width, 18, c.white);
        PanelArtwork::label(g.vg, x, y, name, 11, c.black);
    };
    auto caption = [&](float x, float y, const char* name) {
        PanelArtwork::label(g.vg, x, y, name, 11, c.white);
    };
    caption(360, 89, "CLICK SCREEN TO PLAY");
    caption(360, 105, "Default keyboard");
    key(316, 126, 20, "W");
    key(293, 148, 20, "A");
    key(316, 148, 20, "S");
    key(339, 148, 20, "D");
    g.dot(385, 131, 12, c.red);
    g.dot(418, 131, 12, c.red);
    caption(385, 131, "P");
    caption(418, 131, "O");
    caption(385, 154, "B");
    caption(418, 154, "A");
    key(319, 178, 65, "R SHIFT");
    key(401, 178, 65, "ENTER");
    caption(319, 199, "SELECT");
    caption(401, 199, "START");
    g.line({{287, 211}, {433, 211}}, c.edge);
    caption(360, 225, "ESC   /   RELEASE KEYS");
}

/// Show requested speed ratios and distinguish held HANG from rising edges.
void drawControls(const Guide& g) {
    g.heading(17, 41, 161, "CLOCK  /  MOD");
    g.text(98, 76, "RATE");
    for (int i = -4; i <= 4; ++i) {
        const Vec direction(std::sin(i * .56f), -std::cos(i * .56f));
        const Vec center(98, 111);
        g.line({center.plus(direction.mult(25)), center.plus(direction.mult(30))}, g.c.ink);
    }
    g.dot(98, 111, 21, g.c.ink);
    g.dot(98, 111, 19, g.c.surface);
    g.dot(98, 97, 3, g.accent);
    g.text(98, 113, "1x", 14);
    g.text(42, 124, "1/16x");
    g.text(152, 124, "16x");
    g.text(98, 146, "CLK   60.10 Hz at 1x");
    g.line({{17, 159}, {178, 159}}, g.c.edge);
    g.text(98, 173, "MOD AT +100%");
    const char* volts[] = {"-5 V", "0 V", "+5 V"};
    const char* rates[] = {"1/2x", "1x", "2x"};
    for (int i = 0; i < 3; ++i) {
        const float x = 46 + i * 52;
        g.text(x, 190, volts[i]);
        g.text(x, 222, rates[i]);
        const float step = 40.f / (1 << i);
        for (float p = x - 20; p < x + 20; p += step)
            g.line({{p, 210}, {p, 200}, {p + step / 2, 200},
                    {p + step / 2, 210}, {p + step, 210}}, g.accent);
    }
    g.text(98, 243, "Center MOD to ignore CV.", 11);
    g.heading(542, 41, 161, "GAME STATE");
    const char* actions[] = {"SAVE", "LOAD", "HANG", "RESET"};
    const char* effects[] = {"Store one snapshot.", "Recall the saved moment.",
                             "Hold high to freeze outputs.", "Restart and keep the slot."};
    for (int i = 0; i < 4; ++i) {
        const float y = 79 + 47 * i;
        g.pulse(561, y + 5, i == 2 ? 21 : 6);
        g.text(635, y, actions[i], 14);
        g.text(622, y + 19, effects[i]);
        if (i != 3) g.line({{542, y + 33}, {703, y + 33}}, g.c.edge);
    }
}

/// A separate jack removes that voice from the common mix bus.
void drawMixer(const Guide& g) {
    g.heading(17, 273, 148, "AUDIO OUTPUTS");
    g.text(91, 311, "Patch a voice to");
    g.text(91, 327, "remove it from MIX.");
    g.text(91, 348, "Levels   0–200%");
    const char* names[] = {"SQ1", "SQ2", "TRI", "NOI", "DMC"};
    const char* voices[] = {"Pulse 1", "Pulse 2", "Triangle", "Noise", "Sample"};
    for (int i = 0; i < 5; ++i) {
        const float x = 213 + i * 84;
        g.text(x, 282, names[i], 14);
        g.text(x, 323, voices[i]);
        g.line({{x, 334}, {x, 346}}, g.c.ink);
        g.dot(x, 346, 2, g.c.ink);
    }
    for (int i = 0; i < 2; ++i) {
        for (float x : {187.f + i * 84, 213.f + i * 84}) {
            const float end = x + (i ? 13 : 6);
            g.line({{x, 309}, {x, 296}, {end, 296}, {end, 309}, {x + 26, 309}}, g.accent);
        }
    }
    g.line({{355, 309}, {368, 296}, {381, 309}, {394, 296}, {407, 309}}, g.accent);
    g.line({{439, 309}, {439, 300}, {443, 300}, {443, 307}, {447, 307}, {447, 296}, {451, 296},
            {451, 304}, {458, 304}, {458, 297}, {461, 297}, {461, 309}, {468, 309}, {468, 301},
            {473, 301}, {473, 306}, {477, 306}, {477, 295},
            {484, 295}, {484, 308}, {491, 308}}, g.accent);
    g.line({{523, 309}, {529, 309}, {529, 305}, {535, 305}, {535, 301}, {541, 301}, {541, 297},
            {547, 297}, {547, 301}, {553, 301}, {553, 305}, {559, 305}, {559, 309}, {565, 309},
            {565, 305}, {570, 305}, {570, 309}, {575, 309}}, g.accent);
    g.heading(594, 273, 92, "MIX");
    g.jack(640, 311, 12);
    g.line({{213, 346}, {640, 346}, {640, 328}}, g.c.ink);
    g.line({{636, 332}, {640, 328}, {644, 332}}, g.c.ink);
    g.text(426, 364, "UNPATCHED VOICES ONLY", 11);
}

struct RackNESGuide : PanelArtwork {
    void drawPanel(NVGcontext* vg, const Palette& colors) override {
        Guide g(vg, colors, "res/RackNES-Wordmark.svg");
        drawConsole(g);
        drawControls(g);
        g.line({{17, 260}, {703, 260}}, colors.ink);
        drawMixer(g);
    }
};

/// Mirror the outer jacks and show the eight selectable rows on each side.
void drawGenies(const Guide& g) {
    const auto& c = g.c;
    g.text(360, 49, "KEEP THE EDGES TOUCHING", 13);
    for (int side = 0; side < 2; ++side) {
        const float x = side ? 464 : 193;
        g.heading(x, 65, 63, side ? "OUTPUT" : "INPUT");
        for (int i = 0; i < 8; ++i) {
            const float y = 98 + 18 * i;
            g.tile(x, y - 8, 63, 16, c.surface);
            g.jack(x + (side ? 55 : 8), y);
            g.tile(x + (side ? 3 : 17), y - 6, 43, 12, c.black);
            const char* rows[] = {"01", "02", "03", "04", "05", "06", "07", "08"};
            PanelArtwork::label(g.vg, x + (side ? 24 : 38), y, rows[i], 10, c.white);
        }
    }
    g.tile(258, 65, 204, 167, c.black);
    auto screen = [&](float y, const char* label, float size = 12) {
        PanelArtwork::label(g.vg, 360, y, label, size, c.white);
    };
    screen(82, "RackNES", 16);
    g.line({{274, 98}, {446, 98}}, c.red);
    screen(114, "TOP DISPLAY", 11);
    screen(131, "Select a game map.");
    screen(157, "ROW DISPLAY", 11);
    screen(174, "Assign a game element.");
    g.line({{274, 190}, {446, 190}}, c.red);
    screen(210, "New map clears all rows.");
    for (float x : {257.f, 463.f}) {
        g.dot(x, 77, 6, c.black);
        g.line({{x - 2, 74}, {x + 2, 77}, {x - 2, 80}}, nvgRGB(28, 232, 106));
    }
    g.dot(236, 249, 4, nvgRGB(255, 158, 12));
    g.text(297, 249, "Need ROM or map", 11);
    g.dot(375, 249, 4, nvgRGB(28, 232, 106));
    g.text(436, 249, "Link ready", 11);
}

/// Pair each input mode with its output counterpart or a useful patch target.
void drawMappings(const Guide& g) {
    g.heading(17, 41, 161, "WRITE  /  LEFT");
    g.heading(542, 41, 161, "READ  /  RIGHT");
    const char* modes[] = {"CONTINUOUS", "GATE", "TRIGGER", "TOGGLE",
                           "CONTINUOUS", "PITCH", "TOGGLE", "BYTE CHANGE"};
    const char* details[] = {"0–10 V spans the range.", "High at 2 V and above.",
                             "One command per rise.", "Alternate on each rise.",
                             "Endpoints give 0 and 10 V.", "1 V/oct with C4 at 0 V.",
                             "10 V at the second value.", "Enable for 1 ms at 10 V."};
    for (int i = 0; i < 8; ++i) {
        const float x = i < 4 ? 17 : 542;
        const float y = 80 + 48 * (i % 4);
        if (i == 0 || i == 4)
            g.line({{x + 5, y + 5}, {x + 11, y + 5}, {x + 31, y - 5}, {x + 37, y - 5}}, g.accent);
        else if (i == 5)
            g.line({{x + 5, y + 5}, {x + 16, y + 5}, {x + 16, y},
                    {x + 26, y}, {x + 26, y - 5}, {x + 37, y - 5}}, g.accent);
        else
            g.pulse(x + 5, y + 5, i == 2 || i == 7 ? 5 : 19);
        g.text(x + 100, y, modes[i]);
        g.text(x + 80, y + 19, details[i], 11);
        if (i % 4 != 3) g.line({{x, y + 33}, {x + 161, y + 33}}, g.c.edge);
    }
}

struct CVGenieGuide : PanelArtwork {
    void drawPanel(NVGcontext* vg, const Palette& colors) override {
        Guide g(vg, colors, "res/CVGenie-Wordmark.svg");
        drawMappings(g);
        drawGenies(g);
        g.line({{17, 265}, {703, 265}}, colors.ink);
        g.heading(17, 278, 145, "ORBIT 16");
        g.text(89, 318, "Example patch");
        g.text(89, 339, "RATE at 1x");
        const char* sources[] = {"4 V", "Rising pulse", "Lead Pitch", "Lead Gate"};
        const char* targets[] = {"Tempo (BPM)", "New Pattern", "Oscillator V/oct", "Envelope gate"};
        const char* results[] = {"120 BPM", "Generate once", "Play the melody", "Shape each note"};
        for (int i = 0; i < 4; ++i) {
            const float x = 232 + i * 134;
            g.text(x, 285, sources[i], 13);
            g.line({{x, 297}, {x, 314}}, g.accent);
            g.line({{x - 5, 309}, {x, 314}, {x + 5, 309}}, g.accent);
            g.text(x, 329, targets[i], 13);
            g.text(x, 350, results[i], 11);
        }
        g.line({{433, 278}, {433, 358}}, colors.edge);
    }
};

/// No ports, parameters, expander messages or per-sample work.
struct GuideModule : Module {
    GuideModule() {
        config(0, 0, 0, 0);
    }
};

template <typename Artwork>
struct GuideWidget : ModuleWidget {
    explicit GuideWidget(GuideModule* module) {
        setModule(module);
        auto* artwork = new Artwork;
        artwork->box.size = Vec(48 * RACK_GRID_WIDTH, RACK_GRID_HEIGHT);
        setPanel(new CachedPanel(artwork));
    }
};

}  // namespace

Model* modelRackNESGuide = createModel<GuideModule, GuideWidget<RackNESGuide>>("RackNESGuide");
Model* modelCVGenieGuide = createModel<GuideModule, GuideWidget<CVGenieGuide>>("CVGenieGuide");
