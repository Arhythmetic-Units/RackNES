// Theme support.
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

#ifndef THEME_HPP_
#define THEME_HPP_

#include <string>
#include "rack.hpp"

/// @brief A widget base class following Rack's global light/dark preference.
/// @details Rack's themed panel switches SVGs on the UI thread, including
/// browser previews. No plugin-specific preference or patch state is needed.
struct ThemedWidget : rack::ModuleWidget {
    /// Create a panel that follows View > Use dark panels if available.
    explicit ThemedWidget(const std::string& basename) {
        setPanel(rack::createPanel(
            rack::asset::plugin(plugin_instance, basename + "-Light.svg"),
            rack::asset::plugin(plugin_instance, basename + "-Dark.svg")
        ));
    }
};

/// Two adjacent Rack lights drive one right-facing arrow at the panel seam.
struct GenieLink : rack::app::ModuleLightWidget {
    GenieLink() {
        box.size = rack::math::Vec(8.f, 10.f);
        addBaseColor(nvgRGB(255, 158, 12));
        addBaseColor(nvgRGB(28, 232, 106));
    }

    /// Dark inset keeps the lit arrow visible on both panel themes.
    void drawBackground(const DrawArgs& args) override {
        nvgBeginPath(args.vg);
        nvgRoundedRect(args.vg, 0, 0, 8, 10, 1.5f);
        nvgFillColor(args.vg, nvgRGB(16, 16, 16));
        nvgFill(args.vg);
        arrow(args.vg, nvgRGB(78, 78, 78));
    }

    void drawLight(const DrawArgs& args) override {
        if (module) arrow(args.vg, color);
    }

    void drawHalo(const DrawArgs& args) override {}

    static void arrow(NVGcontext* vg, NVGcolor fill) {
        nvgBeginPath(vg);
        nvgMoveTo(vg, 1.5f, 1.5f);
        nvgLineTo(vg, 6.8f, 5.f);
        nvgLineTo(vg, 1.5f, 8.5f);
        nvgClosePath(vg);
        nvgFillColor(vg, fill);
        nvgFill(vg);
    }
};

/// Dark when detached, amber while waiting for a ROM or map, green when ready.
inline void setGenieLink(rack::engine::Light* lights, bool connected, bool ready) {
    lights[0].setBrightness(connected && !ready ? 1.f : 0.f);
    lights[1].setBrightness(connected && ready ? 1.f : 0.f);
}

#endif  // THEME_HPP_
