// Memory map data from https://datacrystal.romhacking.net
// Original CV Genie maps and mapping interface developed by
// Lejandra Matos-Rodríguez (System Delexandra).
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

#ifndef GAME_MAPS_HPP_
#define GAME_MAPS_HPP_

#include <atomic>
#include <cstddef>
#include <string>
#include <cstdint>

/// Extra conversion rules for instruments with a dedicated RAM interface.
enum class Mapping { Linear, Stepped, Gate, Trigger, Pitch };

/// A memory location within a particular game.
struct GameParameter {
    /// the RAM address for the cheat code
    uint16_t address = 0x0000;
    /// the minimal value for the cheat parameter
    uint8_t minimum = 0x00;
    /// the maximal value for the cheat parameter
    uint8_t maximum = 0xFF;
    /// the string name of the cheat
    std::string name = "";
    /// sets whether this location has only two valid values. when true,
    /// CV Genie expects a trigger to flip the value from one to the other
    bool toggle = false;
    Mapping mapping = Mapping::Linear;

    /// @brief Initialize a new cheat parameter.
    ///
    /// @param address_ the RAM address for the cheat code
    /// @param minimum_ the minimal value for the cheat parameter
    /// @param maximum_ the maximal value for the cheat parameter
    /// @param name_ the string name of the cheat
    /// @param toggle_ whether this cheat code has only two values
    ///
    GameParameter(
        uint16_t address_,
        uint8_t minimum_,
        uint8_t maximum_,
        const std::string& name_,
        bool toggle_ = false
    ) :
        address(address_),
        minimum(minimum_),
        maximum(maximum_),
        name(name_),
        toggle(toggle_) { }

    GameParameter(uint16_t address, uint8_t minimum, uint8_t maximum,
                  const std::string& name, Mapping conversion) :
        GameParameter(address, minimum, maximum, name) {
        mapping = conversion;
    }
};

/// Serialized IDs: append new games; never reorder existing games.
enum GameIds {
    PLUMBER = 0,
    TUNIC = 1,
    MEGA_MAN = 2,
    MEGA_MAN_2 = 3,
    CASTLEVANIA = 4,
    CASTLEVANIA_2 = 5,
    CONTRA = 6,
    METROID = 7,
    NINJA_GAIDEN = 8,
    TETRIS = 9,
    SUPER_MARIO_BROS_3 = 10,
    GOLF = 11,
    TECMO_SUPER_BOWL = 12,
    DUCKTALES = 13,
    DR_MARIO = 14,
    WARIOS_WOODS = 15,
    BAD_NEWS_BASEBALL = 16,
    EXCITEBIKE = 17,
    BATTLETOADS = 18,
    DONKEY_KONG = 19,
    SPY_HUNTER = 20,
    LITTLE_LEAGUE_BASEBALL = 21,
    PAPERBOY = 22,
    TECMO_BOWL = 23,
    R_C_PRO_AM = 24,
    MARIO_BROS = 25,
    ICE_CLIMBER = 26,
    DOUBLE_DRAGON = 27,
    SUPER_MARIO_BROS_2 = 28,
    XENOPHOBE = 29,
    GALAGA = 30,
    PAC_MAN_NAMCO = 31,
    FINAL_FANTASY = 32,
    BURGERTIME = 33,
    JAWS = 34,
    GAME_1942 = 35,
    VOLLEYBALL = 36,
    ZELDA_II_THE_ADVENTURE_OF_LINK = 37,
    GAME_10_YARD_FIGHT = 38,
    BASEBALL_SIMULATOR_1_000 = 39,
    THE_BLUE_MARLIN = 40,
    BASEBALL = 41,
    TEENAGE_MUTANT_NINJA_TURTLES = 42,
    PRO_WRESTLING = 43,
    DRAGON_WARRIOR_II = 44,
    BOMBERMAN_II = 45,
    HYDLIDE = 46,
    TECMO_NBA_BASKETBALL = 47,
    MEGA_MAN_3 = 48,
    MEGA_MAN_4 = 49,
    MEGA_MAN_5 = 50,
    MEGA_MAN_6 = 51,
    MIKE_TYSONS_PUNCH_OUT = 52,
    KIRBYS_ADVENTURE = 53,
    NINJA_GAIDEN_II = 54,
    NINJA_GAIDEN_III = 55,
    SUPER_C = 56,
    ADVENTURE_ISLAND = 57,
    ADVENTURE_ISLAND_II = 58,
    ADVENTURE_ISLAND_3 = 59,
    BATMAN_THE_VIDEO_GAME = 60,
    BATMAN_RETURNS = 61,
    BIONIC_COMMANDO = 62,
    BLASTER_MASTER = 63,
    BOMBERMAN = 64,
    BUBBLE_BOBBLE = 65,
    CHIP_N_DALE_RESCUE_RANGERS = 66,
    CHIP_N_DALE_RESCUE_RANGERS_2 = 67,
    DOUBLE_DRAGON_II = 68,
    DOUBLE_DRAGON_III = 69,
    DRAGON_WARRIOR = 70,
    DUCKTALES_2 = 71,
    GALAXY_5000 = 72,
    GRADIUS = 73,
    GUN_SMOKE = 74,
    JACKAL = 75,
    KID_ICARUS = 76,
    KUNG_FU = 77,
    LIFE_FORCE = 78,
    MARBLE_MADNESS = 79,
    METAL_GEAR = 80,
    PHANTOM_FIGHTER = 81,
    RAD_RACER = 82,
    ROADBLASTERS = 83,
    ROBOCOP = 84,
    ROCKIN_KATS = 85,
    RYGAR = 86,
    SHATTERHAND = 87,
    SLALOM = 88,
    SNAKE_RATTLE_N_ROLL = 89,
    STARTROPICS = 90,
    TECMO_WORLD_WRESTLING = 91,
    TETRIS_2 = 92,
    TRACK_FIELD = 93,
    TRACK_FIELD_II = 94,
    XEXYZ = 95,
    STARTROPICS_II_ZODAS_REVENGE = 96,
    R_C_PRO_AM_II = 97,
    BALLOON_FIGHT = 98,
    THE_ROCKETEER = 99,
    ORBIT_16 = 100,
    PULSE_BAY = 101,
    BREAKBEAT_BANDIT = 102,
    RADIO_1985 = 103,
    RASTER_DREAMS = 104,
    CHAOS_CARTRIDGE = 105,
    BIT_CRUSHER = 106,
    NOISE_DEPARTMENT = 107,
    TRASH_DASH = 108,
    TRASH_DASH_3 = 109,
    NUM_GAMES
};

/// Preserve the development catalog's saved ID while slots 101 and 102
/// are reserved for other cartridges. Menu indices remain contiguous.
static constexpr int RADIO_PATCH_ID = 103;
static constexpr int CHAOS_PATCH_ID = 105;

static constexpr uint32_t DASH_CAMPAIGN_CRC = 0x3205B738;
static constexpr uint32_t DASH_CUES_CRC = 0x69150F9F;
static constexpr uint32_t DASH_PENNY_CRC = 0xCAD077BE;
static constexpr uint32_t DASH_STORY_CRC = 0x932CA6D4;
static constexpr uint32_t DASH_SCENERY_CRC = 0x62BB44C7;
static constexpr uint32_t DASH_TRAILS_CRC = 0x94F04AEB;

/// Match only listed headerless PRG + CHR payloads. See docs/game-maps.md.
inline int gameForCRC(uint32_t crc) {
    switch (crc) {
        case 0xD445F698: return PLUMBER;
        case 0x3FE272FB:
        case 0xEAF7ED72: return TUNIC;
        case 0x6EE4BB0A: return MEGA_MAN;
        case 0x0FCFC04D: return MEGA_MAN_2;
        case 0x0AC1AA8F:
        case 0xB668C7FC: return CASTLEVANIA;
        case 0xC471E42D: return CASTLEVANIA_2;
        case 0xF6035030: return CONTRA;
        case 0x70080810: return METROID;
        case 0x7C4A72D8: return NINJA_GAIDEN;
        case 0x1394F57E: return TETRIS;
        case 0xA0B0B742: return SUPER_MARIO_BROS_3;
        case 0xE7D2C49D: return GOLF;
        case 0x179A0D57: return TECMO_SUPER_BOWL;
        case 0xEFB09075: return DUCKTALES;
        case 0x198C2F41: return DR_MARIO;
        case 0xF79A75D7: return WARIOS_WOODS;
        case 0x40DAFCBA: return BAD_NEWS_BASEBALL;
        case 0x49AEB3A6: return EXCITEBIKE;
        case 0x279710DC: return BATTLETOADS;
        case 0x6F97C721: return DONKEY_KONG;
        case 0xC7197FB1: return SPY_HUNTER;
        case 0x859C65E1: return LITTLE_LEAGUE_BASEBALL;
        case 0x32086826: return PAPERBOY;
        case 0xCE00022D: return TECMO_BOWL;
        case 0xDD062F9C: return R_C_PRO_AM;
        case 0xC4C3949A: return MARIO_BROS;
        case 0xFB98D46E: return ICE_CLIMBER;
        case 0x0F1CC048: return DOUBLE_DRAGON;
        case 0x57AC67AF: return SUPER_MARIO_BROS_2;
        case 0x711896B8: return XENOPHOBE;
        case 0x1DB07C0D: return GALAGA;
        case 0x9E4E9CC2: return PAC_MAN_NAMCO;
        case 0xCEBD2A31: return FINAL_FANTASY;
        case 0xDAF9D7E3: return BURGERTIME;
        case 0x27D14A54: return JAWS;
        case 0x171251E3: return GAME_1942;
        case 0x27777635: return VOLLEYBALL;
        case 0xBA322865: return ZELDA_II_THE_ADVENTURE_OF_LINK;
        case 0x3D564757: return GAME_10_YARD_FIGHT;
        case 0x1F6EA423: return BASEBALL_SIMULATOR_1_000;
        case 0xF37BEFD5: return THE_BLUE_MARLIN;
        case 0xAFDCBD24: return BASEBALL;
        case 0xEE921D8E: return TEENAGE_MUTANT_NINJA_TURTLES;
        case 0xE6F08E93: return PRO_WRESTLING;
        case 0x8C5A784E: return DRAGON_WARRIOR_II;
        case 0x1EBB5B42: return BOMBERMAN_II;
        case 0x77BF8B23: return HYDLIDE;
        case 0x2651F227: return TECMO_NBA_BASKETBALL;
        case 0x603AAA57: return MEGA_MAN_3;
        case 0x2BC67AA8: return MEGA_MAN_4;
        case 0x3EDCF7E8: return MEGA_MAN_5;
        case 0x988798A8: return MEGA_MAN_6;
        case 0x92A2185C: return MIKE_TYSONS_PUNCH_OUT;
        case 0xD7794AFC: return KIRBYS_ADVENTURE;
        case 0xB780521C: return NINJA_GAIDEN_II;
        case 0x902E3168: return NINJA_GAIDEN_III;
        case 0x305B4E62: return SUPER_C;
        case 0xF8A713BE: return ADVENTURE_ISLAND;
        case 0x771C8855: return ADVENTURE_ISLAND_II;
        case 0xBFBFD25D: return ADVENTURE_ISLAND_3;
        case 0x13C6617E: return BATMAN_THE_VIDEO_GAME;
        case 0xC247A23D: return BATMAN_RETURNS;
        case 0xD2574720: return BIONIC_COMMANDO;
        case 0x3F0FD764: return BLASTER_MASTER;
        case 0xDB9DCF89: return BOMBERMAN;
        case 0x5E900522: return BUBBLE_BOBBLE;
        case 0x8BF29CB6: return CHIP_N_DALE_RESCUE_RANGERS;
        case 0xFC5783A7: return CHIP_N_DALE_RESCUE_RANGERS_2;
        case 0x13C774DD: return DOUBLE_DRAGON_II;
        case 0x50FD0CC6: return DOUBLE_DRAGON_III;
        case 0x3B3F88F0: return DRAGON_WARRIOR;
        case 0x73C7FCF4: return DUCKTALES_2;
        case 0x1D20A5C6: return GALAXY_5000;
        case 0x350D835E: return GRADIUS;
        case 0xA8784932: return GUN_SMOKE;
        case 0x1D5B03A5: return JACKAL;
        case 0xD9F0749F: return KID_ICARUS;
        case 0xD5C64257: return KUNG_FU;
        case 0xC4BC85A2: return LIFE_FORCE;
        case 0x09874777: return MARBLE_MADNESS;
        case 0x817431EC: return METAL_GEAR;
        case 0xCC37094C: return PHANTOM_FIGHTER;
        case 0x8B9D3E9C: return RAD_RACER;
        case 0x8ADA3497: return ROADBLASTERS;
        case 0x192D546F: return ROBOCOP;
        case 0x8927FD4C: return ROCKIN_KATS;
        case 0xB3783F2A: return RYGAR;
        case 0xAA20F73D: return SHATTERHAND;
        case 0x86670C93: return SLALOM;
        case 0xFDF4569B: return SNAKE_RATTLE_N_ROLL;
        case 0x889129CB: return STARTROPICS;
        case 0x7FF76219: return TECMO_WORLD_WRESTLING;
        case 0x9C537919: return TETRIS_2;
        case 0x9C9F3571: return TRACK_FIELD;
        case 0x09C083B7: return TRACK_FIELD_II;
        case 0xB1612FE6: return XEXYZ;
        case 0xD054FFB0: return STARTROPICS_II_ZODAS_REVENGE;
        case 0x9EDD2159: return R_C_PRO_AM_II;
        case 0x401349A8: return BALLOON_FIGHT;
        case 0xB976907C: return ORBIT_16;
        case 0x3CB3E1C7: return PULSE_BAY;
        case 0x4CD04D58:
        case 0x8096F1A8: return BREAKBEAT_BANDIT;
        case 0x66DCBAC3: return RADIO_1985;
        case 0x1D6DECCC: return THE_ROCKETEER;
        case 0x65258BA5:  // Original visualizer
        case 0xE1D03BE8:  // Sonar without the score
        case 0x5C3AC50C: return RASTER_DREAMS;
        case 0x29938247: return NOISE_DEPARTMENT;
        case 0xFC8F9D21:
        case 0x7FB2C1E3:
        case 0x391BF40E:
        case 0xA17412B2:
        case 0xA2C45C4D:
        case 0xBE2AD410:
        case 0xA89DACD2:
        case DASH_CAMPAIGN_CRC:
        case DASH_CUES_CRC:
        case DASH_PENNY_CRC:
        case DASH_STORY_CRC:
        case DASH_SCENERY_CRC:
        case DASH_TRAILS_CRC: return TRASH_DASH;
        case 0xF833F9A1:
        case 0x8F69B866:
        case 0x61A6BFF6:
        case 0xD2FDB2B2:
        case 0x2CC94456:
        case 0x0F48F6E4:
        case 0xDD5A4D67:
        case 0x7C4F7EA5:
        case 0x0DDE06AB:
        case 0x2127A5CB:
        case 0x8DB27BCE:
        case 0x6F6CF592:
        case 0xD23C0FC9:
        case 0x0646AC5A:
        case 0x809CA90A:
        case 0x26A36523:
        case 0x15C6D254:
        case 0xE804BAD9:
        case 0x2874CEFE:
        case 0xB47F9DA8:
        case 0x3132E27A:
        case 0xE89C169D:
        case 0xCD72C84D:
        case 0x966DAA34:
        case 0x4B83DDF5:
        case 0xE9365A3A:
        case 0xEA0F3429:
        case 0x1233DE14: return TRASH_DASH_3;
        case 0x724B47C1:
        case 0x9452BA0C: return BIT_CRUSHER;
        case 0x79D675C6: return CHAOS_CARTRIDGE;
        default: return -1;
    }
}

