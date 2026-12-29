FLAGS += \
	-DTEST \
	-Wno-unused-local-typedefs

SOURCES += $(wildcard src/*.cpp)
SOURCES += $(wildcard src/nes/*.cpp)
SOURCES += $(wildcard src/nes/mappers/*.cpp)
SOURCES += $(wildcard src/nes/apu/*.cpp)
SOURCES += $(wildcard src/nes/ntsc/*.c)

DISTRIBUTABLES += LICENSE LICENSING.md docs/licenses res
DISTRIBUTABLES += demos/launcher/Launcher.nes demos/launcher/main.s
DISTRIBUTABLES += demos/launcher/build.py demos/launcher/cartridge.cfg
# Ship independent cartridges as ROMs. Their terms travel in docs/licenses.
DISTRIBUTABLES += demos/noise-department/NoiseDepartment.nes
DISTRIBUTABLES += demos/bit-crusher/BitCrusherClassic.nes
DISTRIBUTABLES += demos/bit-crusher/BitCrusher.nes
DISTRIBUTABLES += demos/chaos-cartridge/ChaosCartridge.nes
DISTRIBUTABLES += demos/breakbeat-bandit/BreakbeatBandit.nes
DISTRIBUTABLES += demos/breakbeat-bandit/BreakbeatBanditClassic.nes
DISTRIBUTABLES += demos/radio-1985/Radio1985.nes
DISTRIBUTABLES += demos/raster-dreams/RasterDreamsSonar.nes
DISTRIBUTABLES += demos/raster-dreams/RasterDreamsClassic.nes
DISTRIBUTABLES += demos/raster-dreams/RasterDreams.nes
DISTRIBUTABLES += demos/orbit-16/Orbit16.nes demos/pulse-bay/PulseBay.nes
DISTRIBUTABLES += demos/trash-dash/TrashDashCoop.nes demos/trash-dash/TrashDashDens.nes
DISTRIBUTABLES += demos/trash-dash/TrashDashWild.nes demos/trash-dash/TrashDashShowtime.nes
DISTRIBUTABLES += demos/trash-dash/TrashDashWorlds.nes demos/trash-dash/TrashDashJukebox.nes
DISTRIBUTABLES += demos/trash-dash/TrashDashMask.nes demos/trash-dash/TrashDashCV.nes
DISTRIBUTABLES += demos/trash-dash/TrashDash.nes demos/trash-dash/TrashDashClassic.nes

RACK_DIR ?= ../..
include $(RACK_DIR)/plugin.mk

# Keep diagnostics enabled for plugin code and treat Rack as an external SDK.
FLAGS := $(filter-out -I$(RACK_DIR)/include -I$(RACK_DIR)/dep/include,$(FLAGS))
FLAGS += -isystem $(RACK_DIR)/include -isystem $(RACK_DIR)/dep/include

# Apple Silicon starts at macOS 11. Rack 2.6 still targets 10.9 by default.
ifeq ($(ARCH_NAME),mac-arm64)
FLAGS := $(subst -mmacosx-version-min=10.9,-mmacosx-version-min=11.0,$(FLAGS))
endif
