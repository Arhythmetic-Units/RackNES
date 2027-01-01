// Controller-driven co-op checks for the bundled Trash Dash 3 cartridge.
// SPDX-License-Identifier: GPL-3.0-or-later
#ifndef RACKNES_TESTS_TD3_HPP
#define RACKNES_TESTS_TD3_HPP

#include "../src/nes/emulator.hpp"

/// Use the published Start Course mailbox at the lineup. Once the course
/// starts the pilots can only read RAM and press buttons. The second pad
/// either follows the leader, jumps independently or doubles back.
static int td3_pair(const char* path, int course, int runner, int rhythm, int partner) {
    assert(course >= 1 && course <= 99 && runner >= 0 && runner < 4);
    assert(rhythm >= 0 && partner >= 0 && partner < 3);
    std::unique_ptr<NES::Emulator> game(new NES::Emulator);
    assert(game->load_game(path));
    game->set_sample_rate(48000);
    game->set_clock_rate(768000);
    auto* ram = game->get_memory_buffer();
    bool started = false, jump = false, played = false;
    int previous = 0, cycles = 0, attempts = 0;
    const int right = 128, left = 64, run = 2, a = 1;
    const bool swim = course == 21 || course == 25 || course == 31 ||
                      course == 66 || course == 76;
    for (int frame = 0; frame < 4200; ++frame) {
        int first = 0, second = 0;
        const int mode = ram[0];
        if (!played) ram[0x60a] = course;
        if (frame == 11) first = 4;  // Two players
        if (frame == 20) first = a;  // Quick run
        if (frame == 70) first = 8;
        if (frame >= 30 && frame < 30 + runner * 4 && frame % 4 == 2) first = 32;
        if (mode == 1) {
            played = true;
            assert(ram[2] == 1 && ram[3] == course - 1 && !ram[0x4a7]);
            const int x = ram[0x2e], y = ram[0x2f];
            const int vy = static_cast<int8_t>(ram[0x31]);
            const bool grounded = ram[0x34], shield = ram[0x38];
            const int pattern = rhythm + attempts;
            if (course == 98 && ram[0x71] == 7 && ram[0x4aa] == 3) {
                first = right | run;
                if (grounded) jump = x >= 65 && x < 190;
                if (jump && vy <= 0) first |= a;
            } else if (ram[0x71] == 7) {
                // Line up a stomp or use the captain's moving counter pad.
                const int target = ram[0x4af] ? ram[0x4a8] : ram[0x63] + 8;
                first = target > x + 5 ? right : target < x - 5 ? left : 0;
                if (course == 98) {
                    // Hold through ascent to reach the high magnet pad.
                    jump = grounded ? frame % 2 == 0 : vy < 0;
                } else {
                    if (grounded) jump = !jump;
                    if (pattern % 3 == 1 && vy < -55 && y < 120) jump = false;
                    if (pattern % 3 != 2 && shield && vy > 4 && !ram[0x5c] && y > 132)
                        jump = !jump;
                }
                if (jump) first |= a;
            } else if (!ram[0x36] && x < 94 - (pattern % 4) * 9) {
                jump = false;
                first = right | run;
            } else {
                first = right | run;
                if ((frame + attempts * 3) % 9 == 0 && grounded) first = right;
                if (swim) {
                    if (y > 38) first |= a;
                } else {
                    if (grounded && vy >= 0) jump = !jump;
                    if (pattern % 5 == 4 && y < 84 && vy < 0) jump = false;
                    if (jump) first |= a;
                    if (shield && vy >= 15 + (pattern % 3) * 8 && !ram[0x5c]) first &= ~a;
                    if (!grounded && !ram[0x5d] && vy > -16 - (pattern % 5) * 7 &&
                        vy < -(pattern % 4) * 6) first &= ~run;
                }
            }
            second = first;
            if (partner == 1)
                second = right | (frame % 36 < 18 ? a : 0) | (frame % 12 < 9 ? run : 0);
            if (partner == 2)
                second = (frame % 120 < 80 ? right | run : left) | (frame % 51 < 34 ? a : 0);
        }
        if (played && mode == 4 && ram[0x639]) {
            assert(ram[2] == 1 && ram[3] == course - 1 && ram[0x639] == 1);
            std::printf("CLEAR %d at %d, retries %d\n", course, frame, attempts);
            return 0;
        }
        if (played && (mode == 0 || mode == 5)) break;
        if (mode == 3 && previous != mode) ++attempts;
        previous = mode;
        game->set_controllers(first, second);
        for (;;) {
            game->cycle([]() {});
            if (++cycles == 37) {
                for (int channel = 0; channel < 5; ++channel) game->get_audio_sample(channel);
                cycles = 0;
            }
            if (!game->is_video_frame_complete()) started = true;
            else if (started) break;
        }
    }
    std::fprintf(stderr, "Course %d stopped in section %d, camera %d, retries %d\n",
                 course, ram[0x71], ram[0x36], attempts);
    return 1;
}

#endif
