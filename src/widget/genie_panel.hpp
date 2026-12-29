// CV Genie panel geometry and artwork.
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

#ifndef RACKNES_WIDGET_GENIE_PANEL_HPP_
#define RACKNES_WIDGET_GENIE_PANEL_HPP_

#include "../plugin.hpp"
#include "../theme.hpp"

/// Both 12 HP panels keep their cables on the outside of the instrument.
struct GenieLayout {
    bool output;

    float rowY(int row) const { return 73 + 36.5f * row; }
    rack::math::Vec jack(int row) const { return {output ? 157.f : 23.f, rowY(row)}; }
    rack::math::Rect selector(int row) const {
        return {output ? 10.f : 66.f, rowY(row) - 11, 104, 22};
    }
    rack::math::Rect game() const { return {9, 28, 162, 23}; }
    rack::math::Vec link() const { return {output ? 0.5f : 171.5f, 46.5f}; }
};

/// Draw the mirrored rows once per theme. Rack draws live selections above them.
struct GenieArtwork : PanelArtwork {
    GenieLayout layout;

    explicit GenieArtwork(GenieLayout geometry) : layout(geometry) {
        box.size = {12 * rack::app::RACK_GRID_WIDTH, rack::app::RACK_GRID_HEIGHT};
    }

    void drawPanel(NVGcontext* vg, const Palette& colors) override {
        auto logo = APP->window->loadSvg(rack::asset::plugin(plugin_instance,
            "res/CVGenie-Wordmark.svg"));
        if (logo) {
            nvgSave(vg);
            nvgTranslate(vg, 13, 8);
            logo->draw(vg);
            nvgRestore(vg);
        }
        label(vg, 139, 15, layout.output ? "OUTPUT" : "INPUT", 13, colors.ink);

        auto display = [&](rack::math::Rect bounds) {
            field(vg, bounds.pos.x, bounds.pos.y, bounds.size.x, bounds.size.y,
                  3, colors.black, colors.edge);
        };
        display(layout.game());
        for (int row = 0; row < 8; ++row) {
            const float y = layout.rowY(row);
            field(vg, 5, y - 16.5f, 170, 33, 5, colors.surface, colors.edge);
            display(layout.selector(row));
            const float x = layout.jack(row).x;
            if (layout.output)
                field(vg, x - 14, y - 14, 28, 28, 4, colors.ink, colors.ink);
            nvgBeginPath(vg);
            nvgMoveTo(vg, x, y);
            nvgLineTo(vg, layout.output ? 139 : 41, y);
            nvgStrokeColor(vg, colors.ink);
            nvgStroke(vg);
            const char number[] = {'0', static_cast<char>('1' + row), 0};
            label(vg, layout.output ? 127 : 53, y, number, 12, colors.ink);
        }
        label(vg, 90, 353, "Arhythmetic Units", 11, colors.ink);
        label(vg, 90, 363, "System Delexandra", 9, colors.ink);
        label(vg, 90, 372, "Lejandra Matos-Rodríguez", 9, colors.ink);
    }
};

#endif  // RACKNES_WIDGET_GENIE_PANEL_HPP_
