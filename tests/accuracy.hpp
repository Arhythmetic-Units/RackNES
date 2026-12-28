// Adapted from nes-py 301da52f7f75de38 CPU, cartridge and picture bus tests.
// See docs/licenses/THIRD-PARTY.txt for the MIT notice.
#ifndef RACKNES_TESTS_ACCURACY_HPP
#define RACKNES_TESTS_ACCURACY_HPP

/// Verify aliases on reads, writes and the renderer's six-bit color path.
static void check_palette_aliases() {
    NES::PictureBus bus;
    for (int i = 0; i < 16; i += 4) {
        bus.write(0x3F10 + i, 0xC1 + i);
        assert(bus.read(0x3F00 + i) == 0xC1 + i);
        assert(bus.read_palette(0x10 + i) == 1 + i);
        bus.write(0x3FE0 + i, 2 + i);
        assert(bus.read(0x3F10 + i) == 2 + i);
    }
    bus.write(0x3FFF, 0x16);
    assert(bus.read(0x3F1F) == 0x16);
    bus.write(0x3EFF, 0x35);
    assert(bus.read(0x2EFF) == 0x35 && bus.read(0x3FFF) == 0x16);
}

static void check_nametable_aliases() {
    const char* path = ".build/nametables.nes";
    auto image = sram_image(0);
    image[6] = 8;
    sram_write_fixture(path, image);
    std::unique_ptr<NES::Cartridge> cart(NES::Cartridge::create(path, []() {}));
    assert(cart);
    NES::PictureBus bus;
    bus.set_mapper(cart->get_mapper());
    for (int i = 0; i < 4; ++i) bus.write(0x2000 + 0x400 * i, i + 1);
    for (int i = 0; i < 4; ++i) {
        assert(bus.read(0x3000 + 0x400 * i) == i + 1);
        bus.write(0x3000 + 0x400 * i, i + 5);
        assert(bus.read(0x2000 + 0x400 * i) == i + 5);
    }
    assert(std::remove(path) == 0);
}

/// PPUDATA decides buffering from the address before incrementing.
static void check_ppudata_boundary() {
    NES::PictureBus bus;
    std::unique_ptr<NES::PPU> ppu(new NES::PPU);
    const auto seek = [&](int address) {
        ppu->set_data_address(address >> 8);
        ppu->set_data_address(address & 0xFF);
    };
    for (int step : {1, 32}) {
        ppu->reset();
        ppu->control(step == 1 ? 0 : 4);
        bus.write(0x2000, 0x17);
        seek(0x2000);
        assert(ppu->get_data(bus) == 0);
        bus.write(0x3F00 - step, 0x28);
        bus.write(0x2F00, 0x2B);
        bus.write(0x3F00, 0x39);
        seek(0x3F00 - step);
        assert(ppu->get_data(bus) == 0x17);
        assert(ppu->get_data(bus) == 0x39);
        seek(0x2000);
        assert(ppu->get_data(bus) == 0x2B);
    }

    // After $3FFF the physical bus wraps to CHR RAM at $0000.
    const char* path = ".build/ppudata.nes";
    sram_write_fixture(path, sram_image(2));
    std::unique_ptr<NES::Cartridge> cart(NES::Cartridge::create(path, []() {}));
    assert(cart);
    bus.set_mapper(cart->get_mapper());
    ppu->control(0);
    seek(0x3FFF);
    ppu->set_data(bus, 0x1A);
    ppu->set_data(bus, 0x5C);
    assert(bus.read(0) == 0x5C);
    seek(0x3FFF);
    assert(ppu->get_data(bus) == 0x1A);
    ppu->get_data(bus);
    assert(ppu->get_data(bus) == 0x5C);
    assert(std::remove(path) == 0);
}

/// DCP $01FF,X with and without page crossing. PHP exposes hardware flags.
static void check_dcp() {
    struct Case {
        uint8_t initial, accumulator, flags, index;
    };
    const Case cases[] = {
        {0x40, 0x40, 0x01, 5},  // $40 - $3F = $01 with carry
        {0x01, 0x00, 0x03, 0},  // $00 - $00 = $00 with carry
        {0x00, 0x7F, 0x80, 5},  // $7F - $FF = $80 with borrow
        {0x00, 0x40, 0x00, 0},  // $40 - $FF = $41 with borrow
    };
    for (const auto& test : cases) {
        NES::CPU cpu;
        NES::MainBus bus;
        const uint8_t a = test.accumulator;
        const uint8_t program[] = {0xA2, test.index, 0xA9, a, 0xDF, 0xFF, 1, 0x08};
        std::copy(program, program + sizeof(program), bus.get_memory_buffer());
        bus.write(0x1FF + test.index, test.initial);
        json_t* start = json_pack("{s:i,s:i}", "register_PC", 0, "register_SP", 0xFD);
        cpu.dataFromJson(start);
        json_decref(start);
        for (int i = 0; i < 11; ++i) cpu.cycle(bus);
        assert(bus.read(0x1FF + test.index) == static_cast<uint8_t>(test.initial - 1));
        json_t* state = cpu.dataToJson();
        assert(json_integer_value(json_object_get(state, "register_PC")) == 7);
        assert(json_integer_value(json_object_get(state, "register_A")) == a);
        assert(json_integer_value(json_object_get(state, "register_X")) == test.index);
        json_decref(state);
        cpu.cycle(bus);
        assert((bus.read(0x1FD) & 0x30) == 0x30);  // PHP ran on cycle 12.
        assert((bus.read(0x1FD) & 0x83) == test.flags);
    }
}

/// A failed replacement must leave both the live machine and SAVE slot intact.
static void check_rom_payloads() {
    const char* path = ".build/payload.nes";
    std::unique_ptr<NES::Emulator> emulator(new NES::Emulator);
    for (int mapper = 0; mapper <= 3; ++mapper) {
        auto image = sram_image(mapper);
        sram_write_fixture(path, image);
        assert(emulator->load_game(path));
        emulator->get_memory_buffer()[0] = 0x47;
        emulator->save();
        emulator->get_memory_buffer()[0] = 0x53;
        for (int i = 0; i < 7; ++i) {
            auto bad = image;
            if (i == 0) bad.pop_back();
            if (i == 1) bad.resize(16 + 0x8000 - 1);
            if (i == 2) bad.resize(15);
            if (i == 3) bad[0] = 0;
            if (i == 4) bad[4] = 0;
            if (i == 5) {
                bad[6] |= 4;
                bad.insert(bad.begin() + 16, 512, 0xEA);
            }
            if (i == 6) { bad[7] = 8; bad[9] = 1; }
            sram_write_fixture(path, bad);
            assert(!emulator->load_game(path));
            assert(!NES::ROM::is_valid_rom(path));
            json_t* patch = json_pack("{s:{s:s}}", "cartridge", "rom_path", path);
            assert(!emulator->dataFromJson(patch));
            json_decref(patch);
            assert(emulator->get_memory_buffer()[0] == 0x53 && emulator->has_backup());
        }
        emulator->restore();
        assert(emulator->get_memory_buffer()[0] == 0x47);
    }
    assert(std::remove(path) == 0);
}

#endif  // RACKNES_TESTS_ACCURACY_HPP
