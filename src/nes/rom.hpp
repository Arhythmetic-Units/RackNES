//  Program:      nes-py
//  File:         cartridge.hpp
//  Description:  This class houses the logic and data for an NES cartridge
//
//  Copyright (c) 2019 Christian Kauten. All rights reserved.
//
//  Mirroring and cartridge validation adapted from nes-py 301da52f7f75de38 (MIT).
//  See docs/licenses/THIRD-PARTY.txt for the upstream notice.
//

#ifndef NES_CARTRIDGE_HPP
#define NES_CARTRIDGE_HPP

#include <algorithm>
#include <cstring>
#include <fstream>
#include <string>
#include <stdexcept>
#include <array>
#include <vector>
#include <jansson.h>
#include "../base64.h"
#include "common.hpp"
#include "state.hpp"

namespace NES {

/// Mirroring modes supported by the NES
enum NameTableMirroring {
    HORIZONTAL        = 0,
    VERTICAL          = 1,
    FOUR_SCREEN       = 8,
    ONE_SCREEN_LOWER,
    ONE_SCREEN_HIGHER,
};

/// A cartridge holding game ROM and a special hardware mapper emulation
class ROM {
 protected:
    /// Exact-size SRAM eligibility for supported battery-backed layouts.
    bool raw_sram_supported = false;

    uint32_t payload_crc = 0;

    /// the path to the ROM file on disk
    std::string rom_path;
    /// the PRG ROM
    std::vector<NES_Byte> prg_rom;
    /// the CHR ROM
    std::vector<NES_Byte> chr_rom;
    /// the PRG RAM
    std::vector<NES_Byte> prg_ram;

    /// the size of the iNES head in bytes
    static constexpr int HEADER_SIZE = 16;

    using Header = std::array<NES_Byte, HEADER_SIZE>;
    Header header = {};

    ROM() = default;

    /// Check the complete header and declared payload before allocating banks.
    /// Only linear, single-byte bank counts are supported in this loader.
    static bool read_header(std::ifstream& file, Header& bytes, std::streamoff& size) {
        if (!file.read(reinterpret_cast<char*>(bytes.data()), bytes.size()) ||
            std::memcmp(bytes.data(), "NES\x1A", 4) != 0 || !bytes[4] ||
            (bytes[6] & 4) || ((bytes[7] & 0x0C) == 8 && bytes[9])) return false;
        file.seekg(0, std::ios::end);
        size = file.tellg();
        file.seekg(HEADER_SIZE);
        // Legacy boards permit trailing bytes, but SRAM eligibility and
        // stricter mapper layouts still require an exact file size.
        return file && size >= HEADER_SIZE + bytes[4] * 0x4000 + bytes[5] * 0x2000;
    }

    /// Consume the same stream that was checked, including short-read errors.
    bool read_payload(const std::string& path, std::ifstream& file, const Header& bytes,
                      std::streamoff image_size) {
        header = bytes;
        rom_path = path;
        const unsigned mapper_id = (header[6] >> 4) | (header[7] & 0xF0);
        const bool nes2 = header[7] == 0x08;
        const bool power_of_two = header[4] && !(header[4] & (header[4] - 1));
        const bool prg_ok = power_of_two &&
            (mapper_id == 0 || mapper_id == 3 ? header[4] <= 2 : header[4] <= 16);
        const bool chr_ok = mapper_id == 2 ? header[5] == 0 :
            mapper_id == 0 ? header[5] <= 1 :
            mapper_id == 3 ? (header[5] == 1 || header[5] == 2 || header[5] == 4) :
            header[5] <= 16 && (!header[5] || !(header[5] & (header[5] - 1)));
        const bool legacy_memory = header[7] == 0 && header[8] == 1 &&
            std::all_of(header.begin() + 9, header.end(), [](NES_Byte b) { return b == 0; });
        const bool nes2_memory = nes2 && header[8] == 0 && header[9] == 0 &&
            header[10] == 0x70 && header[11] == (header[5] ? 0 : 7) &&
            std::all_of(header.begin() + 12, header.end(), [](NES_Byte b) { return b == 0; });
        raw_sram_supported = mapper_id <= 3 &&
            (header[6] & 0x0E) == 2 && prg_ok && chr_ok &&
            (legacy_memory || nes2_memory) &&
            image_size == static_cast<std::streamoff>(HEADER_SIZE +
                header[4] * 0x4000 + header[5] * 0x2000);
        prg_rom.resize(header[4] * 0x4000);
        if (!file.read(reinterpret_cast<char*>(prg_rom.data()), prg_rom.size())) return false;
        chr_rom.resize(header[5] * 0x2000);
        if (!chr_rom.empty() &&
            !file.read(reinterpret_cast<char*>(chr_rom.data()), chr_rom.size())) return false;

        // Compute CRC-32 once during preparation, excluding the iNES header.
        uint32_t crc = 0xFFFFFFFFu;
        for (const auto* data : {&prg_rom, &chr_rom}) {
            for (auto byte : *data) {
                crc ^= byte;
                for (int bit = 0; bit < 8; ++bit)
                    crc = (crc >> 1) ^ ((crc & 1) ? 0xEDB88320u : 0u);
            }
        }
        payload_crc = ~crc;
        return true;
    }

