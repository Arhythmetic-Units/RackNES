// Focused regression checks against the actual CV Genie module and Rack SDK.
#include <cassert>
#include <cstdio>
#include <limits>

#include "../src/CVGenie.cpp"

Plugin* plugin_instance = nullptr;
static Model racknesModel;
Model* modelRackNES = &racknesModel;
using Genie = CVGenie<8, 0>;

/// A real Rack Module neighbor with the same two-buffer expander contract.
struct Fixture {
    Genie genie;
    Module parent;
    GenieRequest messages[2];
    Module::ProcessArgs args = {};

    Fixture() {
        parent.model = modelRackNES;
        parent.leftExpander.producerMessage = &messages[0];
        parent.leftExpander.consumerMessage = &messages[1];
        genie.rightExpander.module = &parent;
        assert(genie.requestedElement[0].is_lock_free());
        args.sampleRate = 48000.f;
        args.sampleTime = 1.f / args.sampleRate;
    }

    void connect(int row, float voltage) {
        // Rack's engine, rather than Port::setChannels(), connects a port.
        genie.inputs[row].channels = 1;
        genie.inputs[row].setVoltage(voltage);
    }

    uint16_t* process() {
        genie.process(args);
        return static_cast<GenieRequest*>(parent.leftExpander.producerMessage)->pairs;
    }

    void flip() {
        std::swap(parent.leftExpander.producerMessage,
                  parent.leftExpander.consumerMessage);
    }
};

void check_unassigned_and_invalid_selections() {
    Fixture f;
    f.connect(0, 5.f);
    assert(f.process()[0] == 0);
    assert(f.genie.gameMap.getNumCheats() == 0);
    assert(f.genie.gameMap.getName(-1) == "Unassigned");
    assert(f.genie.gameMap.getGameName(999) == "No Game Selected");
    f.genie.onRandomize();
    for (int row = 0; row < 8; row++) assert(f.genie.memLoc[row] == -1);
    for (int game : {-1, static_cast<int>(NUM_GAMES), 999}) {
        f.genie.gameMap.setGame(game);
        for (int element : {-1, 53, 999}) {
            assert(f.genie.gameMap.getAddress(element) == 0);
            assert(f.genie.gameMap.getMinValue(element) == 0);
            assert(f.genie.gameMap.getMaxValue(element) == 0);
            assert(!f.genie.gameMap.isToggle(element));
        }
    }
    f.genie.selectGame(PLUMBER);
    f.genie.memLoc[0] = 53;
    assert(f.process()[0] == 0);
    f.genie.memLoc[0] = -1;
    assert(f.process()[0] == 0);
}

void check_continuous_voltage() {
    Fixture f;
    f.genie.selectGame(PLUMBER);
    f.genie.selectElement(0, 5);  // 0--255 horizontal level position.
    const float voltages[] = {-20.f, 0.f, 5.f, 10.f, 20.f};
    const uint16_t bytes[] = {0, 0, 127, 255, 255};
    for (int i = 0; i < 5; i++) {
        f.connect(0, voltages[i]);
        const auto* message = f.process();
        assert(message[0] == 0x006D && message[1] == bytes[i]);
    }
    for (float invalid : {std::numeric_limits<float>::quiet_NaN(),
                          std::numeric_limits<float>::infinity(),
                          -std::numeric_limits<float>::infinity()}) {
        f.connect(0, invalid);
        assert(f.process()[0] == 0);
    }
    f.genie.selectGame(TUNIC);
    f.genie.selectElement(0, 54);  // Nonzero lower endpoint, 8--255.
    f.connect(0, -10.f);
    assert(f.process()[1] == 8);
    f.connect(0, 5.f);
    assert(f.process()[1] == 131);
    f.connect(0, 20.f);
    assert(f.process()[1] == 255);
    f.genie.inputs[0].channels = 0;
    assert(f.process()[0] == 0);
}