/// Parameters for the game "Super Mario Bros."
static const GameParameter PLUMBER_PARAMETERS[] = {
    GameParameter(0x000E, 0x00, 0x0C, "Player State"),
    GameParameter(0x001D, 0x00, 0x03, "Player Float State"),
    GameParameter(0x0033, 0x00, 0x02, "Player Facing Direction"),
    GameParameter(0x0045, 0x00, 0x02, "Player Moving Direction"),
    GameParameter(0x0700, 0x00, 0x28, "Player Horizontal Speed"),
    GameParameter(0x006D, 0x00, 0xFF, "Player Horizontal Level Position"),
    GameParameter(0x0086, 0x00, 0xFF, "Player Horizontal Screen Position"),
    GameParameter(0x00CE, 0x00, 0xFF, "Player Vertical Screen Position"),
    GameParameter(0x03C4, 0x00, 0xFF, "Player Palette"),
    GameParameter(0x06D5, 0x00, 0xFF, "Player Sprite State"),
    GameParameter(0x0704, 0x00, 0x01, "Player Swimming", true),
    GameParameter(0x0756, 0x00, 0x02, "Player Powerup State"),
    GameParameter(0x075A, 0x00, 0x62, "Player Lives"),
    GameParameter(0x075E, 0x00, 0x62, "Player Coins"),
    GameParameter(0x001B, 0x00, 0x2E, "Spawn Powerup", true),
    GameParameter(0x0039, 0x00, 0x03, "Spawned Powerup Type"),
    GameParameter(0x004B, 0x00, 0x02, "Mushroom Heading"),
    GameParameter(0x008C, 0x00, 0xFF, "Powerup Horizontal Screen Position"),
    GameParameter(0x00D4, 0x00, 0xFF, "Powerup Vertical Screen Position"),
    GameParameter(0x008D, 0x00, 0xFF, "Fireball Horizontal Screen Position"),
    GameParameter(0x00D5, 0x00, 0xFF, "Fireball Vertical Screen Position"),
    GameParameter(0x00A6, 0x00, 0xFF, "Fireball Vertical Speed"),
    GameParameter(0x0016, 0x00, 0x3C, "Enemy 1 Type"),
    GameParameter(0x0017, 0x00, 0x3C, "Enemy 2 Type"),
    GameParameter(0x0018, 0x00, 0x3C, "Enemy 3 Type"),
    GameParameter(0x0019, 0x00, 0x3C, "Enemy 4 Type"),
    GameParameter(0x001A, 0x00, 0x3C, "Enemy 5 Type"),
    // Enemy_MovingDir is $46 + enemy slot (SMB disassembly).
    // https://6502disassembly.com/nes-smb/SuperMarioBros.html#SymEnemy_MovingDir
    GameParameter(0x0046, 0x00, 0x02, "Enemy 1 Heading"),
    GameParameter(0x0047, 0x00, 0x02, "Enemy 2 Heading"),
    GameParameter(0x0048, 0x00, 0x02, "Enemy 3 Heading"),
    GameParameter(0x0049, 0x00, 0x02, "Enemy 4 Heading"),
    GameParameter(0x004A, 0x00, 0x02, "Enemy 5 Heading"),
    GameParameter(0x006E, 0x00, 0xFF, "Enemy 1 Horizontal Level Position"),
    GameParameter(0x006F, 0x00, 0xFF, "Enemy 2 Horizontal Level Position"),
    GameParameter(0x0070, 0x00, 0xFF, "Enemy 3 Horizontal Level Position"),
    GameParameter(0x0071, 0x00, 0xFF, "Enemy 4 Horizontal Level Position"),
    GameParameter(0x0072, 0x00, 0xFF, "Enemy 5 Horizontal Level Position"),
    GameParameter(0x0087, 0x00, 0xFF, "Enemy 1 Horizontal Screen Position"),
    GameParameter(0x0088, 0x00, 0xFF, "Enemy 2 Horizontal Screen Position"),
    GameParameter(0x0089, 0x00, 0xFF, "Enemy 3 Horizontal Screen Position"),
    GameParameter(0x008A, 0x00, 0xFF, "Enemy 4 Horizontal Screen Position"),
    GameParameter(0x008B, 0x00, 0xFF, "Enemy 5 Horizontal Screen Position"),
    GameParameter(0x00CF, 0x00, 0xFF, "Enemy 1 Vertical Screen Position"),
    GameParameter(0x00D0, 0x00, 0xFF, "Enemy 2 Vertical Screen Position"),
    GameParameter(0x00D1, 0x00, 0xFF, "Enemy 3 Vertical Screen Position"),
    GameParameter(0x00D2, 0x00, 0xFF, "Enemy 4 Vertical Screen Position"),
    GameParameter(0x00D3, 0x00, 0xFF, "Enemy 5 Vertical Screen Position"),
    GameParameter(0x00E7, 0x00, 0xFF, "Level Layout Address"),
    GameParameter(0x00E9, 0x00, 0xFF, "Enemy Layout Address"),
    GameParameter(0x075F, 0x00, 0x0A, "World Number"),
    GameParameter(0x0760, 0x00, 0x04, "Level Number"),
    GameParameter(0x0772, 0x00, 0x03, "Level State"),
    GameParameter(0x0773, 0x00, 0x04, "Level Palette")
};

/// Parameters for the game "The Legend of Zelda."
static const GameParameter TUNIC_PARAMETERS[] = {
    GameParameter(0x0513, 0x00, 0x01, "Candle On/Off", true),
    GameParameter(0x0523, 0x00, 0xFF, "Randomizer"),
    GameParameter(0x0526, 0x00, 0xFF, "Cave Return Screen"),
    GameParameter(0x052E, 0x00, 0x01, "Sword Disable", true),
    GameParameter(0x05F0, 0x00, 0xFF, "Frequency (Triangle)"),
    GameParameter(0x05F1, 0x00, 0x01, "Reverb (Triangle)", true),
    GameParameter(0x05F4, 0x00, 0xFF, "Rhythm"),
    GameParameter(0x0600, 0x00, 0xFF, "Song"),
    GameParameter(0x0607, 0x00, 0x80, "Jingle (Pulse 2)"),
    GameParameter(0x0604, 0x00, 0x80, "Jingle (Pulse 1)"),
    GameParameter(0x0606, 0x00, 0xFF, "Sound Effect"),
    GameParameter(0x060A, 0x00, 0xFF, "Song Position (Pulse 2)"),
    GameParameter(0x060B, 0x00, 0xFF, "Song Position (Pulse 1)"),
    GameParameter(0x060C, 0x00, 0xFF, "Song Position (Triangle)"),
    GameParameter(0x060D, 0x00, 0xFF, "Song Position (Noise)"),
    GameParameter(0x060F, 0x00, 0xFF, "Note Duration (Pulse 1)"),
    GameParameter(0x0610, 0x00, 0xFF, "Note Duration (Pulse 2)"),
    GameParameter(0x0611, 0x00, 0xFF, "Rhythm (Pulse 2)"),
    GameParameter(0x0612, 0x00, 0xFF, "Volume (Pulse 2)"),
    GameParameter(0x0613, 0x00, 0xFF, "Rhythm (Pulse 1)"),
    GameParameter(0x0614, 0x00, 0xFF, "Volume (Pulse 1)"),
    GameParameter(0x0615, 0x00, 0xFF, "Note Duration (Triangle)"),
    GameParameter(0x0616, 0x00, 0x01, "Note Delay"),
    GameParameter(0x0619, 0x80, 0x01, "Reverb (Pulse)", true),
    GameParameter(0x061E, 0x00, 0x01, "Triangle Freeze"),
    GameParameter(0x0656, 0x00, 0xFF, "B Item"),
    GameParameter(0x0657, 0x00, 0x03, "Sword Type"),
    GameParameter(0x0658, 0x00, 0xFF, "Bomb Count"),
    GameParameter(0x0659, 0x00, 0x02, "Arrow Type"),
    GameParameter(0x065A, 0x00, 0x01, "Bow Obtained", true),
    GameParameter(0x065B, 0x00, 0x02, "Candle Type"),
    GameParameter(0x065C, 0x00, 0x01, "Whistle Obtained", true),
    GameParameter(0x065D, 0x00, 0x01, "Food Obtained", true),
    GameParameter(0x065E, 0x00, 0x02, "Potion Type", true),
    GameParameter(0x065F, 0x00, 0x01, "Magical Rod Obtained", true),
    GameParameter(0x0660, 0x00, 0x01, "Raft Obtained", true),
    GameParameter(0x0661, 0x00, 0x01, "Magic Book Obtained", true),
    GameParameter(0x0662, 0x00, 0x02, "Ring Type"),
    GameParameter(0x0663, 0x00, 0x01, "Step Ladder Obtained", true),
    GameParameter(0x0664, 0x00, 0x01, "Magical Key Obtained", true),
    GameParameter(0x0665, 0x00, 0x01, "Power Bracelet Unlocked", true),
    GameParameter(0x0666, 0x00, 0x01, "Letter Obtained", true),
    GameParameter(0x0667, 0x00, 0xFF, "Compasses Obtained"),
    GameParameter(0x0668, 0x00, 0xFF, "Maps Obtained"),
    GameParameter(0x0669, 0x00, 0x01, "Lvl 9 Compass Obtained", true),
    GameParameter(0x066A, 0x00, 0x01, "Lvl 9 Map Obtained", true),
    GameParameter(0x066C, 0x00, 0x01, "Clock Obtained", true),
    GameParameter(0x066D, 0x00, 0xFF, "Rupee Count"),
    GameParameter(0x066E, 0x00, 0xFF, "Key Count"),
    GameParameter(0x066F, 0x00, 0xFF, "Health"),
    GameParameter(0x0671, 0x00, 0xFF, "Triforce Pieces"),
    GameParameter(0x0674, 0x00, 0x01, "Boomerang Obtained", true),
    GameParameter(0x0675, 0x00, 0x01, "Magic Boomerang Obtained", true),
    GameParameter(0x0676, 0x00, 0x01, "Magic Shield Obtained", true),
    GameParameter(0x67C, 0x08, 0xFF, "Max Bomb Count")
};

