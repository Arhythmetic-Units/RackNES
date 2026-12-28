// RackNES panel geometry and artwork.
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


#ifndef RACKNES_WIDGET_RACKNES_PANEL_HPP_
#define RACKNES_WIDGET_RACKNES_PANEL_HPP_

#include "../plugin.hpp"
#include "../nes/emulator.hpp"

/// Logical Rack pixels. Both widths share the same controls and row spacing.
struct RackNESLayout {
    const float width;
    rack::math::Rect screen;

    explicit RackNESLayout(bool compact) :
        width((compact ? 38 : 48) * rack::app::RACK_GRID_WIDTH),
        screen({}, rack::math::Vec(
            NES::Emulator::WIDTH_NES, NES::Emulator::HEIGHT
        ).mult(compact ? 1.f : 1.5f)) {
        screen.pos = rack::math::Vec(width, rack::app::RACK_GRID_HEIGHT)
            .minus(screen.size).mult(0.5f);
    }

    // Panel order differs from the serial order used by both sets of Rack IDs.
    struct Button {
        const char* label;
        int offset;
    };

    static Button button(int row) {
        static const Button buttons[] = {
            {"UP", 4}, {"DOWN", 5}, {"LEFT", 6}, {"RIGHT", 7},
            {"SELECT", 2}, {"START", 3}, {"B", 1}, {"A", 0}
        };
        return buttons[row];
    }

    float player(int side) const { return side ? width - 45 : 45; }
    float bank(int side) const {
        const float x = (81 + screen.pos.x) / 2;
        return side ? width - x : x;
    }
    float bankRadius() const { return bank(0) - 85; }
    float playerY(int row) const { return 36 + 44 * row; }
    float stateY(int row) const { return 39 + 47 * row; }
    float channelY(int row) const { return 235 + 55 * row; }

    rack::math::Vec clock() const { return {bank(0), 55}; }
    rack::math::Vec rate() const { return {bank(0), 101}; }
    rack::math::Vec amount() const { return {bank(0), 146}; }
    rack::math::Vec mod() const { return {bank(0), 185}; }
};

/// Static faceplate. Keep video, lights and interactive widgets outside the cache.
struct RackNESArtwork : rack::widget::TransparentWidget {
    RackNESLayout layout;
    bool dark = rack::settings::preferDarkPanels;

    explicit RackNESArtwork(RackNESLayout geometry) : layout(geometry) {
        box.size = {layout.width, rack::app::RACK_GRID_HEIGHT};
    }

    static void field(NVGcontext* vg, float x, float y, float w, float h,
                      float radius, NVGcolor fill, NVGcolor edge) {
        nvgBeginPath(vg);
        nvgRoundedRect(vg, x, y, w, h, radius);
        nvgFillColor(vg, fill);
        nvgFill(vg);
        nvgStrokeWidth(vg, 1);
        nvgStrokeColor(vg, edge);
        nvgStroke(vg);
    }

    void draw(const DrawArgs& args) override {
        auto* vg = args.vg;
        const auto black = nvgRGB(12, 12, 13);
        const auto white = nvgRGB(246, 245, 241);
        const auto red = nvgRGB(231, 32, 32);
        const auto ink = dark ? white : black;
        const auto edge = dark ? nvgRGB(68, 67, 67) : nvgRGB(159, 157, 154);
        const auto surface = dark ? nvgRGB(29, 28, 29) : nvgRGB(232, 231, 227);
        const auto base = dark ? nvgRGB(18, 18, 19) : nvgRGB(203, 202, 199);
        field(vg, .5f, .5f, box.size.x - 1, box.size.y - 1, 1, base, edge);
        const auto& screen = layout.screen;
        field(vg, screen.pos.x - 3, screen.pos.y - 3, screen.size.x + 6,
              screen.size.y + 6, 4, nvgRGB(0, 0, 0), edge);

        auto font = APP->window->loadFont(rack::asset::system("res/fonts/Nunito-Bold.ttf"));
        if (!font) return;
        nvgFontFaceId(vg, font->handle);
        nvgTextAlign(vg, NVG_ALIGN_CENTER | NVG_ALIGN_MIDDLE);
        auto label = [vg](float x, float y, const char* text, float size, NVGcolor color) {
            nvgFontSize(vg, size);
            nvgFillColor(vg, color);
            nvgText(vg, x, y, text, nullptr);
        };

        const char* channels[] = {"SQ1", "SQ2", "TRI", "NOI", "DMC", "MIX"};
        for (int side = 0; side < 2; ++side) {
            const float x = layout.player(side);
            field(vg, x - 36, 11, 72, 358, 6, black, edge);
            for (int row = 0; row < 8; ++row) {
                const float y = layout.playerY(row);
                const bool menu = row == 4 || row == 5;
                const auto fill = menu ? nvgRGB(161, 160, 159) : white;
                field(vg, x - 33, y - 21, 66, 40, 4, fill, black);
                label(x + (side ? -14 : 14), y - 14, layout.button(row).label,
                      row >= 6 ? 13 : 9, menu ? black : red);
            }
            const float bank = layout.bank(side);
            const float radius = layout.bankRadius();
            field(vg, bank - radius, 11, 2 * radius, 358, 6, surface, edge);
            for (int row = 0; row < 3; ++row) {
                const float y = layout.channelY(row);
                field(vg, bank - radius + 2, y - 25, 2 * radius - 4, 46, 4, base, edge);
                label(bank - 16, y - 17, channels[side * 3 + row], 11, ink);
            }
        }
        const char* states[] = {"SAVE", "LOAD", "HANG", "RESET"};
        for (int row = 0; row < 4; ++row) {
            const float y = layout.stateY(row);
            field(vg, layout.bank(1) - layout.bankRadius() + 3, y - 24,
                  2 * layout.bankRadius() - 6, 43, 4, base, edge);
            label(layout.bank(1) - 10, y - 16, states[row], 10, ink);
        }
        const float x = layout.bank(0);
        auto logo = APP->window->loadSvg(rack::asset::plugin(plugin_instance,
            "res/RackNES-Wordmark.svg"));
        if (logo) {
            nvgSave(vg);
            nvgTranslate(vg, x - logo->getSize().x / 2, 18);
            logo->draw(vg);
            nvgRestore(vg);
        }
        label(x, layout.clock().y - 18, "CLK", 11, ink);
        label(x, layout.rate().y - 27, "RATE", 9, ink);
        label(x, layout.mod().y - 18, "MOD", 9, ink);
    }
};

/// Invalidate only the static artwork when Rack switches themes.
struct RackNESPanel : rack::widget::FramebufferWidget {
    RackNESArtwork* artwork;

    explicit RackNESPanel(RackNESLayout layout) : artwork(new RackNESArtwork(layout)) {
        box.size = artwork->box.size;
        addChild(artwork);
    }

    void step() override {
        if (artwork->dark != rack::settings::preferDarkPanels) {
            artwork->dark = rack::settings::preferDarkPanels;
            setDirty();
        }
        FramebufferWidget::step();
    }
};

#endif  // RACKNES_WIDGET_RACKNES_PANEL_HPP_