void check_toggles_and_message_lifetime() {
    // Includes descending endpoints and a non-boolean maximum.
    const int games[] = {PLUMBER, TUNIC, TUNIC};
    const int elements[] = {14, 23, 33};
    const uint16_t low[] = {0, 128, 0};
    const uint16_t high[] = {46, 1, 2};
    for (int i = 0; i < 3; i++) {
        Fixture f;
        f.genie.selectGame(games[i]);
        f.genie.selectElement(0, elements[i]);
        f.connect(0, 0.f);
        assert(f.process()[0] == 0);
        f.connect(0, 2.f);
        assert(f.process()[1] == high[i]);
        // Deliberately leave old data in the other buffer: no repeated writes.
        f.flip();
        assert(f.process()[0] == 0);
        f.flip();
        assert(f.process()[0] == 0);
        f.connect(0, 1.f);  // Hysteresis: this does not re-arm the gate.
        assert(f.process()[0] == 0);
        f.connect(0, 5.f);
        assert(f.process()[0] == 0);
        f.connect(0, 0.f);
        assert(f.process()[0] == 0);
        f.connect(0, 5.f);
        assert(f.process()[1] == low[i]);
    }
}

void check_selection_handoff() {
    Fixture f;
    f.genie.selectGame(TUNIC);
    f.genie.selectElement(0, 54);
    f.connect(0, 5.f);
    GameItem<Genie> game;
    game.setModule(&f.genie);
    game.gameId = PLUMBER;
    game.onAction(event::Action());
    assert(f.genie.gameMap.gameId == TUNIC);  // UI only queues a change.
    assert(f.process()[0] == 0);
    assert(f.genie.gameMap.gameId == PLUMBER && f.genie.memLoc[0] == -1);
    ElementItem<Genie, 0> element;
    element.setModule(&f.genie);
    element.gameId = TUNIC;  // Menu was opened before the game changed.
    element.elementId = 5;
    element.onAction(event::Action());
    assert(f.process()[0] == 0 && f.genie.memLoc[0] == -1);
    element.gameId = PLUMBER;
    element.onAction(event::Action());
    assert(f.process()[0] == 0x006D);
    f.genie.onRandomize();
    for (int row = 0; row < 8; row++) {
        assert(f.genie.gameMap.getParameter(f.genie.memLoc[row]));
        assert(!f.genie.toggleState[row]);
    }
    f.genie.onReset();
    assert(f.process()[0] == 0 && f.genie.gameMap.gameId == -1);
    // Selecting another entry resets its toggle without a new module instance.
    f.genie.selectGame(PLUMBER);
    f.genie.selectElement(0, 14);
    f.connect(0, 0.f);
    f.process();
    f.connect(0, 5.f);
    assert(f.process()[1] == 46);
    f.genie.selectElement(0, 10);
    assert(!f.genie.toggleState[0]);
    f.connect(0, 0.f);
    f.process();
    f.connect(0, 5.f);
    assert(f.process()[1] == 1);
}

void check_patch_compatibility() {
    // Load the real legacy fixture's Genie data without loading its ROM/audio UI.
    json_error_t error;
    json_t* patch = json_load_file("../patches/debugCVGenie.vcv", 0, &error);
    assert(patch);
    json_t* modules = json_object_get(patch, "modules");
    bool foundGenie = false;
    size_t moduleIndex;
    json_t* moduleJ;
    json_array_foreach(modules, moduleIndex, moduleJ) {
        const char* model = json_string_value(json_object_get(moduleJ, "model"));
        if (!model || std::string(model) != "InputGenie") continue;
        Fixture legacy;
        legacy.genie.dataFromJson(json_object_get(moduleJ, "data"));
        assert(legacy.genie.gameMap.gameId == PLUMBER);
        assert(legacy.genie.memLoc[0] == 6);
        for (int row = 1; row < 8; row++) assert(legacy.genie.memLoc[row] == -1);
        legacy.connect(0, 5.f);
        assert(legacy.process()[0] == 0x0086 && legacy.process()[1] == 127);
        foundGenie = true;
    }
    assert(foundGenie);
    json_decref(patch);
    Fixture f;
    f.genie.selectGame(PLUMBER);
    f.genie.selectElement(0, 14);
    f.connect(0, 0.f);
    f.process();
    f.connect(0, 5.f);
    f.process();
    json_t* saved = f.genie.dataToJson();
    Fixture restored;
    restored.genie.dataFromJson(saved);
    assert(restored.genie.gameMap.gameId == PLUMBER);
    assert(restored.genie.memLoc[0] == 14 && restored.genie.toggleState[0]);
    restored.connect(0, 0.f);
    restored.process();
    restored.connect(0, 5.f);
    assert(restored.process()[1] == 0);  // Continue the saved toggle sequence.
    json_t* locations = json_object_get(saved, "Memory Locations");
    json_object_del(json_array_get(locations, 0), "Toggle State");
    restored.genie.dataFromJson(saved);
    assert(restored.genie.memLoc[0] == 14 && !restored.genie.toggleState[0]);
    // Oversized arrays, invalid indices/types, missing fields, and huge IDs.
    for (int i = 0; i < 12; i++) json_array_append_new(locations, json_object());
    json_object_set_new(json_array_get(locations, 0), "Location", json_integer(999999999999LL));
    json_object_set_new(json_array_get(locations, 1), "Location", json_string("5"));
    restored.genie.dataFromJson(saved);
    assert(restored.genie.memLoc[0] == -1 && restored.genie.memLoc[1] == -1);
    json_object_set_new(saved, "Game", json_integer(999999999999LL));
    restored.genie.dataFromJson(saved);
    assert(restored.genie.gameMap.gameId == -1);
    json_object_del(saved, "Game");
    restored.genie.dataFromJson(saved);
    assert(restored.genie.gameMap.gameId == -1);
    json_decref(saved);
}

