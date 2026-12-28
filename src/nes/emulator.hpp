//  Program:      nes-py
//  File:         emulator.hpp
//  Description:  This class houses the logic and data for an NES emulator
//
//  Copyright (c) 2019 Christian Kauten. All rights reserved.
//

#ifndef NES_EMULATOR_HPP
#define NES_EMULATOR_HPP

#include "common.hpp"
#include "bend.hpp"
#include "controller.hpp"
#include "cpu.hpp"
#include "ppu.hpp"
#include "apu.hpp"
#include "main_bus.hpp"
#include "picture_bus.hpp"
#include "cartridge.hpp"
#include <jansson.h>
#include <string>
#include <limits>

namespace NES {

/// An NES Emulator and OpenAI Gym interface
class Emulator {
 private:
    /// Fixed storage for the SAVE slot. Neither bus copies its callbacks.
    struct Snapshot {
        bool valid = false;
        Controller controllers[2];
        MainBus bus;
        PictureBus picture_bus;
        CPU cpu;
        PPUState ppu;
        apu_snapshot_t apu = {};
    } saved;

    /// the number of elapsed cycles
    uint32_t cycles = 0;
    /// Engine-owned lifecycle identity; never serialized into patches.
    uint64_t cartridge_generation = 1;

    /// the virtual cartridge with ROM and mapper data
    Cartridge* cartridge = nullptr;
    /// the 2 controllers on the emulator
    Controller controllers[2];

    /// the main data bus (RAM and data passing / IO registers)
    MainBus bus;
    /// the picture bus (graphic data passing / IO registers)
    PictureBus picture_bus;

    /// the central processing unit
    CPU cpu;
    /// the picture processing unit
    PPU ppu;
    /// the audio processing unit
    APU apu;

 public:
    /// The width of the NES screen in pixels (after NTSC filtering)
    static constexpr int WIDTH = SCANLINE_VISIBLE_DOTS_NTSC;
    /// The height of the NES screen in pixels
    static constexpr int HEIGHT = VISIBLE_SCANLINES;
    /// the number of pixels on the NES
    static constexpr int PIXELS = WIDTH * HEIGHT;
    /// the number of bytes in the screen (RGBx)
    static constexpr int SCREEN_BYTES = PIXELS * sizeof(NES_Pixel);
    /// The width of the NES screen in pixels
    static constexpr int WIDTH_NES = SCANLINE_VISIBLE_DOTS;

