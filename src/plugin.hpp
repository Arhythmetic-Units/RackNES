// The RackNES VCVRack plugin.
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

#ifndef RACKNES_PLUGIN_HPP
#define RACKNES_PLUGIN_HPP

#include <cstdint>
#include "rack.hpp"
#include "nes/bend.hpp"

using namespace rack;

/// the global instance of the RackNES plug-in
extern Plugin* plugin_instance;

/// the global instance of the RackNES model
extern Model *modelRackNES;
extern Model *modelInputGenie;
extern Model *modelOutputGenie;
extern Model *modelBitBend;

/// One sample of left-side control, tagged at each Rack buffer flip.
struct BendMessage {
    int64_t source = -1;
    int64_t frame = -2;
    unsigned filter = 0;
    bool restore = false;
    NES::Bend burst;

    bool fresh(Module* neighbor, int64_t now) const {
        return neighbor && !neighbor->isBypassed() &&
            source == neighbor->id && frame == now - 1;
    }
};

/// Output Genie sends addresses to RackNES. Zero means no request or reply.
struct GenieReadRequest {
    BendMessage bend;
    uint16_t address[8] = {};
};

/// RackNES echoes the sampled addresses so reassigned rows reject old data.
struct GenieReadReply {
    int64_t source = -1;
    int64_t frame = -1;
    uint16_t address[8] = {};
    uint8_t value[8] = {};
};

#endif  // RACKNES_PLUGIN_HPP