void check_enemy_headings() {
    GameMap map;
    map.setGame(PLUMBER);
    for (int slot = 0; slot < 5; slot++) {
        assert(map.getAddress(27 + slot) == 0x0046 + slot);
        assert(map.getAddress(27 + slot) != map.getAddress(26));
    }
}

/// Exercise every catalog entry through real selection, CV, and JSON seams.
void check_catalog() {
    static_assert(PLUMBER == 0 && TUNIC == 1, "Legacy game IDs must not change");
    const char* expected_names[] = {
        "Super Mario Bros.", "The Legend of Zelda", "Mega Man", "Mega Man 2",
        "Castlevania", "Castlevania II: Simon's Quest", "Contra", "Metroid",
        "Ninja Gaiden", "Tetris (Nintendo)",
        "Super Mario Bros. 3",
        "Golf",
        "Tecmo Super Bowl",
        "DuckTales",
        "Dr. Mario",
        "Wario's Woods",
        "Bad News Baseball",
        "Excitebike",
        "Battletoads",
        "Donkey Kong",
        "Spy Hunter",
        "Little League Baseball",
        "Paperboy",
        "Tecmo Bowl",
        "R.C. Pro-Am",
        "Mario Bros.",
        "Ice Climber",
        "Double Dragon",
        "Super Mario Bros. 2",
        "Xenophobe",
        "Galaga",
        "Pac-Man (Namco)",
        "Final Fantasy",
        "BurgerTime",
        "Jaws",
        "1942",
        "Volleyball",
        "Zelda II: The Adventure of Link",
        "10-Yard Fight",
        "Baseball Simulator 1.000",
        "The Blue Marlin",
        "Baseball",
        "Teenage Mutant Ninja Turtles",
        "Pro Wrestling",
        "Dragon Warrior II",
        "Bomberman II",
        "Hydlide",
        "Tecmo NBA Basketball",
        "Mega Man 3",
        "Mega Man 4",
        "Mega Man 5",
        "Mega Man 6",
        "Mike Tyson's Punch-Out!!",
        "Kirby's Adventure",
        "Ninja Gaiden II",
        "Ninja Gaiden III",
        "Super C",
        "Adventure Island",
        "Adventure Island II",
        "Adventure Island 3",
        "Batman: The Video Game",
        "Batman Returns",
        "Bionic Commando",
        "Blaster Master",
        "Bomberman",
        "Bubble Bobble",
        "Chip 'n Dale: Rescue Rangers",
        "Chip 'n Dale: Rescue Rangers 2",
        "Double Dragon II",
        "Double Dragon III",
        "Dragon Warrior",
        "DuckTales 2",
        "Galaxy 5000",
        "Gradius",
        "Gun.Smoke",
        "Jackal",
        "Kid Icarus",
        "Kung Fu",
        "Life Force",
        "Marble Madness",
        "Metal Gear",
        "Phantom Fighter",
        "Rad Racer",
        "RoadBlasters",
        "RoboCop",
        "Rockin' Kats",
        "Rygar",
        "Shatterhand",
        "Slalom",
        "Snake Rattle n Roll",
        "StarTropics",
        "Tecmo World Wrestling",
        "Tetris 2",
        "Track & Field",
        "Track & Field II",
        "Xexyz",
        "StarTropics II: Zoda's Revenge",
        "R.C. Pro-Am II",
        "Balloon Fight",
        "The Rocketeer",
        "Orbit 16",
        "Pulse Bay",
        "Breakbeat Bandit",
        "Radio 1985",
        "Raster Dreams",
        "Chaos Cartridge",
        "Bit Crusher",
        "Noise Department",
        "Trash Dash",
        "Trash Dash 3"
    };
    static_assert(NUM_GAMES == 110, "Update the catalog coverage checks");
    static_assert(sizeof(expected_names) / sizeof(*expected_names) == NUM_GAMES,
        "Check every saved game ID");
    assert(games[PLUMBER].count == 53 && games[TUNIC].count == 55);
    Fixture menu_fixture;
    menu_fixture.genie.selectGame(TUNIC);
    GameChoice<Genie> choice;
    choice.setModule(&menu_fixture.genie);
    ui::Menu menu;
    choice.appendGameItems(&menu);
    std::string previous;
    unsigned menu_count = 0;
    for (auto* child : menu.children) {
        auto* item = dynamic_cast<GameItem<Genie>*>(child);
        if (!item) continue;  // Skip the menu label.
        const int menu_game = item->gameId;
        assert(GameMap::isValidGame(menu_game));
        assert(previous < item->text);
        previous = item->text;
        assert(item->text == expected_names[menu_game]);
        assert(item->rightText == CHECKMARK(menu_game == TUNIC));
        item->onAction(event::Action());
        menu_fixture.process();
        assert(menu_fixture.genie.gameMap.gameId == menu_game);
        menu_count++;
    }
    assert(menu_count == NUM_GAMES);
    for (int game = 0; game < NUM_GAMES; game++) {
        Fixture f;
        GameItem<Genie> item;
        item.setModule(&f.genie);
        item.gameId = static_cast<GameIds>(game);
        item.onAction(event::Action());
        f.process();
        assert(f.genie.gameMap.gameId == game);
        assert(f.genie.gameMap.getGameName(game) == expected_names[game]);
        const unsigned count = f.genie.gameMap.getNumCheats();
        assert(count > 0);
        assert(!f.genie.gameMap.getParameter(count));
        for (unsigned index = 0; index < count; index++) {
            const auto* parameter = f.genie.gameMap.getParameter(index);
            assert(parameter && !parameter->name.empty());
            assert(parameter->address > 0 && parameter->address < 0x0800);
            if (game > TUNIC) {
                assert(parameter->minimum < parameter->maximum);
                for (unsigned other = 0; other < index; other++) {
                    const auto* prior = f.genie.gameMap.getParameter(other);
                    assert(prior->address != parameter->address);
                    assert(prior->name != parameter->name);
                }
            }
            f.genie.selectElement(0, index);
            f.connect(0, 0.f);
            auto* message = f.process();
            if (parameter->mapping == Mapping::Trigger) {
                assert(message[0] == 0);
                f.connect(0, 5.f);
                message = f.process();
                assert(message[0] == parameter->address && message[1] == 1);
                assert(f.process()[0] == 0);
            } else if (parameter->toggle) {
                assert(message[0] == 0);
                f.connect(0, 5.f);
                message = f.process();
                assert(message[0] == parameter->address);
                assert(message[1] == parameter->maximum);
                assert(f.process()[0] == 0);
                f.connect(0, 0.f);
                f.process();
                f.connect(0, 5.f);
                message = f.process();
                assert(message[0] == parameter->address);
                assert(message[1] == parameter->minimum);
            } else {
                assert(message[0] == parameter->address);
                assert(message[1] == parameter->minimum);
                f.connect(0, 10.f);
                message = f.process();
                assert(message[0] == parameter->address);
                assert(message[1] == parameter->maximum);
            }
            json_t* saved = f.genie.dataToJson();
            if (game == RASTER_DREAMS)
                assert(json_integer_value(json_object_get(saved, "Game")) == 104);
            if (game == CHAOS_CARTRIDGE)
                assert(json_integer_value(json_object_get(saved, "Game")) == 105);
            if (game == RADIO_1985)
                assert(json_integer_value(json_object_get(saved, "Game")) == 103);
            Fixture restored;
            restored.genie.dataFromJson(saved);
            json_decref(saved);
            assert(restored.genie.gameMap.gameId == game);
            assert(restored.genie.memLoc[0] == static_cast<int>(index));
            assert(restored.genie.gameMap.getAddress(restored.genie.memLoc[0]) ==
                   parameter->address);
            restored.connect(0, parameter->toggle || parameter->mapping == Mapping::Trigger ? 0.f : 10.f);
            auto* restored_message = restored.process();
            if (parameter->toggle || parameter->mapping == Mapping::Trigger) {
                assert(restored_message[0] == 0);
                restored.connect(0, 5.f);
                restored_message = restored.process();
            }
            assert(restored_message[0] == parameter->address);
            assert(restored_message[1] == parameter->maximum);
            f.genie.inputs[0].channels = 0;
            assert(f.process()[0] == 0);
            f.flip();
            assert(f.process()[0] == 0);
        }
        f.genie.onRandomize();
        for (int row = 0; row < 8; row++)
            assert(f.genie.gameMap.getParameter(f.genie.memLoc[row]));
    }
    // Independently reviewed anchors catch map/count/pointer mismatches.
    assert(games[MEGA_MAN].parameters[0].address == 0x006A);
    assert(games[MEGA_MAN].parameters[0].maximum == 28);
    assert(games[MEGA_MAN_2].parameters[3].address == 0x00A7);
    assert(games[MEGA_MAN_2].parameters[3].maximum == 4);
    assert(games[CASTLEVANIA].parameters[2].minimum == 1);
    assert(games[CASTLEVANIA_2].parameters[3].address == 0x0420);
    assert(games[CONTRA].parameters[8].address == 0x00AB);
    assert(games[CONTRA].parameters[8].maximum == 4);
    assert(games[METROID].parameters[2].address == 0x010E);
    assert(games[METROID].parameters[2].toggle);
    assert(games[NINJA_GAIDEN].parameters[2].maximum == 16);
    assert(games[TETRIS].parameters[1].address == 0x0041);
    assert(games[TETRIS].parameters[1].maximum == 19);
    assert(games[SUPER_MARIO_BROS_3].parameters[0].address == 0x04D6);
    assert(games[SUPER_MARIO_BROS_2].parameters[3].address == 0x061E);
    assert(games[MEGA_MAN_3].parameters[3].address == 0x073B);
    assert(games[THE_ROCKETEER].parameters[0].maximum == 60);
}