    /// @brief Initialize a new emulator.
    Emulator() {
        // set the read callbacks
        bus.set_read_callback(PPUSTATUS, [&](void) { return ppu.get_status();          });
        bus.set_read_callback(PPUDATA,   [&](void) { return ppu.get_data(picture_bus); });
        bus.set_read_callback(JOY1,      [&](void) { return controllers[0].read();     });
        bus.set_read_callback(JOY2,      [&](void) { return controllers[1].read();     });
        bus.set_read_callback(OAMDATA,   [&](void) { return ppu.get_OAM_data();        });
        bus.set_read_callback(SND_CHN,   [&](void) { return apu.read_status();         });
        // set the write callbacks
        bus.set_write_callback(PPUCTRL,  [&](NES_Byte b) { ppu.control(b);                                             });
        bus.set_write_callback(PPUMASK,  [&](NES_Byte b) { ppu.set_mask(b);                                            });
        bus.set_write_callback(OAMADDR,  [&](NES_Byte b) { ppu.set_OAM_address(b);                                     });
        bus.set_write_callback(PPUADDR, [&](NES_Byte b) {
            ppu.set_data_address(b);
            ppu.observe_cpu_address(picture_bus);
        });
        bus.set_write_callback(PPUSCROL, [&](NES_Byte b) { ppu.set_scroll(b);                                          });
        bus.set_write_callback(PPUDATA,  [&](NES_Byte b) { ppu.set_data(picture_bus, b);                               });
        bus.set_write_callback(OAMDMA,   [&](NES_Byte b) { cpu.skip_DMA_cycles(); ppu.do_DMA(bus.get_page_pointer(b)); });
        bus.set_write_callback(JOY1,     [&](NES_Byte b) { controllers[0].strobe(b); controllers[1].strobe(b);         });
        bus.set_write_callback(OAMDATA,  [&](NES_Byte b) { ppu.set_OAM_data(b);                                        });
        // APU
        bus.set_write_callback(SQ1_VOL,     [&](NES_Byte b) { apu.write(SQ1_VOL, b);     });
        bus.set_write_callback(SQ1_SWEEP,   [&](NES_Byte b) { apu.write(SQ1_SWEEP, b);   });
        bus.set_write_callback(SQ1_LO,      [&](NES_Byte b) { apu.write(SQ1_LO, b);      });
        bus.set_write_callback(SQ1_HI,      [&](NES_Byte b) { apu.write(SQ1_HI, b);      });
        bus.set_write_callback(SQ2_VOL,     [&](NES_Byte b) { apu.write(SQ2_VOL, b);     });
        bus.set_write_callback(SQ2_SWEEP,   [&](NES_Byte b) { apu.write(SQ2_SWEEP, b);   });
        bus.set_write_callback(SQ2_LO,      [&](NES_Byte b) { apu.write(SQ2_LO, b);      });
        bus.set_write_callback(SQ2_HI,      [&](NES_Byte b) { apu.write(SQ2_HI, b);      });
        bus.set_write_callback(TRI_LINEAR,  [&](NES_Byte b) { apu.write(TRI_LINEAR, b);  });
        bus.set_write_callback(APU_UNUSED1, [&](NES_Byte b) { apu.write(APU_UNUSED1, b); });
        bus.set_write_callback(TRI_LO,      [&](NES_Byte b) { apu.write(TRI_LO, b);      });
        bus.set_write_callback(TRI_HI,      [&](NES_Byte b) { apu.write(TRI_HI, b);      });
        bus.set_write_callback(NOISE_VOL,   [&](NES_Byte b) { apu.write(NOISE_VOL, b);   });
        bus.set_write_callback(APU_UNUSED2, [&](NES_Byte b) { apu.write(APU_UNUSED2, b); });
        bus.set_write_callback(NOISE_LO,    [&](NES_Byte b) { apu.write(NOISE_LO, b);    });
        bus.set_write_callback(NOISE_HI,    [&](NES_Byte b) { apu.write(NOISE_HI, b);    });
        bus.set_write_callback(DMC_FREQ,    [&](NES_Byte b) { apu.write(DMC_FREQ, b);    });
        bus.set_write_callback(DMC_RAW,     [&](NES_Byte b) { apu.write(DMC_RAW, b);     });
        bus.set_write_callback(DMC_START,   [&](NES_Byte b) { apu.write(DMC_START, b);   });
        bus.set_write_callback(DMC_LEN,     [&](NES_Byte b) { apu.write(DMC_LEN, b);     });
        bus.set_write_callback(SND_CHN,     [&](NES_Byte b) { apu.write(SND_CHN, b);     });
        bus.set_write_callback(JOY2,        [&](NES_Byte b) { apu.write(JOY2, b);        });
        // set the interrupt callback for the PPU
        ppu.set_interrupt_callback([&]() { cpu.request_nmi(); });
        // setup the DMC reader callback (for loading samples from RAM)
        apu.set_dmc_reader([&](void*, cpu_addr_t addr) -> int { return bus.read(addr);  });
        // IRQ levels are polled at CPU boundaries; the APU notifier is not an IRQ edge.
    }

    // @brief Destroy this emulator.
    ~Emulator() { if (cartridge != nullptr) delete cartridge; }

    /// @brief Return true if the clock is high, false otherwise.
    ///
    /// @returns true if the frame clock is high for the PPU
    /// @details
    /// A rising edge of this clock indicates that a new frame is ready to be
    /// rendered from the PPU
    ///
    inline bool is_clock_high() {
        static constexpr float CLOCK_PW = 0.5;
        return cycles < CYCLES_PER_FRAME / (1.f / CLOCK_PW);
    }

    /// @brief Return true if the emulator has a game inserted.
    ///
    /// @returns true if there is a game loaded, false otherwise
    ///
    inline bool has_game() const { return cartridge != nullptr; }