// New maps contain curated single-byte controls. See docs/game-maps.md for
// evidence, cartridge scope, range decisions, and gameplay-test limitations.
// Location indices are serialized: append entries within each map too.

/// Mega Man (NES): Data Crystal Mega_Man/RAM_map, Life & Weapon Energy.
static const GameParameter MEGA_MAN_PARAMETERS[] = {
    GameParameter(0x006A, 0x00, 0x1C, "Player Health"),
    GameParameter(0x00A6, 0x00, 0x63, "Player Lives"),
    GameParameter(0x0055, 0x00, 0x6F, "Invincibility Timer"),
    GameParameter(0x006B, 0x00, 0x1C, "Rolling Cutter Energy"),
    GameParameter(0x006C, 0x00, 0x1C, "Ice Slasher Energy"),
    GameParameter(0x006D, 0x00, 0x1C, "Hyper Bomb Energy"),
    GameParameter(0x006E, 0x00, 0x1C, "Fire Storm Energy"),
    GameParameter(0x006F, 0x00, 0x1C, "Thunder Beam Energy"),
    GameParameter(0x0070, 0x00, 0x1C, "Super Arm Energy"),
    GameParameter(0x0071, 0x00, 0x1C, "Magnet Beam Energy")
};

/// Mega Man 2: Data Crystal Mega_Man_2/RAM_map.
static const GameParameter MEGA_MAN_2_PARAMETERS[] = {
    GameParameter(0x0460, 0x00, 0xFF, "Player Horizontal Screen Position"),
    GameParameter(0x04A0, 0x00, 0xFF, "Player Vertical Screen Position"),
    GameParameter(0x06C0, 0x00, 0x1C, "Player Health"),
    GameParameter(0x00A7, 0x00, 0x04, "Energy Tanks"),
    GameParameter(0x00A8, 0x00, 0x63, "Player Lives"),
    GameParameter(0x004B, 0x00, 0xFF, "Invincibility Timer"),
    GameParameter(0x0355, 0x00, 0xFF, "Palette Cycle Delay")
};

/// Castlevania: Data Crystal Castlevania_(NES,_Famicom_Disk_System)/RAM_map.
static const GameParameter CASTLEVANIA_PARAMETERS[] = {
    GameParameter(0x038C, 0x00, 0xFF, "Player Horizontal Screen Position"),
    GameParameter(0x0354, 0x00, 0xFF, "Player Vertical Screen Position"),
    GameParameter(0x002A, 0x01, 0x63, "Player Lives"),
    GameParameter(0x005B, 0x00, 0xFF, "Invincibility Timer"),
    GameParameter(0x0047, 0x00, 0xFF, "Stun Timer")
};

/// Simon's Quest: Data Crystal RAM map, object 0 at $0300 + property * 18.
static const GameParameter CASTLEVANIA_2_PARAMETERS[] = {
    GameParameter(0x0348, 0x00, 0xFF, "Player Horizontal Screen Position"),
    GameParameter(0x0324, 0x00, 0xFF, "Player Vertical Screen Position"),
    GameParameter(0x0434, 0x00, 0x04, "Whip Type"),
    GameParameter(0x0420, 0x00, 0x01, "Player Facing Direction", true),
    GameParameter(0x04F8, 0x00, 0xFF, "Invincibility Timer")
};

/// Contra (US cartridge): Data Crystal Contra_(NES)/RAM_map and US disassembly.
static const GameParameter CONTRA_PARAMETERS[] = {
    GameParameter(0x0334, 0x00, 0xFF, "Player 1 Horizontal Screen Position"),
    GameParameter(0x031A, 0x00, 0xFF, "Player 1 Vertical Screen Position"),
    GameParameter(0x0032, 0x00, 0x09, "Player 1 Spare Lives"),
    GameParameter(0x00AA, 0x00, 0x04, "Player 1 Weapon (No Rapid Fire)"),
    GameParameter(0x00B0, 0x00, 0x80, "Player 1 Invincibility Timer"),
    GameParameter(0x0335, 0x00, 0xFF, "Player 2 Horizontal Screen Position"),
    GameParameter(0x031B, 0x00, 0xFF, "Player 2 Vertical Screen Position"),
    GameParameter(0x0033, 0x00, 0x09, "Player 2 Spare Lives"),
    GameParameter(0x00AB, 0x00, 0x04, "Player 2 Weapon (No Rapid Fire)"),
    GameParameter(0x00B1, 0x00, 0x80, "Player 2 Invincibility Timer")
};

/// Metroid (US): https://6502disassembly.com/nes-metroid/Metroid_USA.html
static const GameParameter METROID_PARAMETERS[] = {
    GameParameter(0x030E, 0x00, 0xFF, "Player Horizontal Room Position"),
    GameParameter(0x030D, 0x00, 0xFF, "Player Vertical Room Position"),
    GameParameter(0x010E, 0x00, 0x01, "Missile Mode", true),
    GameParameter(0x0640, 0x00, 0xFF, "Pulse 1 Music Frame Timer"),
    GameParameter(0x0641, 0x00, 0xFF, "Pulse 2 Music Frame Timer"),
    GameParameter(0x0642, 0x00, 0xFF, "Triangle Music Frame Timer"),
    GameParameter(0x0643, 0x00, 0xFF, "Noise Music Frame Timer")
};

/// Ninja Gaiden (NES): Data Crystal Ninja_Gaiden/RAM_map.
static const GameParameter NINJA_GAIDEN_PARAMETERS[] = {
    GameParameter(0x0086, 0x00, 0xFF, "Player Horizontal Screen Position"),
    GameParameter(0x008A, 0x00, 0xFF, "Player Vertical Screen Position"),
    GameParameter(0x0065, 0x00, 0x10, "Player Health"),
    GameParameter(0x0076, 0x00, 0x09, "Player Lives"),
    GameParameter(0x0062, 0x00, 0x3C, "Stage Second Countdown")
};

/// Nintendo Tetris (NES): Data Crystal Tetris_(NES,_Nintendo)/RAM_map.
static const GameParameter TETRIS_PARAMETERS[] = {
    GameParameter(0x0040, 0x00, 0x09, "Falling Piece Column"),
    GameParameter(0x0041, 0x00, 0x13, "Falling Piece Row"),
    GameParameter(0x0045, 0x00, 0xFF, "Fall Timer"),
    GameParameter(0x0046, 0x00, 0xFF, "Horizontal Autorepeat Timer"),
    GameParameter(0x00C2, 0x00, 0x03, "Music Type")
};

// Additional maps in saved ID order. See docs/game-maps.md for sources.

static const GameParameter SUPER_MARIO_BROS_3_PARAMETERS[] = {
    GameParameter(0x04D6, 0x01, 0xFF, "Pulse 1 Rest Timer"),
    GameParameter(0x04D4, 0x01, 0xFF, "Pulse 2 Rest Timer"),
    GameParameter(0x04D9, 0x01, 0xFF, "Triangle Rest Timer"),
    GameParameter(0x04DA, 0x01, 0xFF, "Noise Rest Timer"),
    GameParameter(0x04DC, 0x01, 0xFF, "DMC Rest Timer"),
    GameParameter(0x04D7, 0x01, 0xFF, "Pulse 1 Note Timer"),
    GameParameter(0x04D5, 0x01, 0xFF, "Pulse 2 Note Timer"),
    GameParameter(0x04ED, 0x00, 0x01, "Sound Pause", true),
    GameParameter(0x056E, 0x00, 0xFF, "Flight Timer"),
    GameParameter(0x03DD, 0x00, 0x7F, "P Meter"),
    GameParameter(0x0553, 0x00, 0x80, "Star Power"),
    GameParameter(0x00ED, 0x00, 0x06, "Suit"),
    GameParameter(0x0577, 0x00, 0x01, "Goomba Shoe", true)
};

static const GameParameter GOLF_PARAMETERS[] = {
    GameParameter(0x002C, 0x01, 0x09, "Stroke Count")
};

static const GameParameter TECMO_SUPER_BOWL_PARAMETERS[] = {
    GameParameter(0x006B, 0x00, 0x09, "Clock Minutes"),
    GameParameter(0x008C, 0x00, 0x03, "Home Timeouts"),
    GameParameter(0x008D, 0x00, 0x03, "Visitor Timeouts")
};

static const GameParameter DUCKTALES_PARAMETERS[] = {
    GameParameter(0x007D, 0x00, 0xFA, "Flash Timer"),
    GameParameter(0x0075, 0x00, 0x01, "Star Effect", true),
    GameParameter(0x0219, 0x01, 0x09, "Lives")
};

static const GameParameter DR_MARIO_PARAMETERS[] = {
    GameParameter(0x0316, 0x00, 0x14, "Virus Level"),
    GameParameter(0x0324, 0x01, 0x04, "Viruses Remaining")
};

static const GameParameter WARIOS_WOODS_PARAMETERS[] = {
    GameParameter(0x00BF, 0x00, 0x09, "Race Minutes"),
    GameParameter(0x00BE, 0x00, 0x09, "Race Seconds (Low Range)")
};

static const GameParameter BAD_NEWS_BASEBALL_PARAMETERS[] = {
    GameParameter(0x04E6, 0x00, 0x01, "Batter Handedness", true),
    GameParameter(0x050D, 0x00, 0x02, "Outs")
};

static const GameParameter EXCITEBIKE_PARAMETERS[] = {
    GameParameter(0x03B6, 0x00, 0x09, "Engine Heat (Low Range)"),
    GameParameter(0x0068, 0x00, 0x09, "Race Minutes")
};

static const GameParameter BATTLETOADS_PARAMETERS[] = {
    GameParameter(0x0475, 0x00, 0x05, "Midair Hover"),
    GameParameter(0x0574, 0x00, 0x10, "Player 1 Invincibility"),
    GameParameter(0x0575, 0x00, 0x0A, "Player 2 Invincibility"),
    GameParameter(0x0011, 0x01, 0x05, "Player 1 Lives"),
    GameParameter(0x0012, 0x01, 0x05, "Player 2 Lives")
};

static const GameParameter DONKEY_KONG_PARAMETERS[] = {
    GameParameter(0x00A0, 0x00, 0x01, "Jump Hammer", true),
    GameParameter(0x0055, 0x01, 0x09, "Lives")
};

static const GameParameter SPY_HUNTER_PARAMETERS[] = {
    GameParameter(0x011D, 0x00, 0x09, "Time / Health Units"),
    GameParameter(0x011C, 0x00, 0x09, "Time / Health Tens"),
    GameParameter(0x0111, 0x01, 0x04, "Lives")
};

static const GameParameter LITTLE_LEAGUE_BASEBALL_PARAMETERS[] = {
    GameParameter(0x0487, 0x00, 0x02, "Strikes"),
    GameParameter(0x0488, 0x00, 0x03, "Balls"),
    GameParameter(0x0489, 0x00, 0x02, "Outs")
};

static const GameParameter PAPERBOY_PARAMETERS[] = {
    GameParameter(0x00B1, 0x00, 0x0A, "Newspapers"),
    GameParameter(0x00B2, 0x01, 0x05, "Lives")
};

static const GameParameter TECMO_BOWL_PARAMETERS[] = {
    GameParameter(0x008B, 0x00, 0x09, "Clock Minutes")
};

