FLAGS += \
	-DTEST \
	-Wno-unused-local-typedefs

SOURCES += $(wildcard src/*.cpp)
SOURCES += $(wildcard src/nes/*.cpp)
SOURCES += $(wildcard src/nes/mappers/*.cpp)
SOURCES += $(wildcard src/nes/apu/*.cpp)
SOURCES += $(wildcard src/nes/ntsc/*.c)

DISTRIBUTABLES += LICENSE LICENSING.md docs/licenses res demos/orbit-16/Orbit16.nes

RACK_DIR ?= ../..
include $(RACK_DIR)/plugin.mk

# Keep diagnostics enabled for plugin code and treat Rack as an external SDK.
FLAGS := $(filter-out -I$(RACK_DIR)/include -I$(RACK_DIR)/dep/include,$(FLAGS))
FLAGS += -isystem $(RACK_DIR)/include -isystem $(RACK_DIR)/dep/include

# Apple Silicon starts at macOS 11. Rack 2.6 still targets 10.9 by default.
ifeq ($(ARCH_NAME),mac-arm64)
FLAGS := $(subst -mmacosx-version-min=10.9,-mmacosx-version-min=11.0,$(FLAGS))
endif
