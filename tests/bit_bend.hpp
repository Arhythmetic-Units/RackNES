// Bounded faults, recovery, filter selection and both expander layouts.
#ifndef RACKNES_TESTS_BIT_BEND_HPP
#define RACKNES_TESTS_BIT_BEND_HPP

static void check_bend_targets() {
    NES::Bend burst;
    burst.count = 2;
    burst.mask = 0x25;
    assert(burst.apply(0x0F) == 0x2A);
    burst.operation = NES::Bend::LOW;
    assert(burst.apply(0xFF) == 0xDA);
    burst.operation = NES::Bend::HIGH;
    NES::PictureBus bus;
    burst.start = 0x7FF;
    bus.bend_memory(burst);
    assert(bus.read(0x2000) == 0x25 && bus.read(0x2001) == 0);
    burst.target = NES::Bend::PALETTE;
    burst.mask = 0xFF;
    bus.bend_memory(burst);
    assert(bus.read_palette(0) == 63 && bus.read_palette(31) == 63);
    std::unique_ptr<NES::PPU> ppu(new NES::PPU);
    ppu->reset();
    ppu->bend_sprites(burst);
    ppu->set_OAM_address(255);
    assert(ppu->get_OAM_data() == 255);
    ppu->set_OAM_address(0);
    assert(ppu->get_OAM_data() == 255);

    NES::APU apu;
    apu.reset();
    apu.arm_bend(burst);
    apu.write(0x4015, 0);
    apu.write(0x4000, 0);
    apu.write(0x4004, 0);
    apu.write(0x400C, 5);
    apu_snapshot_t snapshot = {};
    apu.save(snapshot);
    assert(snapshot.w4015 == 0 && snapshot.w40xx[0] == 255);
    assert(snapshot.w40xx[4] == 255 && snapshot.w40xx[12] == 5);

    // The same backdrop must change with the filter and revert on fallback.
    bus.write(0x3F00, 0x16);
    auto render = [&](unsigned index) {
        ppu->reset();
        ppu->select_filter(index);
        ppu->set_mask(0);
        for (int i = 0; i < (NES::FRAME_END_SCANLINE + 1) * NES::SCANLINE_END_CYCLE + 1; ++i)
            ppu->cycle(bus);
        return ppu->get_screen_buffer()[100];
    };
    const auto composite = render(0);
    assert(render(3) != composite && render(4) != composite);
    assert(render(99) == composite);
}