    /// Zero for an empty slot, otherwise the payload CRC plus one.
    uint64_t rom_identity() const {
        return cartridge ? uint64_t(cartridge->get_payload_crc()) + 1 : 0;
    }

    /// Engine-side SRAM interface; UI code must use the bounded mailbox.
    void invalidate_sram_requests() { ++cartridge_generation; }
    uint64_t get_cartridge_generation() const { return cartridge_generation; }
    std::size_t persistent_size() const {
        return cartridge ? cartridge->get_mapper()->persistent_size() : 0;
    }
    bool import_sram(const NES_Byte* data, std::size_t size) {
        return cartridge && cartridge->get_mapper()->import_sram(data, size);
    }
    bool export_sram(NES_Byte* data, std::size_t size) const {
        return cartridge && cartridge->get_mapper()->export_sram(data, size);
    }

    /// @brief Load a new game into the emulator.
    ///
    /// @param path a path to the ROM to load into the emulator
    /// @param cartridge_state optional saved state for pre-load mapper validation
    /// @returns true if the load succeeded, false otherwise
    /// @details
    /// When returning false, the emulator remains in its current state.
    ///
    /// The boolean output answers the question: is the ASIC mapper
    /// implemented for the ROM at given path?
    ///
    bool load_game(const std::string& path, json_t* cartridge_state = nullptr) {
        auto* game = prepare_game(path, cartridge_state);
        if (!game) return false;
        delete install_game(game);
        return true;
    }

    /// Control thread only. The callback is bound here but runs only after
    /// the engine takes ownership of the finished cartridge.
    Cartridge* prepare_game(const std::string& path, json_t* state = nullptr) {
        std::unique_ptr<Cartridge> game(Cartridge::create(path, [this]() {
            picture_bus.update_mirroring();
        }, state));
        if (game) game->saved_mapper.reset(game->get_mapper()->clone());
        return game.release();
    }

    /// Return the displaced cartridge for destruction by the control thread.
    Cartridge* install_game(Cartridge* game) {
        auto* previous = cartridge;
        saved.valid = false;
        cartridge = game;
        bus.set_mapper(game->get_mapper());
        saved.bus.set_mapper(game->saved_mapper.get());
        picture_bus.set_mapper(game->get_mapper());
        reset();
        return previous;
    }

    /// @brief Remove the inserted game from the emulator.
    inline void remove_game() {
        ++cartridge_generation;
        saved.valid = false;
        bus.set_mapper(nullptr);
        saved.bus.set_mapper(nullptr);
        picture_bus.set_mapper(nullptr);
        if (cartridge != nullptr) {
            delete cartridge;
            cartridge = nullptr;
        }
    }

    /// @brief Set the sample rate to a new value.
    ///
    /// @param value the frame rate, i.e., 96000Hz
    ///
    inline void set_sample_rate(uint32_t value = APU::SAMPLE_RATE) {
        apu.set_sample_rate(value);
    }

    /// @brief Set the clock-rate to a new value.
    ///
    /// @param value the frame rate, i.e., 1789773CPS
    ///
    inline void set_clock_rate(uint64_t value = CLOCK_RATE) {
        apu.set_clock_rate(value);
    }

    /// @brief Return the path to the ROM on disk.
    ///
    /// @returns the path to the cartridge ROM if there is a game in the NES,
    /// an empty string otherwise
    ///
    inline std::string get_rom_path() const {
        if (has_game()) return cartridge->get_rom_path();
        return "";
    }

    /// @brief Return a 32-bit pointer to the screen buffer's first address.
    ///
    /// @returns a 32-bit pointer to the screen buffer's first address
    ///
    inline NES_Pixel* get_screen_buffer() { return ppu.get_screen_buffer(); }

    /// Diagnostic frame access for synchronous, headless capture only.
    inline const NES_Byte* get_palette_buffer() const { return ppu.get_palette_buffer(); }
    inline bool is_video_frame_complete() const { return ppu.is_video_frame_complete(); }