static const GameParameter R_C_PRO_AM_PARAMETERS[] = {
    GameParameter(0x05DC, 0x00, 0x80, "Player Speed"),
    GameParameter(0x05DD, 0x00, 0x80, "Green Car Speed"),
    GameParameter(0x05DE, 0x00, 0x80, "Yellow Car Speed"),
    GameParameter(0x05DF, 0x00, 0x80, "Blue Car Speed"),
    GameParameter(0x0454, 0x00, 0x04, "Turbo Acceleration"),
    GameParameter(0x0455, 0x00, 0x04, "Top Speed Upgrade")
};

static const GameParameter MARIO_BROS_PARAMETERS[] = {
    GameParameter(0x0070, 0x00, 0x03, "POW Block Strength"),
    GameParameter(0x0374, 0x00, 0x07, "Enemy 1 Speed"),
    GameParameter(0x0394, 0x00, 0x07, "Enemy 2 Speed"),
    GameParameter(0x03B4, 0x00, 0x07, "Enemy 3 Speed"),
    GameParameter(0x03D4, 0x00, 0x07, "Enemy 4 Speed"),
    GameParameter(0x03F4, 0x00, 0x07, "Enemy 5 Speed")
};

static const GameParameter ICE_CLIMBER_PARAMETERS[] = {
    GameParameter(0x0059, 0x00, 0x1F, "Title Mountain Index"),
    GameParameter(0x0020, 0x01, 0x09, "Lives")
};

static const GameParameter DOUBLE_DRAGON_PARAMETERS[] = {
    GameParameter(0x0040, 0x00, 0x07, "Hearts"),
    GameParameter(0x03B4, 0x01, 0x50, "Player 1 Energy"),
    GameParameter(0x03B5, 0x01, 0x50, "Player 2 Energy"),
    GameParameter(0x0043, 0x01, 0x04, "Player 1 Lives")
};

static const GameParameter SUPER_MARIO_BROS_2_PARAMETERS[] = {
    GameParameter(0x061A, 0x01, 0xFF, "Pulse 1 Note Timer"),
    GameParameter(0x0618, 0x01, 0xFF, "Pulse 2 Note Timer"),
    GameParameter(0x061D, 0x01, 0xFF, "Triangle Note Timer"),
    GameParameter(0x061E, 0x01, 0xFF, "Noise Note Timer"),
    GameParameter(0x05FA, 0x01, 0xFF, "DPCM Note Timer"),
    GameParameter(0x0611, 0x01, 0xFF, "Effect 3 Timer"),
    GameParameter(0x04CA, 0x00, 0x3C, "Super Jump Charge"),
    GameParameter(0x04C9, 0x00, 0xFA, "Float Timer"),
    GameParameter(0x04E0, 0x00, 0x7F, "Star Timer"),
    GameParameter(0x04B7, 0x00, 0xFA, "Subspace Timer")
};

static const GameParameter XENOPHOBE_PARAMETERS[] = {
    GameParameter(0x070E, 0x00, 0x09, "Invincibility"),
    GameParameter(0x0753, 0x00, 0x09, "Player 1 Health Units")
};

static const GameParameter GALAGA_PARAMETERS[] = {
    GameParameter(0x0079, 0x00, 0x01, "Second Ship", true),
    GameParameter(0x0487, 0x01, 0x03, "Lives")
};

static const GameParameter PAC_MAN_NAMCO_PARAMETERS[] = {
    GameParameter(0x0089, 0x00, 0x06, "Ghost Timer"),
    GameParameter(0x008A, 0x00, 0x01, "Power Pill Time", true),
    GameParameter(0x0067, 0x01, 0x09, "Player 1 Lives"),
    GameParameter(0x0077, 0x01, 0x09, "Player 2 Lives")
};

static const GameParameter FINAL_FANTASY_PARAMETERS[] = {
    GameParameter(0x00FA, 0x00, 0x07, "Response Speed")
};

static const GameParameter BURGERTIME_PARAMETERS[] = {
    GameParameter(0x005C, 0x00, 0x09, "Pepper"),
    GameParameter(0x005A, 0x01, 0x09, "Lives")
};

static const GameParameter JAWS_PARAMETERS[] = {
    GameParameter(0x0393, 0x00, 0x09, "Strobes"),
    GameParameter(0x0387, 0x01, 0x09, "Lives")
};

static const GameParameter GAME_1942_PARAMETERS[] = {
    GameParameter(0x0062, 0x01, 0x02, "Game Speed"),
    GameParameter(0x0436, 0x00, 0x03, "Rolls"),
    GameParameter(0x0432, 0x01, 0x03, "Lives")
};

static const GameParameter VOLLEYBALL_PARAMETERS[] = {
    GameParameter(0x0063, 0x00, 0x0E, "Team 1 Points"),
    GameParameter(0x0062, 0x00, 0x0E, "Team 2 Points")
};

static const GameParameter ZELDA_II_THE_ADVENTURE_OF_LINK_PARAMETERS[] = {
    GameParameter(0x077C, 0x00, 0x01, "Jump Spell Learned", true),
    GameParameter(0x077D, 0x00, 0x01, "Life Spell Learned", true),
    GameParameter(0x077E, 0x00, 0x01, "Fairy Spell Learned", true),
    GameParameter(0x0774, 0x01, 0xFF, "Health"),
    GameParameter(0x0700, 0x01, 0x04, "Lives")
};

static const GameParameter GAME_10_YARD_FIGHT_PARAMETERS[] = {
    GameParameter(0x0024, 0x00, 0x09, "Clock Minutes"),
    GameParameter(0x0300, 0x00, 0x01, "Invincibility", true)
};

static const GameParameter BASEBALL_SIMULATOR_1_000_PARAMETERS[] = {
    GameParameter(0x00A0, 0x00, 0x02, "Strikes"),
    GameParameter(0x00A1, 0x00, 0x03, "Balls"),
    GameParameter(0x00A2, 0x00, 0x02, "Outs")
};

static const GameParameter THE_BLUE_MARLIN_PARAMETERS[] = {
    GameParameter(0x0496, 0x00, 0x01, "Auto Hook and Line Lock", true)
};

static const GameParameter BASEBALL_PARAMETERS[] = {
    GameParameter(0x0064, 0x00, 0x02, "Strikes"),
    GameParameter(0x0062, 0x00, 0x02, "Outs")
};

static const GameParameter TEENAGE_MUTANT_NINJA_TURTLES_PARAMETERS[] = {
    GameParameter(0x00BB, 0x00, 0x32, "Dam Timer"),
    GameParameter(0x00A8, 0x00, 0x63, "Leo Ammo"),
    GameParameter(0x00A9, 0x00, 0x63, "Raph Ammo"),
    GameParameter(0x00AA, 0x00, 0x63, "Mike Ammo"),
    GameParameter(0x00AB, 0x00, 0x63, "Don Ammo"),
    GameParameter(0x00BF, 0x00, 0x0A, "Missiles"),
    GameParameter(0x00A7, 0x00, 0x09, "Ropes")
};

static const GameParameter PRO_WRESTLING_PARAMETERS[] = {
    GameParameter(0x0086, 0x00, 0x3B, "Clock Seconds"),
    GameParameter(0x0087, 0x00, 0x09, "Clock Minutes"),
    GameParameter(0x0067, 0x01, 0xEF, "Energy")
};

static const GameParameter DRAGON_WARRIOR_II_PARAMETERS[] = {
    GameParameter(0x0649, 0x01, 0xFF, "Hero Agility"),
    GameParameter(0x0648, 0x01, 0xFF, "Hero Strength"),
    GameParameter(0x064A, 0x01, 0xFF, "Hero Attack"),
    GameParameter(0x064B, 0x01, 0xFF, "Hero Defense")
};

static const GameParameter BOMBERMAN_II_PARAMETERS[] = {
    GameParameter(0x0090, 0x01, 0x0C, "Player 1 Bomb Count"),
    GameParameter(0x0093, 0x01, 0x0C, "Player 1 Blast Power"),
    GameParameter(0x0091, 0x01, 0x0C, "Player 2 Bomb Count"),
    GameParameter(0x0094, 0x01, 0x0C, "Player 2 Blast Power"),
    GameParameter(0x0092, 0x01, 0x0C, "Player 3 Bomb Count"),
    GameParameter(0x0095, 0x01, 0x0C, "Player 3 Blast Power"),
    GameParameter(0x0069, 0x00, 0x05, "Player 1 Invincibility")
};

static const GameParameter HYDLIDE_PARAMETERS[] = {
    GameParameter(0x003B, 0x00, 0x64, "Magic"),
    GameParameter(0x0039, 0x01, 0x64, "Strength"),
    GameParameter(0x0038, 0x01, 0x64, "Health")
};

static const GameParameter TECMO_NBA_BASKETBALL_PARAMETERS[] = {
    GameParameter(0x058A, 0x01, 0x18, "Visitor Shot Clock"),
    GameParameter(0x077F, 0x00, 0x09, "Home Timeouts"),
    GameParameter(0x0780, 0x00, 0x09, "Visitor Timeouts")
};

static const GameParameter MEGA_MAN_3_PARAMETERS[] = {
    GameParameter(0x0738, 0x01, 0xFF, "Channel 1 Note Timer"),
    GameParameter(0x0739, 0x01, 0xFF, "Channel 2 Note Timer"),
    GameParameter(0x073A, 0x01, 0xFF, "Channel 3 Note Timer"),
    GameParameter(0x073B, 0x01, 0xFF, "Channel 4 Note Timer"),
    GameParameter(0x0039, 0x00, 0x39, "Invincibility"),
    GameParameter(0x00AF, 0x00, 0x09, "Energy Tanks")
};

static const GameParameter MEGA_MAN_4_PARAMETERS[] = {
    GameParameter(0x046B, 0x00, 0xFE, "Balloon 1 Timer"),
    GameParameter(0x046A, 0x00, 0xFE, "Balloon 2 Timer"),
    GameParameter(0x0469, 0x00, 0xFE, "Balloon 3 Timer"),
    GameParameter(0x0484, 0x00, 0xFE, "Rush Coil Timer"),
    GameParameter(0x003C, 0x00, 0x1F, "Invincibility")
};

static const GameParameter MEGA_MAN_5_PARAMETERS[] = {
    GameParameter(0x05B8, 0x00, 0x2D, "Invincibility"),
    GameParameter(0x00BF, 0x01, 0x09, "Lives")
};

static const GameParameter MEGA_MAN_6_PARAMETERS[] = {
    GameParameter(0x00C8, 0x00, 0xFF, "Tempo Byte"),
    GameParameter(0x009C, 0x00, 0x20, "Jet Energy"),
    GameParameter(0x00A2, 0x00, 0x36, "Invincibility"),
    GameParameter(0x03E5, 0x01, 0x1B, "Energy")
};

static const GameParameter MIKE_TYSONS_PUNCH_OUT_PARAMETERS[] = {
    GameParameter(0x0342, 0x00, 0x03, "Stars"),
    GameParameter(0x0391, 0x01, 0x60, "Mac Stamina"),
    GameParameter(0x0324, 0x01, 0x09, "Hearts")
};

static const GameParameter KIRBYS_ADVENTURE_PARAMETERS[] = {
    GameParameter(0x05F9, 0x00, 0x02, "Invincibility"),
    GameParameter(0x0597, 0x01, 0x2F, "Energy"),
    GameParameter(0x0599, 0x01, 0x09, "Lives")
};

static const GameParameter NINJA_GAIDEN_II_PARAMETERS[] = {
    GameParameter(0x0049, 0x00, 0x07, "Fire Wheel Timer"),
    GameParameter(0x0068, 0x00, 0x09, "Invincibility"),
    GameParameter(0x00AE, 0x00, 0x63, "Spirit Energy")
};

static const GameParameter NINJA_GAIDEN_III_PARAMETERS[] = {
    GameParameter(0x0476, 0x00, 0xFF, "Fire Wheel Timer"),
    GameParameter(0x00AB, 0x00, 0x10, "Sword Reach"),
    GameParameter(0x00AD, 0x00, 0x20, "Invincibility"),
    GameParameter(0x00CD, 0x00, 0x63, "Ninja Energy")
};

static const GameParameter SUPER_C_PARAMETERS[] = {
    GameParameter(0x00C4, 0x00, 0x04, "Player 1 Invincibility"),
    GameParameter(0x00C5, 0x00, 0x04, "Player 2 Invincibility"),
    GameParameter(0x0053, 0x01, 0x03, "Player 1 Lives"),
    GameParameter(0x0054, 0x01, 0x05, "Player 2 Lives")
};

