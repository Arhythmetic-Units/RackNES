// Copyright 2026 Arhythmetic Units
// SPDX-License-Identifier: GPL-3.0-or-later

// The renderer hosts Rack itself. Keep internal host APIs out of plugin code.
#include "host.hpp"
#include <app/Scene.hpp>
#include <context.hpp>
#include <engine/Engine.hpp>
#include <history.hpp>
#include <settings.hpp>
#include <widget/event.hpp>
#include <window/Window.hpp>

namespace capture_host {

using namespace rack;

void initialize(Context& context) {
    settings::threadCount = 1;
    context.engine = new engine::Engine;
    context.engine->setSampleRate(48000.f);
    context.event = new widget::EventState;
    context.history = new history::State;
}

void open_window(Context& context) {
    context.window = new window::Window;
    glfwHideWindow(context.window->win);
    glfwSetWindowSize(context.window->win, 800, 420);
    settings::showTipsOnLaunch = false;
    context.scene = new app::Scene;
}

void begin_frame(Context& context) {
    context.window->fbCount() = 0;
}

void close_window(Context& context) {
    delete context.scene;
    context.scene = nullptr;
    delete context.window;
    context.window = nullptr;
}

}  // namespace capture_host