    /// @brief Return a 8-bit pointer to the RAM buffer's first address.
    ///
    /// @returns a 8-bit pointer to the RAM buffer's first address
    ///
    inline NES_Byte* get_memory_buffer() { return bus.get_memory_buffer(); }

    void select_filter(unsigned index) { ppu.select_filter(index); }

    void disconnect_bend() {
        ppu.select_filter(0);
        apu.cancel_bend();
    }

    /// Keep an existing SAVE intact. Otherwise capture a recovery point once.
    void bend(const Bend& burst) {
        if (!cartridge || !burst.mask || burst.count < 1 || burst.count > 32 ||
            burst.target < Bend::VIDEO || burst.target > Bend::SOUND) return;
        if (!has_backup()) save();
        switch (burst.target) {
            case Bend::VIDEO:
            case Bend::PALETTE: picture_bus.bend_memory(burst); break;
            case Bend::SPRITES: ppu.bend_sprites(burst); break;
            case Bend::CPU_RAM: burst.mutate(get_memory_buffer(), 0x800); break;
            case Bend::SOUND: apu.arm_bend(burst); break;
        }
    }

    /// @brief Return a pointer to a controller port
    ///
    /// @param port the port of the controller to return the pointer to
    /// @returns a pointer to the byte buffer for the controller state
    ///
    inline NES_Byte* get_controller(int port) {
        return controllers[port].get_joypad_buffer();
    }

    /// @brief Write buttons to the virtual controller.
    ///
    /// @param buttons the button bitmap to write to the controller
    ///
    inline void set_controller(int port, NES_Byte buttons) {
        controllers[port].write_buttons(buttons);
    }

    /// @brief Write buttons to the virtual controller.
    ///
    /// @param player1 the button bitmap to write to port 1 controller
    /// @param player2 the button bitmap to write to port 2 controller
    ///
    inline void set_controllers(NES_Byte player1, NES_Byte player2) {
        controllers[0].write_buttons(player1);
        controllers[1].write_buttons(player2);
    }

    /// @brief Return an audio sample from the APU of the emulator.
    ///
    /// @param channel the channel to get a sample from
    /// @returns a 16-bit audio sample for the given channel
    ///
    inline int16_t get_audio_sample(std::size_t channel) {
        if (!has_game()) return 0;
        return apu.get_sample(channel);
    }

    /// @brief Return an audio sample from the APU of the emulator in volts
    /// [-10.f, 10.f].
    ///
    /// @param channel the channel to get a sample from
    /// @returns an audio sample for the given channel measure in volts
    /// @details
    /// If there is no game in the emulator return 0V.
    ///
    inline float get_audio_voltage(std::size_t channel) {
        // the peak to peak output of the voltage
        static constexpr float Vpp = 10.f;
        // the amount of voltage per increment of 16-bit fidelity volume
        static constexpr float divisor = std::numeric_limits<int16_t>::max();
        return Vpp * apu.get_sample(channel) / divisor;
    }

    /// @brief Emulate pressing the reset button on the NES.
    inline void reset() {
        ++cartridge_generation;
        // ignore the call if there is no game
        if (!has_game()) return;
        // reset the CPU, PPU, and APU
        cpu.reset(bus);
        ppu.reset();
        cartridge->get_mapper()->resetPPUObservation();
        apu.reset();
    }

    /// @brief Run a single CPU cycle on the emulator.
    ///
    /// @param callback a callback function for when a frame event occurs
    ///
    template<typename EndOfFrameCallback>
    inline void cycle(EndOfFrameCallback callback) {
        // ignore the call if there is no game
        if (!has_game()) return;
        // 3 PPU steps per CPU step
        ppu.cycle(picture_bus);
        ppu.cycle(picture_bus);
        ppu.cycle(picture_bus);
        cpu.cycle(bus, cartridge->get_mapper()->irqPending() || apu.irq_pending());
        apu.cycle();
        // increment the cycles counter
        ++cycles;
        // check for the end of the frame
        if (cycles >= CYCLES_PER_FRAME) {
            cycles = 0;
            callback();
        }
    }