static const GameParameter ADVENTURE_ISLAND_PARAMETERS[] = {
    GameParameter(0x0076, 0x01, 0x0F, "Time"),
    GameParameter(0x0075, 0x00, 0x01, "Invincibility", true),
    GameParameter(0x003F, 0x01, 0x09, "Lives")
};

static const GameParameter ADVENTURE_ISLAND_II_PARAMETERS[] = {
    GameParameter(0x0086, 0x00, 0x40, "Jump Boost"),
    GameParameter(0x07D3, 0x01, 0x0F, "Energy"),
    GameParameter(0x07D2, 0x01, 0x09, "Lives")
};

static const GameParameter ADVENTURE_ISLAND_3_PARAMETERS[] = {
    GameParameter(0x0086, 0x00, 0x40, "Jump Boost"),
    GameParameter(0x0390, 0x01, 0x09, "Time"),
    GameParameter(0x0394, 0x01, 0x09, "Lives")
};

static const GameParameter BATMAN_THE_VIDEO_GAME_PARAMETERS[] = {
    GameParameter(0x00B8, 0x00, 0x63, "Weapon Ammo"),
    GameParameter(0x00B7, 0x01, 0x08, "Health")
};

static const GameParameter BATMAN_RETURNS_PARAMETERS[] = {
    GameParameter(0x0141, 0x00, 0x09, "Batarangs"),
    GameParameter(0x0140, 0x01, 0x40, "Energy")
};

static const GameParameter BIONIC_COMMANDO_PARAMETERS[] = {
    GameParameter(0x07E0, 0x00, 0x64, "Invincibility"),
    GameParameter(0x04D9, 0x00, 0x01, "Flares", true),
    GameParameter(0x004A, 0x01, 0x03, "Lives")
};

static const GameParameter BLASTER_MASTER_PARAMETERS[] = {
    GameParameter(0x06F0, 0x00, 0x63, "Homing Missiles"),
    GameParameter(0x06F1, 0x00, 0x63, "Lightning"),
    GameParameter(0x06F2, 0x00, 0x63, "Multi Warheads"),
    GameParameter(0x00DD, 0x01, 0x03, "Lives")
};

static const GameParameter BOMBERMAN_PARAMETERS[] = {
    GameParameter(0x0093, 0x01, 0xFE, "Time"),
    GameParameter(0x0074, 0x01, 0x0A, "Bomb Count"),
    GameParameter(0x0077, 0x00, 0x01, "Remote Detonator", true),
    GameParameter(0x0076, 0x00, 0x01, "Walk Through Walls", true),
    GameParameter(0x0078, 0x00, 0x01, "Walk Through Bombs", true)
};

static const GameParameter BUBBLE_BOBBLE_PARAMETERS[] = {
    GameParameter(0x040D, 0x01, 0x32, "Time"),
    GameParameter(0x0430, 0x01, 0x1E, "Bonus Time"),
    GameParameter(0x003F, 0x00, 0x2F, "Player 1 Invincibility"),
    GameParameter(0x0053, 0x00, 0x2F, "Player 2 Invincibility")
};

static const GameParameter CHIP_N_DALE_RESCUE_RANGERS_PARAMETERS[] = {
    GameParameter(0x005E, 0x00, 0xFA, "Player 1 Invincibility"),
    GameParameter(0x005F, 0x00, 0xFA, "Player 2 Invincibility"),
    GameParameter(0x04BE, 0x00, 0xFA, "Zipper Duration")
};

static const GameParameter CHIP_N_DALE_RESCUE_RANGERS_2_PARAMETERS[] = {
    GameParameter(0x00D0, 0x00, 0x01, "Stun", true),
    GameParameter(0x00D8, 0x00, 0x03, "Player 1 Invincibility"),
    GameParameter(0x03D4, 0x01, 0x03, "Player 1 Energy")
};

static const GameParameter DOUBLE_DRAGON_II_PARAMETERS[] = {
    GameParameter(0x00F1, 0x00, 0x01, "Speed Boost", true),
    GameParameter(0x0432, 0x01, 0x05, "Player 1 Lives"),
    GameParameter(0x0433, 0x01, 0x09, "Player 2 Lives")
};

static const GameParameter DOUBLE_DRAGON_III_PARAMETERS[] = {
    GameParameter(0x06DF, 0x00, 0x05, "Billy Nunchuks"),
    GameParameter(0x06E3, 0x00, 0x05, "Chen Claws")
};

static const GameParameter DRAGON_WARRIOR_PARAMETERS[] = {
    GameParameter(0x00C9, 0x01, 0xFF, "Agility"),
    GameParameter(0x00C8, 0x01, 0xFF, "Strength"),
    GameParameter(0x00C6, 0x00, 0xFF, "Magic Points")
};

static const GameParameter DUCKTALES_2_PARAMETERS[] = {
    GameParameter(0x00AF, 0x00, 0x02, "Invincibility"),
    GameParameter(0x00CF, 0x01, 0x30, "Health"),
    GameParameter(0x00CE, 0x01, 0x09, "Lives")
};

static const GameParameter GALAXY_5000_PARAMETERS[] = {
    GameParameter(0x017F, 0x00, 0x01, "Fast Music", true),
    GameParameter(0x0715, 0x01, 0x09, "Continues")
};

static const GameParameter GRADIUS_PARAMETERS[] = {
    GameParameter(0x0040, 0x00, 0x0F, "Ship Speed"),
    GameParameter(0x0045, 0x00, 0x02, "Options"),
    GameParameter(0x0041, 0x00, 0x01, "Missiles", true),
    GameParameter(0x0020, 0x01, 0x05, "Lives")
};

static const GameParameter GUN_SMOKE_PARAMETERS[] = {
    GameParameter(0x007C, 0x00, 0xFA, "Star Effect"),
    GameParameter(0x0091, 0x00, 0x63, "Shotgun Ammo"),
    GameParameter(0x0095, 0x00, 0x63, "Machine Gun Ammo"),
    GameParameter(0x009D, 0x00, 0x63, "Smart Bomb Ammo")
};

static const GameParameter JACKAL_PARAMETERS[] = {
    GameParameter(0x001C, 0x00, 0x01, "Skip Drop / Disable Music", true),
    GameParameter(0x0052, 0x00, 0x01, "Player 1 Invincibility", true),
    GameParameter(0x0031, 0x01, 0x05, "Energy")
};

static const GameParameter KID_ICARUS_PARAMETERS[] = {
    GameParameter(0x00A6, 0x01, 0x27, "Life"),
    GameParameter(0x00AA, 0x00, 0x04, "Life Upgrades"),
    GameParameter(0x013A, 0x00, 0x01, "Torch", true)
};

static const GameParameter KUNG_FU_PARAMETERS[] = {
    GameParameter(0x04A6, 0x01, 0x30, "Health"),
    GameParameter(0x005C, 0x01, 0x09, "Lives")
};

static const GameParameter LIFE_FORCE_PARAMETERS[] = {
    GameParameter(0x003A, 0x00, 0x07, "Stage Scroll Speed"),
    GameParameter(0x0080, 0x00, 0x04, "Ship Speed"),
    GameParameter(0x0034, 0x01, 0x03, "Player 1 Lives"),
    GameParameter(0x0035, 0x01, 0x03, "Player 2 Lives")
};

static const GameParameter MARBLE_MADNESS_PARAMETERS[] = {
    GameParameter(0x0044, 0x01, 0x3C, "Time 1"),
    GameParameter(0x04E2, 0x01, 0x3C, "Time 2")
};

static const GameParameter METAL_GEAR_PARAMETERS[] = {
    GameParameter(0x0079, 0x00, 0xFA, "Handgun Ammo"),
    GameParameter(0x007D, 0x00, 0xFA, "Machine Gun Ammo"),
    GameParameter(0x007A, 0x00, 0x14, "Mines"),
    GameParameter(0x007B, 0x00, 0x14, "Explosives"),
    GameParameter(0x007C, 0x00, 0x14, "Missiles"),
    GameParameter(0x007E, 0x00, 0x3C, "Grenades")
};

static const GameParameter PHANTOM_FIGHTER_PARAMETERS[] = {
    GameParameter(0x0078, 0x00, 0x03, "Jump Height"),
    GameParameter(0x0076, 0x00, 0x03, "Punch Strength"),
    GameParameter(0x0077, 0x00, 0x03, "Kick Strength")
};

static const GameParameter RAD_RACER_PARAMETERS[] = {
    GameParameter(0x0038, 0x00, 0xFF, "Speed"),
    GameParameter(0x0062, 0x01, 0xFF, "Time")
};

static const GameParameter ROADBLASTERS_PARAMETERS[] = {
    GameParameter(0x009A, 0x00, 0xFF, "Speed"),
    GameParameter(0x0085, 0x00, 0xCF, "Fuel"),
    GameParameter(0x0086, 0x00, 0x6D, "Reserve Fuel")
};

static const GameParameter ROBOCOP_PARAMETERS[] = {
    GameParameter(0x0305, 0x00, 0x01, "Music Off", true),
    GameParameter(0x05EB, 0x00, 0x13, "Invincibility"),
    GameParameter(0x05F0, 0x00, 0x06, "Cobra Ammo")
};

static const GameParameter ROCKIN_KATS_PARAMETERS[] = {
    GameParameter(0x0475, 0x00, 0x50, "Skate Timer"),
    GameParameter(0x044E, 0x00, 0x01, "Invincibility", true),
    GameParameter(0x0423, 0x01, 0x0A, "Energy")
};

static const GameParameter RYGAR_PARAMETERS[] = {
    GameParameter(0x0492, 0x00, 0x9F, "Invincibility"),
    GameParameter(0x00CB, 0x01, 0x06, "Health")
};

static const GameParameter SHATTERHAND_PARAMETERS[] = {
    GameParameter(0x05E8, 0x00, 0x80, "Jump Height"),
    GameParameter(0x05E9, 0x00, 0x01, "Moon Jump", true),
    GameParameter(0x05C5, 0x01, 0x08, "Energy")
};

static const GameParameter SLALOM_PARAMETERS[] = {
    GameParameter(0x0014, 0x00, 0xFF, "Ski Speed")
};

static const GameParameter SNAKE_RATTLE_N_ROLL_PARAMETERS[] = {
    GameParameter(0x0499, 0x00, 0x07, "Tongue Height"),
    GameParameter(0x040D, 0x00, 0x11, "Invincibility"),
    GameParameter(0x059F, 0x01, 0x1C, "Energy")
};

static const GameParameter STARTROPICS_PARAMETERS[] = {
    GameParameter(0x077B, 0x00, 0x2E, "Hit Protection"),
    GameParameter(0x011C, 0x00, 0x09, "Blue Stars"),
    GameParameter(0x0112, 0x01, 0x17, "Energy")
};

static const GameParameter TECMO_WORLD_WRESTLING_PARAMETERS[] = {
    GameParameter(0x0092, 0x00, 0x01, "Player 1 Fast Animation", true),
    GameParameter(0x00C2, 0x00, 0x01, "Player 2 Fast Animation", true),
    GameParameter(0x00EC, 0x00, 0x02, "Pinfall Speed"),
    GameParameter(0x0004, 0x01, 0x63, "Training Time")
};

static const GameParameter TETRIS_2_PARAMETERS[] = {
    GameParameter(0x0343, 0x00, 0x02, "Drop Speed")
};

static const GameParameter TRACK_FIELD_PARAMETERS[] = {
    GameParameter(0x0095, 0x00, 0x06, "Run Speed A"),
    GameParameter(0x00A5, 0x00, 0x06, "Run Speed B"),
    GameParameter(0x007B, 0x00, 0x06, "Run Speed C"),
    GameParameter(0x007A, 0x00, 0x08, "Arrows")
};

static const GameParameter TRACK_FIELD_II_PARAMETERS[] = {
    GameParameter(0x0066, 0x00, 0xFF, "Player 1 Power"),
    GameParameter(0x0067, 0x00, 0xFF, "Player 2 Power"),
    GameParameter(0x0045, 0x00, 0xFF, "Freestyle Oxygen 1"),
    GameParameter(0x0046, 0x00, 0xFF, "Freestyle Oxygen 2")
};