static void check_bit_bend(bool relay, bool onLeft) {
    std::unique_ptr<RackNES> nes(new RackNES);
    BitBend bend;
    OutputGenie output;
    InputGenie input;
    nes->model = modelRackNES;
    bend.model = modelBitBend;
    bend.id = 91;
    output.model = modelOutputGenie;
    output.id = 92;
    input.model = modelInputGenie;
    input.id = 93;
    nes->id = 94;
    auto connect = [](Module& left, Module& right) {
        left.rightExpander.module = &right;
        right.leftExpander.module = &left;
    };
    const bool hasInput = relay || !onLeft;
    const bool hasOutput = relay || onLeft;
    if (hasInput) connect(input, *nes);
    if (hasOutput) connect(*nes, output);
    if (onLeft) {
        if (relay) connect(bend, input);
        else connect(bend, *nes);
    } else {
        if (relay) connect(output, bend);
        else connect(*nes, bend);
    }
    output.outputs[0].channels = 1;
    Module::ProcessArgs args = {};
    args.sampleRate = 48000.f;
    args.sampleTime = 1.f / args.sampleRate;
    auto flip = [](Module::Expander& side) {
        if (!side.messageFlipRequested) return;
        std::swap(side.producerMessage, side.consumerMessage);
        side.messageFlipRequested = false;
    };
    auto step = [&]() {
        bend.process(args);
        if (hasOutput) output.process(args);
        nes->processExpanders(args.frame);
        if (hasInput) input.process(args);
        flip(bend.leftExpander);
        flip(bend.rightExpander);
        flip(input.leftExpander);
        flip(input.rightExpander);
        flip(output.leftExpander);
        flip(output.rightExpander);
        flip(nes->leftExpander);
        flip(nes->rightExpander);
        ++args.frame;
    };
    auto checkLink = [](Module& module, int first, bool waiting, bool ready) {
        assert(module.lights[first].getBrightness() == (waiting ? 1.f : 0.f));
        assert(module.lights[first + 1].getBrightness() == (ready ? 1.f : 0.f));
    };
    auto checkSeam = [&](bool waiting, bool ready) {
        checkLink(bend, onLeft ? BitBend::RIGHT_LINK : BitBend::LEFT_LINK, waiting, ready);
        checkLink(bend, onLeft ? BitBend::LEFT_LINK : BitBend::RIGHT_LINK, false, false);
        if (!relay)
            checkLink(*nes, onLeft ? RackNES::INPUT_LINK : RackNES::OUTPUT_LINK, waiting, ready);
        else if (onLeft) checkLink(input, InputGenie::BEND_LINK, waiting, ready);
        else checkLink(output, OutputGenie::BEND_LINK, waiting, ready);
    };
    for (int i = 0; i < 5; ++i) step();
    checkSeam(true, false);
    assert(nes->lights[RackNES::OUTPUT_REVERSE].getBrightness() == (!relay && !onLeft));
    const char* path = ".build/bend.nes";
    sram_write_fixture(path, sram_image(2));
    load_rom(*nes, path);
    auto* ram = nes->emulator.get_memory_buffer();
    std::fill_n(ram, 2048, 0);
    bend.params[BitBend::TARGET].setValue(NES::Bend::CPU_RAM);
    for (auto& inputPort : bend.inputs) inputPort.channels = 1;
    bend.inputs[BitBend::CHANCE_CV].setVoltage(-10.f);
    step();
    bend.params[BitBend::BEND].setValue(1);
    for (int i = 0; i < 4; ++i) step();
    checkSeam(false, true);
    if (hasInput) checkLink(input, InputGenie::LINK, true, false);
    if (hasOutput) checkLink(output, OutputGenie::LINK, true, false);
    assert(!nes->emulator.has_backup());
    bend.params[BitBend::BEND].setValue(0);
    bend.inputs[BitBend::CHANCE_CV].setVoltage(10.f);
    bend.inputs[BitBend::BURST_CV].setVoltage(10.f);
    step();
    bend.inputs[BitBend::BEND_GATE].setVoltage(2.f);
    step();
    assert(!nes->emulator.has_backup());
    if (relay) step();
    step();
    assert(nes->emulator.has_backup());
    for (int i = 0; i < 6; ++i) step();
    assert(std::count(ram, ram + 2048, 0x25) == 32);
    bend.inputs[BitBend::BEND_GATE].setVoltage(0.f);
    step();
    bend.inputs[BitBend::BEND_GATE].setVoltage(10.f);
    bend.params[BitBend::RESTORE].setValue(1);
    for (int i = 0; i < 4; ++i) step();
    assert(std::count(ram, ram + 2048, 0) == 2048);
    bend.params[BitBend::RESTORE].setValue(0);
    bend.inputs[BitBend::BEND_GATE].setVoltage(0.f);
    // Forwarding also works before either Genie has a selected map.
    input.selectGame(PLUMBER);
    input.selectElement(0, 0);
    output.selectGame(PLUMBER);
    output.selectElement(0, 0);
    input.inputs[0].channels = 1;
    input.inputs[0].setVoltage(5.f);
    step();
    bend.params[BitBend::BEND].setValue(1);
    for (int i = 0; i < 5; ++i) step();
    checkSeam(false, true);
    if (hasInput) assert(ram[14] == 6);
    if (relay) {
        assert(input.lights[InputGenie::LINK + 1].getBrightness() == 1.f);
        assert(output.lights[OutputGenie::LINK + 1].getBrightness() == 1.f);
    }
    if (relay) assert(output.outputs[0].getVoltage() == 5.f);
    nes->emulator.restore();
    assert(std::count(ram, ram + 2048, 0) == 2048);
    input.inputs[0].channels = 0;
    bend.params[BitBend::BEND].setValue(0);
    step();
    step();
    ram[14] = 0;
    bend.params[BitBend::BEND].setValue(1);
    step();
    if (relay) step();
    auto& side = onLeft ? nes->leftExpander : nes->rightExpander;
    auto* previous = side.module;
    side.module = nullptr;
    nes->processExpanders(args.frame++);
    side.module = previous;
    nes->processExpanders(args.frame);
    auto& edge = relay ? (onLeft ? input.leftExpander : output.rightExpander) : side;
    edge.module = nullptr;
    (onLeft ? bend.rightExpander : bend.leftExpander).module = nullptr;
    for (int i = 0; i < 5; ++i) step();
    checkSeam(false, false);
    assert(std::count(ram, ram + 2048, 0) == 2048);
}

#endif  // RACKNES_TESTS_BIT_BEND_HPP