 private:
    /// Source and destination have the same ROM and mapper layout.
    void save_from(const Emulator& source) {
        saved.controllers[0] = source.controllers[0];
        saved.controllers[1] = source.controllers[1];
        saved.bus.copy_ram(source.bus);
        saved.picture_bus.copy_state(source.picture_bus);
        saved.cpu = source.cpu;
        saved.ppu = source.ppu;
        source.apu.save(saved.apu);
        cartridge->saved_mapper->copy_state(*source.cartridge->get_mapper());
        saved.valid = true;
    }

 public:
    /// Same-cartridge copies preserve frame clock phase and live wiring.
    void save() {
        if (cartridge) save_from(*this);
    }

    bool has_backup() const { return saved.valid; }

    void restore() {
        if (!saved.valid) return;
        ++cartridge_generation;
        controllers[0] = saved.controllers[0];
        controllers[1] = saved.controllers[1];
        bus.copy_ram(saved.bus);
        picture_bus.copy_state(saved.picture_bus);
        cpu = saved.cpu;
        static_cast<PPUState&>(ppu) = saved.ppu;
        cartridge->get_mapper()->copy_state(*cartridge->saved_mapper);
        apu.restore(saved.apu);
    }

    /// Patch I/O only. Load the backup into an isolated machine, then copy
    /// its validated state into the live cartridge's preallocated slot.
    bool read_backup(json_t* root) {
        saved.valid = false;
        json_t* path = json_object_get(json_object_get(root, "cartridge"), "rom_path");
        if (!cartridge || !json_is_string(path) || get_rom_path() != json_string_value(path))
            return false;
        std::unique_ptr<Emulator> other(new Emulator);
        if (!other->dataFromJson(root) || !other->cartridge ||
            other->cartridge->get_mapper_number() != cartridge->get_mapper_number() ||
            other->cartridge->getROM() != cartridge->getROM() ||
            other->cartridge->getVROM() != cartridge->getVROM()) return false;
        save_from(*other);
        return true;
    }

    json_t* backup_json() const {
        json_t* root = json_object();
        if (!saved.valid) return root;
        json_object_set_new(root, "cartridge", cartridge->dataToJson(true));
        json_object_set_new(root, "controllers[0]", saved.controllers[0].dataToJson());
        json_object_set_new(root, "controllers[1]", saved.controllers[1].dataToJson());
        json_object_set_new(root, "bus", saved.bus.dataToJson());
        json_object_set_new(root, "picture_bus", saved.picture_bus.dataToJson());
        json_object_set_new(root, "cpu", saved.cpu.dataToJson());
        json_object_set_new(root, "ppu", saved.ppu.dataToJson());
        auto snapshot = saved.apu;
        json_t* audio = json_object();
        json_object_set_new(audio, "apu", snapshot.dataToJson());
        json_object_set_new(root, "apu", audio);
        return root;
    }

    /// @brief Convert the object's state to a JSON object.
    ///
    /// @returns a JSON object with the serialized contents of this object
    ///
    json_t* dataToJson() const {
        json_t* rootJ = json_object();
        // An empty module may not have initialized its hardware state yet.
        if (!has_game()) return rootJ;
        if (cartridge != nullptr)
            json_object_set_new(rootJ, "cartridge", cartridge->dataToJson());
        json_object_set_new(rootJ, "controllers[0]", controllers[0].dataToJson());
        json_object_set_new(rootJ, "controllers[1]", controllers[1].dataToJson());
        json_object_set_new(rootJ, "bus", bus.dataToJson());
        json_object_set_new(rootJ, "picture_bus", picture_bus.dataToJson());
        json_object_set_new(rootJ, "cpu", cpu.dataToJson());
        json_object_set_new(rootJ, "ppu", ppu.dataToJson());
        json_object_set_new(rootJ, "apu", apu.dataToJson());
        return rootJ;
    }