static const GameParameter XEXYZ_PARAMETERS[] = {
    GameParameter(0x0556, 0x00, 0x03, "Rider Speed"),
    GameParameter(0x0555, 0x00, 0x03, "Rider Power"),
    GameParameter(0x0554, 0x00, 0x03, "Weapon Power")
};

static const GameParameter STARTROPICS_II_ZODAS_REVENGE_PARAMETERS[] = {
    GameParameter(0x005A, 0x00, 0x40, "Invincibility"),
    GameParameter(0x0111, 0x01, 0x28, "Health")
};

static const GameParameter R_C_PRO_AM_II_PARAMETERS[] = {
    GameParameter(0x0728, 0x00, 0x63, "Buckshot Ammo"),
    GameParameter(0x072C, 0x00, 0x63, "Missile Ammo"),
    GameParameter(0x0730, 0x00, 0x63, "Laser Ammo"),
    GameParameter(0x0734, 0x00, 0x63, "Freeze Ammo"),
    GameParameter(0x0431, 0x01, 0x63, "Continue Timer")
};

static const GameParameter BALLOON_FIGHT_PARAMETERS[] = {
    GameParameter(0x0041, 0x01, 0x02, "Player 1 Lives"),
    GameParameter(0x0042, 0x01, 0x02, "Player 2 Lives")
};

static const GameParameter THE_ROCKETEER_PARAMETERS[] = {
    GameParameter(0x05B0, 0x00, 0x3C, "Rocket Fuel"),
    GameParameter(0x05BF, 0x00, 0x0A, "Ammo"),
    GameParameter(0x05C5, 0x01, 0x08, "Energy")
};

/// See demos/orbit-16/main.s. Never offer event or pitch bytes for writing.
static const GameParameter ORBIT_INPUTS[] = {
    {0x60, 40, 240, "Tempo (BPM)", Mapping::Stepped},
    {0x61, 0, 3, "Scale", Mapping::Stepped},
    {0x62, 0, 3, "Pulse Shape", Mapping::Stepped},
    {0x63, 0, 3, "Density", Mapping::Stepped},
    {0x64, 0, 1, "Pattern Lock", Mapping::Gate},
    {0x65, 0, 1, "Drum Mute", Mapping::Gate},
    {0x66, 0, 1, "Pause", Mapping::Gate},
    {0x67, 0, 1, "New Pattern", Mapping::Trigger}
};

static const GameParameter ORBIT_OUTPUTS[] = {
    {0x70, 60, 77, "Lead Pitch", Mapping::Pitch},
    {0x73, 0, 1, "Lead Gate", true},
    {0x71, 72, 89, "Echo Pitch", Mapping::Pitch},
    {0x74, 0, 1, "Echo Gate", true},
    {0x72, 36, 58, "Bass Pitch", Mapping::Pitch},
    {0x75, 0, 1, "Bass Gate", true},
    {0x76, 0, 1, "Drum Gate", true},
    {0x77, 0, 1, "Step Clock", true}
};

/// Pulse Bay polls these controls once per frame. Keep tape and output bytes
/// read-only from the expander. See demos/pulse-bay/main.s.
static const GameParameter PULSE_BAY_INPUTS[] = {
    {0x60, 0, 5, "Lead Note", Mapping::Stepped},
    {0x62, 0, 1, "Lead Gate", Mapping::Gate},
    {0x61, 0, 5, "Bass Note", Mapping::Stepped},
    {0x63, 0, 1, "Bass Gate", Mapping::Gate},
    {0x64, 1, 4, "Tone", Mapping::Stepped},
    {0x65, 0, 1, "Loop Advance", Mapping::Trigger},
    {0x66, 0, 1, "Hi-Hat", Mapping::Trigger},
    {0x67, 0, 1, "Snare", Mapping::Trigger}
};

static const GameParameter PULSE_BAY_OUTPUTS[] = {
    {0x70, 60, 72, "Lead Pitch", Mapping::Pitch},
    {0x73, 0, 1, "Lead Gate", true},
    {0x71, 60, 72, "Loop Pitch", Mapping::Pitch},
    {0x74, 0, 1, "Loop Gate", true},
    {0x72, 48, 60, "Bass Pitch", Mapping::Pitch},
    {0x75, 0, 1, "Bass Gate", true},
    {0x76, 0, 1, "Drum Gate", true},
    {0x77, 0, 1, "Loop Start", true}
};

/// Breakbeat Bandit consumes triggers and gates once per video frame.
/// Keep the playback indicators separate from the selected manual slice.
static const GameParameter BANDIT_INPUTS[] = {
    {0x60, 80, 220, "Tempo (BPM)", Mapping::Stepped},
    {0x61, 0, 15, "Sample Rate", Mapping::Stepped},
    {0x62, 0, 3, "Mix", Mapping::Stepped},
    {0x63, 0, 15, "Slice", Mapping::Stepped},
    {0x64, 0, 1, "Chop", Mapping::Trigger},
    {0x65, 0, 1, "Roll", Mapping::Gate},
    {0x66, 0, 1, "Clock Hold", Mapping::Gate},
    {0x67, 0, 1, "Advance", Mapping::Trigger}
};

static const GameParameter BANDIT_OUTPUTS[] = {
    {0x70, 0, 15, "Step"},
    {0x71, 0, 15, "Last Slice"},
    {0x72, 0, 1, "Step Clock", true},
    {0x73, 0, 1, "Loop Start", true},
    {0x74, 0, 1, "Kick", true},
    {0x75, 0, 1, "Snare", true},
    {0x76, 0, 1, "Hat", true},
    {0x77, 0, 1, "Hit", true}
};

/// Radio 1985 samples the dial and publishes reception once per frame.
/// See demos/radio-1985/main.s for the receiver and transport.
static const GameParameter RADIO_INPUTS[] = {
    {0x60, 0, 191, "Dial", Mapping::Stepped},
    {0x61, 2, 14, "Frames per Step", Mapping::Stepped},
    {0x62, 0, 7, "Hiss", Mapping::Stepped},
    {0x63, 0, 1, "Squelch", Mapping::Gate},
    {0x64, 0, 1, "Hold", Mapping::Gate},
    {0x65, 0, 1, "Mute", Mapping::Gate},
    {0x66, 0, 1, "Next Station", Mapping::Trigger},
    {0x67, 0, 1, "Rewind", Mapping::Trigger}
};

static const GameParameter RADIO_OUTPUTS[] = {
    {0x70, 0, 191, "Dial"},
    {0x71, 0, 5, "Nearest Station"},
    {0x72, 0, 16, "Signal Strength"},
    {0x73, 0, 1, "Station Lock", true},
    {0x74, 60, 91, "Lead Pitch", Mapping::Pitch},
    {0x75, 0, 1, "Lead Gate", true},
    {0x76, 0, 1, "Step Clock", true},
    {0x77, 0, 15, "Noise Level"}
};

/// Raster Dreams samples the controls once per frame. The center rate
/// holds phase. Impulse is consumed once, even when the cable stays high.
static const GameParameter RASTER_INPUTS[] = {
    {0x60, 0, 7, "Scene", Mapping::Stepped},
    {0x61, 0, 15, "Palette", Mapping::Stepped},
    {0x62, 0, 16, "Rate", Mapping::Stepped},
    {0x63, 0, 255, "X"},
    {0x64, 0, 255, "Y"},
    {0x65, 0, 255, "Depth"},
    {0x66, 0, 255, "Warp"},
    {0x67, 0, 1, "Impulse", Mapping::Trigger}
};

static const GameParameter RASTER_OUTPUTS[] = {
    {0x70, 0, 255, "Phase"},
    {0x71, 0, 255, "Sine"},
    {0x72, 0, 255, "Cosine"},
    {0x73, 0, 255, "Motion X"},
    {0x74, 0, 255, "Motion Y"},
    {0x75, 0, 248, "Energy"},
    {0x76, 0, 1, "Cycle", true},
    {0x77, 0, 1, "Event", true},
    // The original visualizer clears these bytes and leaves them at zero.
    {0x79, 0, 8, "Awake Count"},
    {0x7A, 0, 1, "In Reach", true},
    {0x7B, 0, 1, "Awakened", true},
    {0x7C, 0, 1, "All Awake", true}
};

/// Chaos Cartridge latches controls on the NES side and publishes completed
/// iterations separately. See demos/chaos-cartridge/main.s.
static const GameParameter CHAOS_INPUTS[] = {
    {0x60, 0, 7, "Engine", Mapping::Stepped},
    {0x61, 0, 255, "Rate", Mapping::Stepped},
    {0x62, 0, 255, "Chaos", Mapping::Stepped},
    {0x63, 0, 255, "Shape", Mapping::Stepped},
    {0x64, 0, 255, "Coupling", Mapping::Stepped},
    {0x65, 0, 255, "Bias", Mapping::Stepped},
    {0x66, 0, 1, "Clock", Mapping::Trigger},
    {0x67, 0, 1, "Reset", Mapping::Trigger},
    {0x68, 0, 255, "Seed", Mapping::Stepped},
    {0x69, 0, 1, "Freeze", Mapping::Gate},
    {0x6A, 0, 1, "Reseed", Mapping::Trigger},
    {0x6B, 0, 1, "Single Step", Mapping::Trigger},
    {0x6C, 0, 7, "Scale", Mapping::Stepped},
    {0x6D, 0, 11, "Root", Mapping::Stepped},
    {0x6E, 0, 2, "Audio Mode", Mapping::Stepped},
    {0x6F, 0, 1, "Impulse", Mapping::Trigger}
};

static const GameParameter CHAOS_OUTPUTS[] = {
    {0x70, 0, 255, "X"},
    {0x71, 0, 255, "Y"},
    {0x72, 0, 255, "Z"},
    {0x73, 0, 255, "W"},
    {0x74, 0, 255, "Energy"},
    {0x75, 48, 94, "Pitch", Mapping::Pitch},
    {0x76, 0, 1, "Event A", true},
    {0x77, 0, 1, "Event B", true},
    {0x78, 0, 1, "Probe 1", true},
    {0x79, 0, 1, "Probe 2", true},
    {0x7A, 0, 1, "Probe 3", true},
    {0x7B, 0, 1, "Probe 4", true},
    {0x7C, 0, 1, "Probe 5", true},
    {0x7D, 0, 1, "Probe 6", true},
    {0x7E, 0, 1, "Probe 7", true},
    {0x7F, 0, 1, "Probe 8", true},
    {0x80, 0, 255, "Event A Count"},
    {0x81, 0, 255, "Event B Count"},
    {0x82, 0, 255, "Step Count"}
};

/// Noise Department consumes one-based knob settings once per frame.
static const GameParameter NOISE_INPUTS[] = {
    {0x60, 1, 9, "Effect", Mapping::Stepped},
    {0x61, 1, 16, "Pitch", Mapping::Stepped},
    {0x62, 1, 16, "Decay", Mapping::Stepped},
    {0x63, 1, 16, "Sweep", Mapping::Stepped},
    {0x64, 1, 16, "Repeat", Mapping::Stepped},
    {0x65, 1, 16, "Mutation", Mapping::Stepped},
    {0x66, 0, 1, "Fire", Mapping::Trigger},
    {0x67, 0, 1, "Burst", Mapping::Gate}
};

static const GameParameter NOISE_OUTPUTS[] = {
    {0x70, 0, 8, "Effect"},
    {0x71, 0, 1, "Active", true},
    {0x72, 0, 1, "Hit", true},
    {0x73, 33, 108, "Pitch", Mapping::Pitch},
    {0x74, 0, 15, "Pulse Level"},
    {0x75, 0, 15, "Noise Level"},
    {0x76, 0, 15, "Envelope"},
    {0x77, 0, 1, "Auto", true}
};

/// Bit Crusher consumes commands once per frame. The five hit gates
/// follow the order of the factory machines in demos/bit-crusher/main.s.
static const GameParameter CRUSHER_INPUTS[] = {
    {0x60, 40, 240, "Tempo (BPM)", Mapping::Stepped},
    {0x61, 50, 75, "Swing", Mapping::Stepped},
    {0x62, 0, 7, "Kit", Mapping::Stepped},
    {0x63, 0, 15, "Pattern", Mapping::Stepped},
    {0x64, 0, 15, "Tune", Mapping::Stepped},
    {0x65, 0, 15, "Decay", Mapping::Stepped},
    {0x66, 0, 255, "Chaos"},
    {0x67, 0, 1, "Fill", Mapping::Trigger},
    {0x68, 0, 1, "Clock Hold", Mapping::Gate},
    {0x69, 0, 1, "Advance", Mapping::Trigger},
    {0x6A, 0, 1, "Restart", Mapping::Trigger},
    {0x6B, 0, 1, "New Pattern", Mapping::Trigger},
    {0x6C, 0, 1, "Toggle Flow", Mapping::Trigger}
};

