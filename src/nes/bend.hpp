// Byte operations for Bit Bend.
// Copyright 2026 Arhythmetic Units
// SPDX-License-Identifier: GPL-3.0-or-later

#ifndef NES_BEND_HPP
#define NES_BEND_HPP

#include <cstdint>

namespace NES {

/// A bounded burst, applied to memory or to subsequent sound register writes.
struct Bend {
    enum Target { VIDEO, PALETTE, SPRITES, CPU_RAM, SOUND };
    enum Operation { FLIP, LOW, HIGH };
    int target = VIDEO;
    int operation = FLIP;
    uint8_t mask = 0;
    int count = 0;
    uint32_t start = 0;

    uint8_t apply(uint8_t byte) const {
        if (operation == LOW) return byte & ~mask;
        if (operation == HIGH) return byte | mask;
        return byte ^ mask;
    }

    /// Wrap only within the selected physical storage.
    void mutate(uint8_t* bytes, unsigned size) const {
        if (!size) return;
        for (int i = 0; i < count && i < 32; ++i) {
            auto& byte = bytes[(start + i) % size];
            byte = apply(byte);
        }
    }
};

}  // namespace NES
#endif  // NES_BEND_HPP
