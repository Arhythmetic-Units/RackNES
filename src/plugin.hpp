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

/// One sample of Bit Bend control, tagged at each Rack buffer flip.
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

/// Both Genies send eight address/value pairs. Reads use only the address.
/// Source and frame prevent replay after a move or bypass.
struct GenieRequest {
    BendMessage bend;
    uint16_t pairs[16] = {};
    uint64_t romIdentity = 0;  // Payload CRC plus one, or zero for an empty slot.
    int64_t source = -1;
    int64_t frame = -1;
    bool selected = false;
};

/// RackNES echoes link status and, for reads, the sampled addresses and bytes.
struct GenieReply {
    uint64_t romIdentity = 0;  // Payload CRC plus one, or zero for an empty slot.
    int64_t source = -1;
    int64_t frame = -1;
    bool ready = false;
    bool bendReady = false;  // RackNES accepted this side's bend with a ROM loaded.
    uint16_t address[8] = {};
    uint8_t value[8] = {};
};

/// Return the receiving edge's status through Bit Bend's own double buffer.
struct BendStatus {
    int64_t source = -1;
    int64_t frame = -2;
    bool ready = false;
};

/// Only acknowledge the edge Bit Bend actually drives, including between systems.
inline const BendMessage* acknowledgeBend(Module::Expander& side, bool left,
                                         int64_t id, int64_t frame, bool ready) {
    auto* neighbor = side.module;
    if (!neighbor || neighbor->model != modelBitBend) return nullptr;
    const auto& bend = static_cast<const GenieRequest*>(side.consumerMessage)->bend;
    if (!bend.fresh(neighbor, frame)) return nullptr;
    auto& receiver = left ? neighbor->rightExpander : neighbor->leftExpander;
    auto* status = static_cast<BendStatus*>(receiver.producerMessage);
    if (status) {
        status->source = id;
        status->frame = frame;
        status->ready = ready;
        receiver.messageFlipRequested = true;
    }
    return &bend;
}

#endif  // RACKNES_PLUGIN_HPP