static const GameParameter CRUSHER_OUTPUTS[] = {
    {0x70, 0, 1, "Press", true},
    {0x71, 0, 1, "Hammer", true},
    {0x72, 0, 1, "Gear", true},
    {0x73, 0, 1, "Steam", true},
    {0x74, 0, 1, "Scrap", true},
    {0x75, 0, 1, "Accent", true},
    {0x76, 0, 15, "Step"},
    {0x77, 0, 1, "Bar", true},
    {0x78, 0, 1, "Step Clock", true},
    {0x79, 0, 1, "Flow", true},
    {0x7A, 0, 1, "Pattern Change", true}
};

/// Trash Dash consumes input mailboxes once per game frame. See genie.s.
static const GameParameter DASH_INPUTS[] = {
    {0x600, 1, 45, "Track", Mapping::Stepped},
    {0x601, 0, 1, "Play / Replay", Mapping::Trigger},
    {0x602, 0, 1, "Next Track", Mapping::Trigger},
    {0x603, 0, 1, "Previous Track", Mapping::Trigger},
    {0x604, 0, 1, "Clocked Select", Mapping::Gate},
    {0x605, 0, 1, "Hold Jukebox", Mapping::Gate},
    {0x606, 1, 5, "Song Speed", Mapping::Stepped},
    {0x607, 0, 1, "Exit Jukebox", Mapping::Trigger},
    {0x608, 0, 1, "Mute Game Music", Mapping::Gate},
    {0x609, 0, 1, "Start / Pause", Mapping::Trigger},
    {0x60A, 1, 32, "Start Course", Mapping::Stepped},
    {0x60B, 0, 1, "P1 Jump", Mapping::Trigger},
    {0x60C, 0, 1, "P2 Jump", Mapping::Trigger},
    {0x60D, 0, 1, "P1 Action", Mapping::Trigger},
    {0x60E, 0, 1, "P2 Action", Mapping::Trigger}
};

/// Event counters generate a pulse on change, including 255 back to zero.
static const GameParameter DASH_OUTPUTS[] = {
    {0x656, 1, 45, "Track"},
    {0x48B, 0, 1, "Jukebox", true},
    {0x658, 0, 15, "Step"},
    {0x620, 0, 255, "Cue Start", Mapping::Trigger},
    {0x621, 0, 255, "Sixteenth", Mapping::Trigger},
    {0x622, 0, 255, "Quarter Note", Mapping::Trigger},
    {0x623, 0, 255, "Bar", Mapping::Trigger},
    {0x624, 0, 255, "P1 Jump", Mapping::Trigger},
    {0x625, 0, 255, "P2 Jump", Mapping::Trigger},
    {0x626, 0, 255, "P1 Dash", Mapping::Trigger},
    {0x627, 0, 255, "P2 Dash", Mapping::Trigger},
    {0x628, 0, 255, "P1 Land", Mapping::Trigger},
    {0x629, 0, 255, "P2 Land", Mapping::Trigger},
    {0x62A, 0, 255, "Spring", Mapping::Trigger},
    {0x62B, 0, 255, "Cookie", Mapping::Trigger},
    {0x62C, 0, 255, "Enemy Defeated", Mapping::Trigger},
    {0x62D, 0, 255, "Stomp", Mapping::Trigger},
    {0x62E, 0, 255, "Burger", Mapping::Trigger},
    {0x62F, 0, 255, "Trash Pickup", Mapping::Trigger},
    {0x630, 0, 255, "P1 Shield Hit", Mapping::Trigger},
    {0x631, 0, 255, "P2 Shield Hit", Mapping::Trigger},
    {0x632, 0, 255, "P1 Knockout", Mapping::Trigger},
    {0x633, 0, 255, "P2 Knockout", Mapping::Trigger},
    {0x634, 0, 255, "Life Lost", Mapping::Trigger},
    {0x635, 0, 255, "Checkpoint", Mapping::Trigger},
    {0x636, 0, 255, "Enter Den", Mapping::Trigger},
    {0x637, 0, 255, "Enter Boss", Mapping::Trigger},
    {0x638, 0, 255, "Boss Hit", Mapping::Trigger},
    {0x639, 0, 255, "Course Clear", Mapping::Trigger},
    {0x63A, 0, 255, "Win", Mapping::Trigger},
    {0x63B, 0, 255, "Game Over", Mapping::Trigger},
    {0x63C, 0, 255, "Kick", Mapping::Trigger},
    {0x63D, 0, 255, "Bubble Shot", Mapping::Trigger},
    {0x63E, 0, 255, "Block Break", Mapping::Trigger},
    {0x63F, 0, 255, "Boss Attack", Mapping::Trigger},
    {0x640, 0, 255, "Snare", Mapping::Trigger},
    {0x65B, 0, 1, "Playing", true},
    {0x65A, 1, 32, "Course"},
    {0x005, 0, 9, "Lives"},
    {0x007, 0, 49, "Cookies"},
    {0x078, 0, 32, "Dens"},
    {0x659, 0, 4, "Boss HP"},
    {0x657, 0, 1, "Trash Mode", true},
    {0x650, 0, 240, "P1 X"},
    {0x651, 0, 240, "P2 X"},
    {0x652, 0, 224, "P1 Y"},
    {0x653, 0, 224, "P2 Y"},
    {0x654, 0, 1, "P1 Plump", true},
    {0x655, 0, 1, "P2 Plump", true},
    {0x641, 0, 255, "Soda", Mapping::Trigger},
    {0x642, 0, 255, "Feather", Mapping::Trigger}
};

/// Older external ROMs still use the original nine-step voltage scale.
static const GameParameter dashLegacyStart{0x60A, 1, 9, "Start Course", Mapping::Stepped};
static const GameParameter dashLegacyCourse{0x65A, 1, 9, "Course"};
static const GameParameter dashLegacyDens{0x078, 0, 9, "Dens"};

/// Midnight Pickup uses its own course and track ranges and map events.
static const GameParameter DASH3_INPUTS[] = {
    {0x600, 1, 112, "Track", Mapping::Stepped},
    {0x601, 0, 1, "Play / Replay", Mapping::Trigger},
    {0x602, 0, 1, "Next Track", Mapping::Trigger},
    {0x603, 0, 1, "Previous Track", Mapping::Trigger},
    {0x604, 0, 1, "Clocked Select", Mapping::Gate},
    {0x605, 0, 1, "Hold Jukebox", Mapping::Gate},
    {0x606, 1, 5, "Song Speed", Mapping::Stepped},
    {0x607, 0, 1, "Exit Jukebox", Mapping::Trigger},
    {0x608, 0, 1, "Mute Game Music", Mapping::Gate},
    {0x609, 0, 1, "Start / Pause", Mapping::Trigger},
    {0x60A, 1, 99, "Start Course", Mapping::Stepped},
    {0x60B, 0, 1, "P1 Jump", Mapping::Trigger},
    {0x60C, 0, 1, "P2 Jump", Mapping::Trigger},
    {0x60D, 0, 1, "P1 Action", Mapping::Trigger},
    {0x60E, 0, 1, "P2 Action", Mapping::Trigger}
};

/// Event counters generate a pulse on change, including 255 back to zero.
static const GameParameter DASH3_OUTPUTS[] = {
    {0x656, 1, 112, "Track"},
    {0x48B, 0, 1, "Jukebox", true},
    {0x658, 0, 15, "Step"},
    {0x620, 0, 255, "Cue Start", Mapping::Trigger},
    {0x621, 0, 255, "Sixteenth", Mapping::Trigger},
    {0x622, 0, 255, "Quarter Note", Mapping::Trigger},
    {0x623, 0, 255, "Bar", Mapping::Trigger},
    {0x624, 0, 255, "P1 Jump", Mapping::Trigger},
    {0x625, 0, 255, "P2 Jump", Mapping::Trigger},
    {0x626, 0, 255, "P1 Dash", Mapping::Trigger},
    {0x627, 0, 255, "P2 Dash", Mapping::Trigger},
    {0x628, 0, 255, "P1 Land", Mapping::Trigger},
    {0x629, 0, 255, "P2 Land", Mapping::Trigger},
    {0x62A, 0, 255, "Spring", Mapping::Trigger},
    {0x62B, 0, 255, "Cookie", Mapping::Trigger},
    {0x62C, 0, 255, "Enemy Defeated", Mapping::Trigger},
    {0x62D, 0, 255, "Stomp", Mapping::Trigger},
    {0x62E, 0, 255, "Burger", Mapping::Trigger},
    {0x62F, 0, 255, "Trash Pickup", Mapping::Trigger},
    {0x630, 0, 255, "P1 Shield Hit", Mapping::Trigger},
    {0x631, 0, 255, "P2 Shield Hit", Mapping::Trigger},
    {0x632, 0, 255, "P1 Knockout", Mapping::Trigger},
    {0x633, 0, 255, "P2 Knockout", Mapping::Trigger},
    {0x634, 0, 255, "Life Lost", Mapping::Trigger},
    {0x635, 0, 255, "Checkpoint", Mapping::Trigger},
    {0x636, 0, 255, "Enter Den", Mapping::Trigger},
    {0x637, 0, 255, "Enter Boss", Mapping::Trigger},
    {0x638, 0, 255, "Boss Hit", Mapping::Trigger},
    {0x639, 0, 255, "Course Clear", Mapping::Trigger},
    {0x63A, 0, 255, "Win", Mapping::Trigger},
    {0x63B, 0, 255, "Game Over", Mapping::Trigger},
    {0x63C, 0, 255, "Kick", Mapping::Trigger},
    {0x63D, 0, 255, "Bubble Shot", Mapping::Trigger},
    {0x63E, 0, 255, "Block Break", Mapping::Trigger},
    {0x63F, 0, 255, "Boss Attack", Mapping::Trigger},
    {0x640, 0, 255, "Snare", Mapping::Trigger},
    {0x65B, 0, 1, "Playing", true},
    {0x65A, 1, 99, "Course"},
    {0x005, 0, 9, "Lives"},
    {0x007, 0, 49, "Cookies"},
    {0x078, 0, 8, "Dens"},
    {0x659, 0, 3, "Boss HP"},
    {0x657, 0, 1, "Trash Mode", true},
    {0x650, 0, 240, "P1 X"},
    {0x651, 0, 240, "P2 X"},
    {0x652, 0, 224, "P1 Y"},
    {0x653, 0, 224, "P2 Y"},
    {0x654, 0, 1, "P1 Plump", true},
    {0x655, 0, 1, "P2 Plump", true},
    {0x48F, 0, 7, "District"},
    {0x65E, 0, 2, "Dock"},
    {0x65C, 0, 255, "Board Ship", Mapping::Trigger},
    {0x65D, 0, 255, "Rescue", Mapping::Trigger},
    {0x641, 0, 255, "Soda", Mapping::Trigger},
    {0x642, 0, 255, "Feather", Mapping::Trigger},
    {0x643, 0, 255, "Sock", Mapping::Trigger},
    {0x644, 0, 255, "Magnet", Mapping::Trigger}
};

/// Keep each title with its array and derive the length at compile time.
struct GameDefinition {
    const char* name;
    const GameParameter* parameters;
    unsigned count;

    template <std::size_t N>
    constexpr GameDefinition(const char* title, const GameParameter (&entries)[N]) :
        name(title), parameters(entries), count(N) { }
};

