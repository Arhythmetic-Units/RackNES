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

/// Shared static faceplate drawing. Live controls stay outside the cache.
struct PanelArtwork : rack::widget::TransparentWidget {
    bool dark = rack::settings::preferDarkPanels;

    struct Palette {
        explicit Palette(bool dark) : dark(dark) {}
        const bool dark;
        const NVGcolor black = nvgRGB(12, 12, 13);
        const NVGcolor white = nvgRGB(246, 245, 241);
        const NVGcolor red = nvgRGB(231, 32, 32);
        const NVGcolor ink = dark ? white : black;
        const NVGcolor edge = dark ? nvgRGB(68, 67, 67) : nvgRGB(159, 157, 154);
        const NVGcolor surface = dark ? nvgRGB(29, 28, 29) : nvgRGB(232, 231, 227);
        const NVGcolor base = dark ? nvgRGB(18, 18, 19) : nvgRGB(203, 202, 199);
    };

    static void label(NVGcontext* vg, float x, float y, const char* text,
                      float size, NVGcolor color) {
        nvgFontSize(vg, size);
        nvgFillColor(vg, color);
        nvgText(vg, x, y, text, nullptr);
    }

    virtual void drawPanel(NVGcontext* vg, const Palette& colors) = 0;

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
        const Palette colors(dark);
        field(vg, .5f, .5f, box.size.x - 1, box.size.y - 1, 1, colors.base, colors.edge);
        auto font = APP->window->loadFont(rack::asset::system("res/fonts/Nunito-Bold.ttf"));
        if (!font) return;
        nvgFontFaceId(vg, font->handle);
        nvgTextAlign(vg, NVG_ALIGN_CENTER | NVG_ALIGN_MIDDLE);
        drawPanel(vg, colors);
    }
};

/// Invalidate only the static artwork when Rack switches themes.
struct CachedPanel : rack::widget::FramebufferWidget {
    enum class Theme { FollowRack, Dark };
    const Theme theme;
    PanelArtwork* artwork;

    explicit CachedPanel(PanelArtwork* art, Theme theme = Theme::FollowRack) :
        theme(theme), artwork(art) {
        artwork->dark = isDark();
        box.size = artwork->box.size;
        addChild(artwork);
    }

    bool isDark() const {
        return theme == Theme::Dark || rack::settings::preferDarkPanels;
    }

    void step() override {
        const bool dark = isDark();
        if (artwork->dark != dark) {
            artwork->dark = dark;
            setDirty();
        }
        FramebufferWidget::step();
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