void check_rom_selection() {
    const uint32_t crc[] = {
        0xD445F698, 0x3FE272FB, 0x6EE4BB0A, 0x0FCFC04D, 0x0AC1AA8F,
        0xC471E42D, 0xF6035030, 0x70080810, 0x7C4A72D8, 0x1394F57E,
        0xA0B0B742, 0xE7D2C49D, 0x179A0D57, 0xEFB09075, 0x198C2F41,
        0xF79A75D7, 0x40DAFCBA, 0x49AEB3A6, 0x279710DC, 0x6F97C721,
        0xC7197FB1, 0x859C65E1, 0x32086826, 0xCE00022D, 0xDD062F9C,
        0xC4C3949A, 0xFB98D46E, 0x0F1CC048, 0x57AC67AF, 0x711896B8,
        0x1DB07C0D, 0x9E4E9CC2, 0xCEBD2A31, 0xDAF9D7E3, 0x27D14A54,
        0x171251E3, 0x27777635, 0xBA322865, 0x3D564757, 0x1F6EA423,
        0xF37BEFD5, 0xAFDCBD24, 0xEE921D8E, 0xE6F08E93, 0x8C5A784E,
        0x1EBB5B42, 0x77BF8B23, 0x2651F227, 0x603AAA57, 0x2BC67AA8,
        0x3EDCF7E8, 0x988798A8, 0x92A2185C, 0xD7794AFC, 0xB780521C,
        0x902E3168, 0x305B4E62, 0xF8A713BE, 0x771C8855, 0xBFBFD25D,
        0x13C6617E, 0xC247A23D, 0xD2574720, 0x3F0FD764, 0xDB9DCF89,
        0x5E900522, 0x8BF29CB6, 0xFC5783A7, 0x13C774DD, 0x50FD0CC6,
        0x3B3F88F0, 0x73C7FCF4, 0x1D20A5C6, 0x350D835E, 0xA8784932,
        0x1D5B03A5, 0xD9F0749F, 0xD5C64257, 0xC4BC85A2, 0x09874777,
        0x817431EC, 0xCC37094C, 0x8B9D3E9C, 0x8ADA3497, 0x192D546F,
        0x8927FD4C, 0xB3783F2A, 0xAA20F73D, 0x86670C93, 0xFDF4569B,
        0x889129CB, 0x7FF76219, 0x9C537919, 0x9C9F3571, 0x09C083B7,
        0xB1612FE6, 0xD054FFB0, 0x9EDD2159, 0x401349A8, 0x1D6DECCC, 0xB976907C,
        0x3CB3E1C7, 0x4CD04D58, 0x66DCBAC3, 0x5C3AC50C, 0x79D675C6, 0x9452BA0C,
        0x29938247, 0x391BF40E, 0xF833F9A1
    };
    static_assert(sizeof(crc) / sizeof(*crc) == NUM_GAMES, "Check every cartridge");
    Fixture f;
    auto* reply = static_cast<GenieReply*>(f.genie.rightExpander.consumerMessage);
    reply->source = f.parent.id;
    reply->frame = f.args.frame - 1;
    OutputGenie output;
    output.leftExpander.module = &f.parent;
    output.outputs[0].channels = 1;
    GenieRequest read;
    f.parent.rightExpander.producerMessage = &read;
    auto* sample = static_cast<GenieReply*>(output.leftExpander.consumerMessage);
    sample->source = f.parent.id;
    sample->frame = f.args.frame - 1;
    sample->ready = true;
    f.connect(0, 5.f);
    for (size_t game = 0; game < sizeof(crc) / sizeof(crc[0]); ++game) {
        reply->romIdentity = uint64_t(crc[game]) + 1;
        assert(f.process()[0] == 0);
        assert(f.genie.gameMap.gameId == static_cast<int>(game));
        f.genie.selectElement(0, 0);
        f.process();
        assert(f.genie.memLoc[0] == 0);
        assert(f.messages[0].romIdentity == reply->romIdentity);

        sample->romIdentity = reply->romIdentity;
        output.process(f.args);
        assert(output.gameMap.gameId == static_cast<int>(game));
        assert(read.pairs[0] == 0);
        for (unsigned index = 0; index < output.gameMap.getNumCheats(); ++index) {
            const auto& parameter = *output.gameMap.getParameter(index);
            output.selectElement(0, index);
            sample->address[0] = parameter.address;
            sample->value[0] = parameter.minimum;
            output.process(f.args);
            assert(read.pairs[0] == parameter.address);
            const bool pitch = parameter.mapping == Mapping::Pitch;
            assert(output.outputs[0].getVoltage() == (pitch ? (parameter.minimum - 60) / 12.f : 0.f));
            sample->value[0] = parameter.maximum;
            output.process(f.args);
            assert(output.outputs[0].getVoltage() == (pitch ? (parameter.maximum - 60) / 12.f : 10.f));
        }
    }
    // Both alternate releases bind on the output side too. Same-map
    // revisions retain rows, and a saved override is local to its expander.
    sample->romIdentity = uint64_t(crc[CASTLEVANIA]) + 1;
    output.process(f.args);
    output.selectElement(0, 2);
    sample->romIdentity = 0xB668C7FCULL + 1;
    output.process(f.args);
    assert(output.gameMap.gameId == CASTLEVANIA && output.memLoc[0] == 2);
    sample->romIdentity = 0xEAF7ED72ULL + 1;
    output.process(f.args);
    assert(output.gameMap.gameId == TUNIC && output.memLoc[0] == -1);
    output.requestedGame = MEGA_MAN_3;
    output.process(f.args);
    output.selectElement(0, 3);
    json_t* override_data = output.dataToJson();
    output.dataFromJson(override_data);
    json_decref(override_data);
    output.process(f.args);
    assert(output.gameMap.gameId == MEGA_MAN_3 && read.pairs[0] == 0x073B);
    assert(f.genie.gameMap.gameId == TRASH_DASH_3);
    assert(f.genie.gameMap.getParameter(0)->maximum == 112);
    assert(f.genie.gameMap.getParameter(10)->maximum == 99);
    reply->romIdentity = uint64_t(crc[TRASH_DASH]) + 1;
    f.process();
    assert(f.genie.gameMap.gameId == TRASH_DASH);
    assert(f.genie.gameMap.getParameter(0)->maximum == 45);
    assert(f.genie.gameMap.getMaxValue(10) == 9);
    f.genie.selectElement(0, 10);
    for (auto campaign : {DASH_CAMPAIGN_CRC, DASH_CUES_CRC, DASH_PENNY_CRC,
                          DASH_STORY_CRC, DASH_SCENERY_CRC, DASH_TRAILS_CRC}) {
        reply->romIdentity = uint64_t(campaign) + 1;
        f.process();
        assert(f.genie.memLoc[0] == 10 && f.genie.gameMap.getMaxValue(10) == 32);
    }
    reply->romIdentity = 0xFC8F9D21ULL + 1;
    f.process();
    assert(f.genie.gameMap.gameId == TRASH_DASH);
    assert(f.genie.gameMap.getMaxValue(10) == 9);
    sample->romIdentity = 1;
    output.process(f.args);
    assert(output.gameMap.gameId == -1 && read.pairs[0] == 0);

    reply->romIdentity = 0xB668C7FCULL + 1;
    f.process();
    assert(f.genie.gameMap.gameId == CASTLEVANIA);
    f.genie.requestedGame = TUNIC;
    f.process();
    f.genie.selectElement(0, 1);
    f.genie.toggleState[0] = true;
    json_t* saved = f.genie.dataToJson();
    f.genie.dataFromJson(saved);
    f.process();
    assert(f.genie.gameMap.gameId == TUNIC && f.genie.memLoc[0] == 1);
    assert(f.genie.toggleState[0]);
    reply->romIdentity = 0xEAF7ED72ULL + 1;
    f.process();
    assert(f.genie.memLoc[0] == 1 && f.genie.toggleState[0]);
    reply->romIdentity = 1;  // Unknown payload with CRC zero.
    assert(f.process()[0] == 0);
    assert(f.genie.gameMap.gameId == -1 && f.genie.memLoc[0] == -1);
    assert(!f.genie.toggleState[0]);
    f.genie.requestedGame = METROID;
    f.process();
    assert(f.genie.gameMap.gameId == METROID);
    f.genie.onReset();
    f.process();
    assert(f.genie.gameMap.gameId == -1);
    json_object_del(saved, "ROM CRC32");
    f.genie.dataFromJson(saved);
    json_decref(saved);
    f.process();
    assert(f.genie.gameMap.gameId == TUNIC && f.genie.memLoc[0] == 1);
    reply->romIdentity = uint64_t(crc[PLUMBER]) + 1;
    f.genie.requestedElement[0].store({TUNIC, 1});
    assert(f.process()[0] == 0);
    assert(f.genie.gameMap.gameId == PLUMBER && f.genie.memLoc[0] == -1);
    f.genie.onReset();
    f.process();
    assert(f.genie.gameMap.gameId == PLUMBER);
}

int main() {
    // Rack's menu child cleanup uses the context's event state.
    Context context;
    context.event = new widget::EventState;
    contextSet(&context);
    check_unassigned_and_invalid_selections();
    check_continuous_voltage();
    check_toggles_and_message_lifetime();
    check_selection_handoff();
    check_patch_compatibility();
    check_enemy_headings();
    check_catalog();
    check_rom_selection();
    std::puts("CV Genie: selection, voltage, toggle, expander, and patch checks passed");
}
