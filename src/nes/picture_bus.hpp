//  Program:      nes-py
//  File:         picture_bus.hpp
//  Description:  This class houses picture bus data from the PPU
//
//  Copyright (c) 2019 Christian Kauten. All rights reserved.
//

// Nametable and palette aliases adapted from nes-py 301da52f7f75de38 (MIT).
// See docs/licenses/THIRD-PARTY.txt for the upstream notice.

#ifndef NES_PICTURE_BUS_HPP
#define NES_PICTURE_BUS_HPP

#include <vector>
#include <cstdlib>
#include <string>
#include <jansson.h>
#include "common.hpp"
#include "bend.hpp"
#include "cartridge.hpp"

namespace NES {

/// The bus for graphical data to travel along
class PictureBus {
 private:
    /// the VRAM on the picture bus
    std::vector<NES_Byte> ram = std::vector<NES_Byte>(0x800);
    /// indexes where they start in RAM vector
    std::vector<std::size_t> name_tables = {0, 0, 0, 0};
    /// the palette for decoding RGB tuples
    std::vector<NES_Byte> palette = std::vector<NES_Byte>(0x20);
    /// a pointer to the mapper on the cartridge
    ROM::Mapper* mapper = nullptr;

    /// The four $3F1x background entries mirror the corresponding $3F0x entries.
    static NES_Byte palette_index(NES_Address address) {
        const NES_Byte index = address & 0x1F;
        return index >= 16 && index % 4 == 0 ? index - 16 : index;
    }

    /// Ignore bit 12 so $3000-$3EFF uses the same mapping as $2000-$2EFF.
    std::size_t nametable_index(NES_Address address) const {
        return name_tables[(address >> 10) & 3] + (address & 0x3FF);
    }

 public:
    /// Avoid PPU bus side effects and mapper callbacks during a burst.
    void bend_memory(const Bend& bend) {
        auto& bytes = bend.target == Bend::PALETTE ? palette : ram;
        bend.mutate(bytes.data(), bytes.size());
    }

    PictureBus() { ram.reserve(0x1000); }

    void copy_state(const PictureBus& source) {
        ram = source.ram;
        name_tables = source.name_tables;
        palette = source.palette;
    }

    /// Read-sensitive mappers require one fetch per pattern row, not per pixel.
    bool hasCHRReadLatches() const { return mapper && mapper->hasCHRReadLatches(); }

    bool observesPPUAddresses() const { return mapper && mapper->observesPPUAddresses(); }
    void observe_address(NES_Address address) {
        if (mapper) mapper->observePPUAddress(address & 0x3FFF);
    }
    /// One elapsed dot, separate from read count and cached pixel rendering.
    void clock_address(NES_Address address) {
        observe_address(address);
        if (mapper) mapper->clockPPU();
    }

    /// Read a byte from an address on the VRAM.
    ///
    /// @param address the 16-bit address of the byte to read in the VRAM
    ///
    /// @return the byte located at the given address
    ///
    NES_Byte read(NES_Address address) {
        if (address < 0x2000) return mapper->readCHR(address);
        if (address < 0x3F00) return ram[nametable_index(address)];
        if (address < 0x4000) return palette[palette_index(address)];
        return 0;
    }

    /// Write a byte to an address in the VRAM.
    ///
    /// @param address the 16-bit address to write the byte to in VRAM
    /// @param value the byte to write to the given address
    ///
    void write(NES_Address address, NES_Byte value) {
        if (address < 0x2000) mapper->writeCHR(address, value);
        else if (address < 0x3F00) ram[nametable_index(address)] = value;
        else if (address < 0x4000) palette[palette_index(address)] = value;
    }

    /// Set the mapper pointer to a new value.
    ///
    /// @param mapper the new mapper pointer for the bus to use
    ///
    inline void set_mapper(ROM::Mapper *mapper_) {
        mapper = mapper_;
        if (mapper) {
            ram.resize(mapper->getNameTableMirroring() == FOUR_SCREEN ? 0x1000 : 0x800, 0);
            update_mirroring();
        }
    }

    /// Read a color index from the palette.
    ///
    /// @param address the address of the palette color
    ///
    /// @return the index of the RGB tuple in the color array
    ///
    inline NES_Byte read_palette(NES_Byte address) const {
        // Palette RAM supplies six color bits. Legacy snapshots may retain
        // upper bits; never pass them to the 64-entry NTSC lookup table.
        return palette[palette_index(address)] & 0x3F;
    }

    /// Update the mirroring and name table from the mapper.
    void update_mirroring() {
        if (!mapper) return;
        switch (mapper->getNameTableMirroring()) {
            case FOUR_SCREEN:
                for (std::size_t i = 0; i < 4; ++i) name_tables[i] = i * 0x400;
                break;
            case HORIZONTAL:
                name_tables[0] = name_tables[1] = 0;
                name_tables[2] = name_tables[3] = 0x400;
                NES_DEBUG("Horizontal Name Table mirroring set. (Vertical Scrolling)");
                break;
            case VERTICAL:
                name_tables[0] = name_tables[2] = 0;
                name_tables[1] = name_tables[3] = 0x400;
                NES_DEBUG("Vertical Name Table mirroring set. (Horizontal Scrolling)");
                break;
            case ONE_SCREEN_LOWER:
                name_tables[0] = name_tables[1] = name_tables[2] = name_tables[3] = 0;
                NES_DEBUG("Single Screen mirroring set with lower bank.");
                break;
            case ONE_SCREEN_HIGHER:
                name_tables[0] = name_tables[1] = name_tables[2] = name_tables[3] = 0x400;
                NES_DEBUG("Single Screen mirroring set with higher bank.");
                break;
            default:
                name_tables[0] = name_tables[1] = name_tables[2] = name_tables[3] = 0;
                NES_DEBUG("Unsupported Name Table mirroring : " << mapper->getNameTableMirroring());
        }
    }

    /// Convert the object's state to a JSON object.
    json_t* dataToJson() const {
        json_t* rootJ = json_object();
        // encode ram
        {
            auto data_string = base64_encode(&ram[0], ram.size());
            json_object_set_new(rootJ, "ram", json_string(data_string.c_str()));
        }
        // encode name_tables
        json_object_set_new(rootJ, "name_tables[0]", json_integer(name_tables[0]));
        json_object_set_new(rootJ, "name_tables[1]", json_integer(name_tables[1]));
        json_object_set_new(rootJ, "name_tables[2]", json_integer(name_tables[2]));
        json_object_set_new(rootJ, "name_tables[3]", json_integer(name_tables[3]));
        // encode palette
        {
            auto data_string = base64_encode(&palette[0], palette.size());
            json_object_set_new(rootJ, "palette", json_string(data_string.c_str()));
        }
        return rootJ;
    }

    /// Load the object's state from a JSON object.
    void dataFromJson(json_t* rootJ) {
        // load ram
        {
            json_t* json_data = json_object_get(rootJ, "ram");
            if (json_data) {
                std::string bytes;
                if (decode_memory(json_data, ram.size(), bytes) &&
                    bytes.size() == ram.size())
                    std::copy(bytes.begin(), bytes.end(), ram.begin());
            }
        }
        // Keep name table offsets derived from the live mapper.
        // load palette
        {
            json_t* json_data = json_object_get(rootJ, "palette");
            if (json_data) {
                std::string bytes;
                if (decode_memory(json_data, palette.size(), bytes) &&
                    bytes.size() == palette.size())
                    std::copy(bytes.begin(), bytes.end(), palette.begin());
            }
        }
    }
};

}  // namespace NES

#endif  // NES_PICTURE_BUS_HPP