    /// @brief Load the object's state from a JSON object.
    ///
    /// @param rootJ the JSON object containing the emulator data
    /// @returns false for malformed memory or an unavailable or unsupported ROM
    ///
    bool dataFromJson(json_t* rootJ) {
        ++cartridge_generation;
        json_t* video = json_object_get(rootJ, "ppu");
        json_t* picture = json_object_get(rootJ, "picture_bus");
        json_t* audio = json_object_get(json_object_get(rootJ, "apu"), "apu");
        if (!valid_memory(json_object_get(rootJ, "bus"), "ram", 0x800) ||
            !valid_memory(picture, "palette", 32) ||
            !valid_memory(video, "sprite_memory", 256) ||
            !valid_memory(audio, "w40xx", 20) ||
            !valid_index(video, "pipeline_state", 3) ||
            !valid_index(video, "scanline", FRAME_END_SCANLINE) ||
            !valid_index(video, "cycles", SCANLINE_CYCLE_LENGTH) ||
            !valid_index(video, "fine_x_scroll", 7) ||
            !valid_index(video, "background_page", 1) ||
            !valid_index(video, "sprite_page", 1)) return false;
        json_t* sprites = json_object_get(video, "scanline_sprites");
        std::string indices;
        if (sprites && (!decode_memory(sprites, 8, indices) ||
            !std::all_of(indices.begin(), indices.end(), [](unsigned char i) { return i < 64; })))
            return false;
        if (json_integer_value(json_object_get(video, "pipeline_state")) == 1 &&
            json_integer_value(json_object_get(video, "scanline")) >= VISIBLE_SCANLINES)
            return false;
        json_t* fetch = json_object_get(video, "chr_latch_fetches");
        if (fetch && !PPU::is_valid_latch_fetch_state(fetch)) return false;
        json_t* irq_fetches = json_object_get(video, "irq_sprite_addresses");
        if (irq_fetches && !PPU::is_valid_irq_fetch_state(irq_fetches)) return false;
        // load cartridge
        {
            json_t* json_data = json_object_get(rootJ, "cartridge");
            // if there is not cartridge data, there is no emulator state to
            // load, return
            if (!json_data) return true;
            json_t* rom_path_data = json_object_get(json_data, "rom_path");
            // if the cartridge does not have a ROM, there is no emulator
            // state to load, return
            if (!rom_path_data) return true;
            // make sure the ROM file still exists and is still valid
            if (!json_is_string(rom_path_data) ||
                json_string_length(rom_path_data) != std::strlen(json_string_value(rom_path_data)))
                return false;
            auto rom_path_string = json_string_value(rom_path_data);
            if (!ROM::is_valid_rom(rom_path_string)) return false;
            // load the game into the machine before loading the cartridge
            // data (because cartridge may be nullptr)
            std::unique_ptr<Cartridge> game(prepare_game(rom_path_string, json_data));
            if (!game || !valid_memory(picture, "ram",
                game->get_mapper()->getNameTableMirroring() == FOUR_SCREEN ? 0x1000 : 0x800))
                return false;
            delete install_game(game.release());
            cartridge->dataFromJson(json_data);
            picture_bus.update_mirroring();
        }
        // load controllers[0]
        {
            json_t* json_data = json_object_get(rootJ, "controllers[0]");
            if (json_data) controllers[0].dataFromJson(json_data);
        }
        // load controllers[1]
        {
            json_t* json_data = json_object_get(rootJ, "controllers[1]");
            if (json_data) controllers[1].dataFromJson(json_data);
        }
        // load bus
        {
            json_t* json_data = json_object_get(rootJ, "bus");
            if (json_data) bus.dataFromJson(json_data);
        }
        // load picture_bus
        {
            json_t* json_data = json_object_get(rootJ, "picture_bus");
            if (json_data) picture_bus.dataFromJson(json_data);
        }
        // load cpu
        {
            json_t* json_data = json_object_get(rootJ, "cpu");
            if (json_data) cpu.dataFromJson(json_data);
        }
        // load ppu
        {
            json_t* json_data = json_object_get(rootJ, "ppu");
            if (json_data) ppu.dataFromJson(json_data);
        }
        // load apu
        {
            json_t* json_data = json_object_get(rootJ, "apu");
            if (json_data) apu.dataFromJson(json_data);
        }
        return true;
    }
};

}  // namespace NES

#endif  // NES_EMULATOR_HPP
