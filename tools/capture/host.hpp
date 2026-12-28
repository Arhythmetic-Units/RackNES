// Copyright 2026 Arhythmetic Units
// SPDX-License-Identifier: GPL-3.0-or-later

#ifndef RACKNES_CAPTURE_HOST_HPP
#define RACKNES_CAPTURE_HOST_HPP

namespace rack {
struct Context;
}

/// Host operations needed only by the standalone desktop renderer.
namespace capture_host {
void initialize(rack::Context& context);
void open_window(rack::Context& context);
void begin_frame(rack::Context& context);
void close_window(rack::Context& context);
}

#endif  // RACKNES_CAPTURE_HOST_HPP
