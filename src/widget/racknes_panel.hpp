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
#include "../theme.hpp"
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

    // Equal side columns, four-pixel gutters and a two-pixel video bezel.
    // The compact panel keeps the same frame and centers its smaller picture.
    static constexpr float TOP = 8;
    static constexpr float GAP = 4;
    static constexpr float OUTER = 10;
    static constexpr float BEZEL = 2;
    static constexpr float BEZEL_RADIUS = 6;
    float height() const { return rack::app::RACK_GRID_HEIGHT - 2 * TOP; }
    float radius() const { return (screen.pos.x - BEZEL - OUTER - 2 * GAP) / 4; }
    float player(int side) const {
        const float x = OUTER + radius();
        return side ? width - x : x;
    }
    float bank(int side) const {
        const float x = player(0) + 2 * radius() + GAP;
        return side ? width - x : x;
    }

    // Eight controller tiles and seven bank tiles share the same outer bounds.
    float playerY(int row) const { return TOP + GAP + 20.5f + 45 * row; }
    float stateY(int row) const { return TOP + GAP + 23.5f + 51 * row; }
    float channelY(int row) const { return TOP + GAP + 4 * 51 + 24 + 52 * row; }

    rack::math::Vec clock() const { return {bank(0), 58}; }
    rack::math::Vec rate() const { return {bank(0), 109}; }
    rack::math::Vec amount() const { return {bank(0), 155}; }
    rack::math::Vec mod() const { return {bank(0), 198}; }
};

/// Static faceplate. Keep video, lights and interactive widgets outside the cache.
struct RackNESArtwork : PanelArtwork {
    RackNESLayout layout;

    explicit RackNESArtwork(RackNESLayout geometry) : layout(geometry) {
        box.size = {layout.width, rack::app::RACK_GRID_HEIGHT};
    }

    void drawPanel(NVGcontext* vg, const Palette& colors) override {
        const auto& screen = layout.screen;
        const float radius = layout.radius();
        const float inset = radius - layout.GAP;
        field(vg, screen.pos.x - layout.BEZEL, layout.TOP, screen.size.x + 2 * layout.BEZEL,
              layout.height(), layout.BEZEL_RADIUS, nvgRGB(0, 0, 0), colors.edge);

        const char* channels[] = {"SQ1", "SQ2", "TRI", "NOI", "DMC", "MIX"};
        for (int side = 0; side < 2; ++side) {
            const float x = layout.player(side);
            field(vg, x - radius, layout.TOP, 2 * radius, layout.height(), 6, colors.black, colors.edge);
            for (int row = 0; row < 8; ++row) {
                const float y = layout.playerY(row);
                const bool menu = row == 4 || row == 5;
                const auto fill = menu ? nvgRGB(161, 160, 159) : colors.white;
                field(vg, x - inset, y - 20.5f, 2 * inset, 41, 4, fill, colors.black);
                label(vg, x + (side ? -16 : 16), y - 14, layout.button(row).label,
                      row >= 6 ? 13 : 9, menu ? colors.black : colors.red);
            }
            const float bank = layout.bank(side);
            field(vg, bank - radius, layout.TOP, 2 * radius, layout.height(), 6, colors.surface, colors.edge);
            for (int row = 0; row < 3; ++row) {
                const float y = layout.channelY(row);
                field(vg, bank - inset, y - 24, 2 * inset, 48, 4, colors.base, colors.edge);
                label(vg, bank - 16, y - 17, channels[side * 3 + row], 11, colors.ink);
            }
        }
        const char* states[] = {"SAVE", "LOAD", "HANG", "RESET"};
        for (int row = 0; row < 4; ++row) {
            const float y = layout.stateY(row);
            field(vg, layout.bank(1) - inset, y - 23.5f, 2 * inset, 47, 4, colors.base, colors.edge);
            label(vg, layout.bank(1) - 10, y - 16, states[row], 10, colors.ink);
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
        label(vg, x, layout.clock().y - 18, "CLK", 11, colors.ink);
        label(vg, x, layout.rate().y - 27, "RATE", 9, colors.ink);
        label(vg, x, layout.mod().y - 18, "MOD", 9, colors.ink);
    }
};

#endif  // RACKNES_WIDGET_RACKNES_PANEL_HPP_