/// Serialized order is independent of the alphabetical display order.
static constexpr GameDefinition games[NUM_GAMES] = {
    {"Super Mario Bros.", PLUMBER_PARAMETERS},
    {"The Legend of Zelda", TUNIC_PARAMETERS},
    {"Mega Man", MEGA_MAN_PARAMETERS},
    {"Mega Man 2", MEGA_MAN_2_PARAMETERS},
    {"Castlevania", CASTLEVANIA_PARAMETERS},
    {"Castlevania II: Simon's Quest", CASTLEVANIA_2_PARAMETERS},
    {"Contra", CONTRA_PARAMETERS},
    {"Metroid", METROID_PARAMETERS},
    {"Ninja Gaiden", NINJA_GAIDEN_PARAMETERS},
    {"Tetris (Nintendo)", TETRIS_PARAMETERS},
    {"Super Mario Bros. 3", SUPER_MARIO_BROS_3_PARAMETERS},
    {"Golf", GOLF_PARAMETERS},
    {"Tecmo Super Bowl", TECMO_SUPER_BOWL_PARAMETERS},
    {"DuckTales", DUCKTALES_PARAMETERS},
    {"Dr. Mario", DR_MARIO_PARAMETERS},
    {"Wario's Woods", WARIOS_WOODS_PARAMETERS},
    {"Bad News Baseball", BAD_NEWS_BASEBALL_PARAMETERS},
    {"Excitebike", EXCITEBIKE_PARAMETERS},
    {"Battletoads", BATTLETOADS_PARAMETERS},
    {"Donkey Kong", DONKEY_KONG_PARAMETERS},
    {"Spy Hunter", SPY_HUNTER_PARAMETERS},
    {"Little League Baseball", LITTLE_LEAGUE_BASEBALL_PARAMETERS},
    {"Paperboy", PAPERBOY_PARAMETERS},
    {"Tecmo Bowl", TECMO_BOWL_PARAMETERS},
    {"R.C. Pro-Am", R_C_PRO_AM_PARAMETERS},
    {"Mario Bros.", MARIO_BROS_PARAMETERS},
    {"Ice Climber", ICE_CLIMBER_PARAMETERS},
    {"Double Dragon", DOUBLE_DRAGON_PARAMETERS},
    {"Super Mario Bros. 2", SUPER_MARIO_BROS_2_PARAMETERS},
    {"Xenophobe", XENOPHOBE_PARAMETERS},
    {"Galaga", GALAGA_PARAMETERS},
    {"Pac-Man (Namco)", PAC_MAN_NAMCO_PARAMETERS},
    {"Final Fantasy", FINAL_FANTASY_PARAMETERS},
    {"BurgerTime", BURGERTIME_PARAMETERS},
    {"Jaws", JAWS_PARAMETERS},
    {"1942", GAME_1942_PARAMETERS},
    {"Volleyball", VOLLEYBALL_PARAMETERS},
    {"Zelda II: The Adventure of Link", ZELDA_II_THE_ADVENTURE_OF_LINK_PARAMETERS},
    {"10-Yard Fight", GAME_10_YARD_FIGHT_PARAMETERS},
    {"Baseball Simulator 1.000", BASEBALL_SIMULATOR_1_000_PARAMETERS},
    {"The Blue Marlin", THE_BLUE_MARLIN_PARAMETERS},
    {"Baseball", BASEBALL_PARAMETERS},
    {"Teenage Mutant Ninja Turtles", TEENAGE_MUTANT_NINJA_TURTLES_PARAMETERS},
    {"Pro Wrestling", PRO_WRESTLING_PARAMETERS},
    {"Dragon Warrior II", DRAGON_WARRIOR_II_PARAMETERS},
    {"Bomberman II", BOMBERMAN_II_PARAMETERS},
    {"Hydlide", HYDLIDE_PARAMETERS},
    {"Tecmo NBA Basketball", TECMO_NBA_BASKETBALL_PARAMETERS},
    {"Mega Man 3", MEGA_MAN_3_PARAMETERS},
    {"Mega Man 4", MEGA_MAN_4_PARAMETERS},
    {"Mega Man 5", MEGA_MAN_5_PARAMETERS},
    {"Mega Man 6", MEGA_MAN_6_PARAMETERS},
    {"Mike Tyson's Punch-Out!!", MIKE_TYSONS_PUNCH_OUT_PARAMETERS},
    {"Kirby's Adventure", KIRBYS_ADVENTURE_PARAMETERS},
    {"Ninja Gaiden II", NINJA_GAIDEN_II_PARAMETERS},
    {"Ninja Gaiden III", NINJA_GAIDEN_III_PARAMETERS},
    {"Super C", SUPER_C_PARAMETERS},
    {"Adventure Island", ADVENTURE_ISLAND_PARAMETERS},
    {"Adventure Island II", ADVENTURE_ISLAND_II_PARAMETERS},
    {"Adventure Island 3", ADVENTURE_ISLAND_3_PARAMETERS},
    {"Batman: The Video Game", BATMAN_THE_VIDEO_GAME_PARAMETERS},
    {"Batman Returns", BATMAN_RETURNS_PARAMETERS},
    {"Bionic Commando", BIONIC_COMMANDO_PARAMETERS},
    {"Blaster Master", BLASTER_MASTER_PARAMETERS},
    {"Bomberman", BOMBERMAN_PARAMETERS},
    {"Bubble Bobble", BUBBLE_BOBBLE_PARAMETERS},
    {"Chip 'n Dale: Rescue Rangers", CHIP_N_DALE_RESCUE_RANGERS_PARAMETERS},
    {"Chip 'n Dale: Rescue Rangers 2", CHIP_N_DALE_RESCUE_RANGERS_2_PARAMETERS},
    {"Double Dragon II", DOUBLE_DRAGON_II_PARAMETERS},
    {"Double Dragon III", DOUBLE_DRAGON_III_PARAMETERS},
    {"Dragon Warrior", DRAGON_WARRIOR_PARAMETERS},
    {"DuckTales 2", DUCKTALES_2_PARAMETERS},
    {"Galaxy 5000", GALAXY_5000_PARAMETERS},
    {"Gradius", GRADIUS_PARAMETERS},
    {"Gun.Smoke", GUN_SMOKE_PARAMETERS},
    {"Jackal", JACKAL_PARAMETERS},
    {"Kid Icarus", KID_ICARUS_PARAMETERS},
    {"Kung Fu", KUNG_FU_PARAMETERS},
    {"Life Force", LIFE_FORCE_PARAMETERS},
    {"Marble Madness", MARBLE_MADNESS_PARAMETERS},
    {"Metal Gear", METAL_GEAR_PARAMETERS},
    {"Phantom Fighter", PHANTOM_FIGHTER_PARAMETERS},
    {"Rad Racer", RAD_RACER_PARAMETERS},
    {"RoadBlasters", ROADBLASTERS_PARAMETERS},
    {"RoboCop", ROBOCOP_PARAMETERS},
    {"Rockin' Kats", ROCKIN_KATS_PARAMETERS},
    {"Rygar", RYGAR_PARAMETERS},
    {"Shatterhand", SHATTERHAND_PARAMETERS},
    {"Slalom", SLALOM_PARAMETERS},
    {"Snake Rattle n Roll", SNAKE_RATTLE_N_ROLL_PARAMETERS},
    {"StarTropics", STARTROPICS_PARAMETERS},
    {"Tecmo World Wrestling", TECMO_WORLD_WRESTLING_PARAMETERS},
    {"Tetris 2", TETRIS_2_PARAMETERS},
    {"Track & Field", TRACK_FIELD_PARAMETERS},
    {"Track & Field II", TRACK_FIELD_II_PARAMETERS},
    {"Xexyz", XEXYZ_PARAMETERS},
    {"StarTropics II: Zoda's Revenge", STARTROPICS_II_ZODAS_REVENGE_PARAMETERS},
    {"R.C. Pro-Am II", R_C_PRO_AM_II_PARAMETERS},
    {"Balloon Fight", BALLOON_FIGHT_PARAMETERS},
    {"The Rocketeer", THE_ROCKETEER_PARAMETERS},
    {"Orbit 16", ORBIT_INPUTS},
    {"Pulse Bay", PULSE_BAY_INPUTS},
    {"Breakbeat Bandit", BANDIT_INPUTS},
    {"Radio 1985", RADIO_INPUTS},
    {"Raster Dreams", RASTER_INPUTS},
    {"Chaos Cartridge", CHAOS_INPUTS},
    {"Bit Crusher", CRUSHER_INPUTS},
    {"Noise Department", NOISE_INPUTS},
    {"Trash Dash", DASH_INPUTS},
    {"Trash Dash 3", DASH3_INPUTS}
};

static constexpr GameDefinition dash3Output{"Trash Dash 3", DASH3_OUTPUTS};
static constexpr GameDefinition dashOutput{"Trash Dash", DASH_OUTPUTS};
static constexpr GameDefinition noiseOutput{"Noise Department", NOISE_OUTPUTS};
static constexpr GameDefinition crusherOutput{"Bit Crusher", CRUSHER_OUTPUTS};
static constexpr GameDefinition chaosOutput{"Chaos Cartridge", CHAOS_OUTPUTS};
static constexpr GameDefinition rasterOutput{"Raster Dreams", RASTER_OUTPUTS};
static constexpr GameDefinition radioOutput{"Radio 1985", RADIO_OUTPUTS};
static constexpr GameDefinition banditOutput{"Breakbeat Bandit", BANDIT_OUTPUTS};
static constexpr GameDefinition pulseBayOutput{"Pulse Bay", PULSE_BAY_OUTPUTS};
static constexpr GameDefinition orbitOutput{"Orbit 16", ORBIT_OUTPUTS};

/// @brief A container for memory maps of NES games
struct GameMap {
    const bool output;
    explicit GameMap(bool isOutput = false) : output(isOutput) { }

    const GameDefinition& definition(int id) const {
        if (output && id == ORBIT_16) return orbitOutput;
        if (output && id == PULSE_BAY) return pulseBayOutput;
        if (output && id == BREAKBEAT_BANDIT) return banditOutput;
        if (output && id == RADIO_1985) return radioOutput;
        if (output && id == RASTER_DREAMS) return rasterOutput;
        if (output && id == CHAOS_CARTRIDGE) return chaosOutput;
        if (output && id == BIT_CRUSHER) return crusherOutput;
        if (output && id == TRASH_DASH) return dashOutput;
        if (output && id == TRASH_DASH_3) return dash3Output;
        if (output && id == NOISE_DEPARTMENT) return noiseOutput;
        return games[id];
    }

    /// The engine publishes the selected game for the UI to display.
    std::atomic<int> gameId{-1};
    std::atomic<bool> legacyDash{false};

    /// @brief Return whether a game ID names a built-in map.
    static bool isValidGame(int id) { return id >= 0 && id < NUM_GAMES; }

    /// @brief Return a mapped entry, or nullptr for an unassigned/invalid ID.
    const GameParameter* getParameter(int elementId) const {
        const int id = gameId.load();
        if (!isValidGame(id) || elementId < 0 ||
            static_cast<unsigned>(elementId) >= definition(id).count) return nullptr;
        const auto* parameter = &definition(id).parameters[elementId];
        if (id == TRASH_DASH && legacyDash.load()) {
            if (parameter->address == dashLegacyStart.address) return &dashLegacyStart;
            if (parameter->address == dashLegacyCourse.address) return &dashLegacyCourse;
            if (parameter->address == dashLegacyDens.address) return &dashLegacyDens;
        }
        return parameter;
    }

    /// @brief Return zero (the empty-message sentinel) for invalid selections.
    uint16_t getAddress(int elementId) const {
        const auto* parameter = getParameter(elementId);
        return parameter ? parameter->address : 0;
    }

    /// @brief Return the first endpoint, or zero for an invalid selection.
    uint8_t getMinValue(int elementId) const {
        const auto* parameter = getParameter(elementId);
        return parameter ? parameter->minimum : 0;
    }

    /// @brief Return the second endpoint, or zero for an invalid selection.
    uint8_t getMaxValue(int elementId) const {
        const auto* parameter = getParameter(elementId);
        return parameter ? parameter->maximum : 0;
    }

    /// @brief Return whether a valid selection uses rising-edge toggles.
    bool isToggle(int elementId) const {
        const auto* parameter = getParameter(elementId);
        return parameter && parameter->toggle;
    }

    /// @brief Return the display name, including for unassigned rows.
    std::string getName(int elementId) const {
        const auto* parameter = getParameter(elementId);
        return parameter ? parameter->name : "Unassigned";
    }

    /// @brief Return zero while no valid game is selected.
    unsigned getNumCheats() const {
        const int id = gameId.load();
        return isValidGame(id) ? definition(id).count : 0;
    }

    /// @brief Return a game's display name, or the unselected placeholder.
    std::string getGameName(int id) const {
        return isValidGame(id) ? games[id].name : "No Game Selected";
    }

    /// @brief Select a valid game, otherwise clear the selection.
    void setGame(int id) { gameId.store(isValidGame(id) ? id : -1); }

};

#endif  // GAME_MAPS_HPP_