 public:
    /// CRC-32 of the declared PRG and CHR bytes in file order.
    uint32_t get_payload_crc() const { return payload_crc; }

    /// Structural preflight only. Mapper support is checked by Cartridge.
    static bool is_valid_rom(const std::string& path) {
        std::ifstream file(path, std::ios::binary);
        Header bytes;
        std::streamoff size;
        return read_header(file, bytes, size);
    }

    explicit ROM(const std::string& path) {
        std::ifstream file(path, std::ios::binary);
        Header bytes;
        std::streamoff size;
        if (!read_header(file, bytes, size) || !read_payload(path, file, bytes, size))
            throw std::runtime_error("Invalid or incomplete NES image");
    }

    /// @brief Return the path to the ROM on disk.
    ///
    /// @returns the string path to the ROM data on disk
    ///
    inline std::string get_rom_path() const { return rom_path; }

    /// @brief Return the ROM data.
    ///
    /// @return the ROM data of the ROM
    ///
    const inline std::vector<NES_Byte>& getROM() const { return prg_rom; }

    /// @brief Return the RAM data.
    ///
    /// @return the RAM data of the ROM
    ///
    const inline std::vector<NES_Byte>& getRAM() const { return prg_ram; }

    /// @brief Set the value at the RAM address.
    ///
    /// @param address the address to write to
    /// @param value the value to write to the RAM at the address
    ///
    inline void writeRAM(NES_Address addr, NES_Byte value) {
        prg_ram[addr] = value;
    }

    /// @brief Return the VROM data.
    ///
    /// @return the CHR/VROM data of the ROM
    ///
    const inline std::vector<NES_Byte>& getVROM() const { return chr_rom; }

    /// @brief Set the value at the VROM address.
    ///
    /// @param address the address to write to
    /// @param value the value to write to the VROM at the address
    ///
    inline void writeVROM(NES_Address addr, NES_Byte value) {
        chr_rom[addr] = value;
    }

    /// @brief Return the name table mirroring mode.
    ///
    /// @returns the name table mirroring mode used by the ROM
    ///
    inline NameTableMirroring getNameTableMirroring() const {
        if (header[6] & 0x08) return FOUR_SCREEN;
        return header[6] & 0x01 ? VERTICAL : HORIZONTAL;
    }

    /// @brief Return the mapper ID number.
    ///
    /// @returns the iNES mapper ID for the cartridge mapper
    ///
    inline uint16_t get_mapper_number() const {
        // Byte 8 contains PRG RAM size in iNES, not high mapper bits.
        const uint16_t high = (header[7] & 0x0C) == 8 ? header[8] & 0x0F : 0;
        return (high << 8) | (header[7] & 0xF0) | (header[6] >> 4);
    }

    /// @brief Return a boolean determining whether this cartridge uses
    /// extended RAM.
    ///
    /// @returns true if the ROM requires extended RAM, false otherwise
    ///
    inline bool hasExtendedRAM() const {
        return header[6] & 2;
    }

    /// @brief Convert the object's state to a JSON object.
    ///
    /// @returns a JSON representation of this instance's data
    ///
    json_t* dataToJson() const {
        json_t* rootJ = json_object();
        json_object_set_new(rootJ, "rom_path", json_string(rom_path.c_str()));
        return rootJ;
    }

    /// @brief Load the object's state from a JSON object.
    ///
    /// @param rootJ the serialized JSON data to load into this object
    ///
    void dataFromJson(json_t* rootJ) {
        json_t* path = json_object_get(rootJ, "rom_path");
        if (json_is_string(path)) rom_path = json_string_value(path);
    }

    /// An iNES mapper for different NES cartridges.
    class Mapper {
     protected:
        /// The ROM file this mapper interacts with
        ROM& rom;

