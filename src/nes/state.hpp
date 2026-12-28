// RackNES patch memory validation.
// Copyright 2026 RackNES contributors
// SPDX-License-Identifier: GPL-3.0-or-later

#ifndef NES_STATE_HPP
#define NES_STATE_HPP

#include <jansson.h>
#include <string>
#include "../base64.h"

namespace NES {

/// Bound decoding before calling the legacy decoder, which throws on bad input.
/// Require the canonical encoding written by RackNES, including padding.
inline bool decode_memory(json_t* value, std::size_t limit, std::string& bytes) {
    if (!json_is_string(value) || json_string_length(value) > (limit + 2) / 3 * 4 ||
        json_string_length(value) % 4) return false;
    const std::string encoded(json_string_value(value), json_string_length(value));
    if (encoded.find_first_not_of(
            "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=")
            != std::string::npos) return false;
    const auto padding = encoded.find('=');
    if (padding != std::string::npos && encoded.substr(padding) != "=" &&
        encoded.substr(padding) != "==") return false;
    bytes = base64_decode(encoded);
    return bytes.size() <= limit && base64_encode(bytes) == encoded;
}

/// Absent fields retain their defaults in older patches.
inline bool valid_memory(json_t* object, const char* key, std::size_t size) {
    json_t* value = json_object_get(object, key);
    std::string bytes;
    return !value || (decode_memory(value, size, bytes) && bytes.size() == size);
}

inline bool valid_index(json_t* object, const char* key, int maximum) {
    json_t* value = json_object_get(object, key);
    return !value || (json_is_integer(value) && json_integer_value(value) >= 0 &&
        json_integer_value(value) <= maximum);
}

}  // namespace NES

#endif  // NES_STATE_HPP