        /// Fixed legacy $6000--$7FFF window, now owned by the cartridge mapper.
        std::array<NES_Byte, 0x2000> extended_ram = {};

        /// Copy the RAM window independently, retaining the legacy ROM reference.
        Mapper(const Mapper& other) : rom(other.rom), extended_ram(other.extended_ram) { }

     public:
        /// @brief Create a new mapper with a rom and given type.
        ///
        /// @param rom_ a reference to a rom for the mapper to access
        ///
        explicit Mapper(ROM& rom_) : rom(rom_) { }

        /// @brief  Destroy this mapper.
        virtual ~Mapper() { }

        /// @brief Clone the mapper, i.e., the virtual copy constructor
        virtual Mapper* clone() = 0;

        /// Copy mutable state between the two mapper instances for one ROM.
        /// Keep ROM references and mirroring callbacks bound to their owners.
        virtual void copy_state(const Mapper& source) = 0;

        /// @brief Return a boolean determining whether this cartridge uses
        /// extended RAM.
        ///
        /// @returns true if the ROM requires extended RAM, false otherwise
        ///
        inline virtual bool hasExtendedRAM() const { return rom.hasExtendedRAM(); }

        /// Legacy bus serialization and CPU mapping; not a raw file interface.
        NES_Byte* get_extended_ram() { return extended_ram.data(); }
        const NES_Byte* get_extended_ram() const { return extended_ram.data(); }
        std::size_t extended_ram_size() const { return hasExtendedRAM() ? extended_ram.size() : 0; }

        /// Size of the reviewed persistent memory domain, or zero if unsupported.
        std::size_t persistent_size() const {
            return rom.raw_sram_supported ? extended_ram.size() : 0;
        }

        /// Exact-size transfers only; callers own the engine/control boundary.
        bool import_sram(const NES_Byte* data, std::size_t size) {
            if (!data || !size || size != persistent_size()) return false;
            std::memcpy(extended_ram.data(), data, size);
            return true;
        }
        bool export_sram(NES_Byte* data, std::size_t size) const {
            if (!data || !size || size != persistent_size()) return false;
            std::memcpy(data, extended_ram.data(), size);
            return true;
        }

        /// Cartridge RAM access policy, separate from allocated/saved capacity.
        virtual bool canReadPRGRAM() const { return hasExtendedRAM(); }
        virtual bool canWritePRGRAM() const { return hasExtendedRAM(); }
        virtual bool observesPPUAddresses() const { return false; }
        virtual void observePPUAddress(NES_Address) { }
        virtual void clockPPU() { }
        virtual void resetPPUObservation() { }
        virtual bool irqPending() const { return false; }

        /// Whether rendering must reuse fetched patterns to avoid extra latches.
        inline virtual bool hasCHRReadLatches() const { return false; }

        /// @brief Return the name table mirroring mode.
        ///
        /// @returns the name table mirroring mode used by the ROM
        ///
        inline virtual NameTableMirroring getNameTableMirroring() const {
            return rom.getNameTableMirroring();
        }

        /// Read a byte from the PRG RAM.
        ///
        /// @param address the 16-bit address of the byte to read
        /// @returns the byte located at the given address in PRG RAM
        ///
        virtual NES_Byte readPRG(NES_Address address) = 0;

        /// Write a byte to an address in the PRG RAM.
        ///
        /// @param address the 16-bit address to write to
        /// @param value the byte to write to the given address
        ///
        virtual void writePRG(NES_Address address, NES_Byte value) = 0;

        /// Read a byte from the CHR RAM.
        ///
        /// @param address the 16-bit address of the byte to read
        /// @returns the byte located at the given address in CHR RAM
        ///
        virtual NES_Byte readCHR(NES_Address address) = 0;

        /// Write a byte to an address in the CHR RAM.
        ///
        /// @param address the 16-bit address to write to
        /// @param value the byte to write to the given address
        ///
        virtual void writeCHR(NES_Address address, NES_Byte value) = 0;

        /// @brief Convert the object's state to a JSON object.
        ///
        /// @returns a JSON representation of this instance's data
        ///
        virtual json_t* dataToJson() = 0;

        /// @brief Load the object's state from a JSON object.
        ///
        /// @param rootJ the serialized JSON data to load into this object
        ///
        virtual void dataFromJson(json_t* rootJ) = 0;
    };
};

}  // namespace NES

#endif // NES_CARTRIDGE_HPP
