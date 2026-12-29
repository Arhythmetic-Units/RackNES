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
DISTRIBUTABLES += demos/noise-department/NoiseDepartment.nes demos/noise-department/README.md
DISTRIBUTABLES += demos/noise-department/build.py demos/noise-department/main.s demos/noise-department/cartridge.cfg
DISTRIBUTABLES += demos/bit-crusher/BitCrusherClassic.nes
DISTRIBUTABLES += demos/bit-crusher/BitCrusher.nes demos/bit-crusher/main.s
DISTRIBUTABLES += demos/bit-crusher/build.py demos/bit-crusher/cartridge.cfg demos/bit-crusher/README.md
DISTRIBUTABLES += demos/chaos-cartridge/ChaosCartridge.nes demos/chaos-cartridge/README.md
DISTRIBUTABLES += demos/chaos-cartridge/build.py demos/chaos-cartridge/cartridge.cfg
DISTRIBUTABLES += $(wildcard demos/chaos-cartridge/*.s)
DISTRIBUTABLES += demos/breakbeat-bandit/BreakbeatBandit.nes
DISTRIBUTABLES += demos/breakbeat-bandit/BreakbeatBanditClassic.nes
DISTRIBUTABLES += demos/breakbeat-bandit/main.s demos/breakbeat-bandit/build.py
DISTRIBUTABLES += demos/breakbeat-bandit/cartridge.cfg demos/breakbeat-bandit/README.md
DISTRIBUTABLES += demos/radio-1985/Radio1985.nes demos/radio-1985/main.s
DISTRIBUTABLES += demos/radio-1985/build.py demos/radio-1985/cartridge.cfg demos/radio-1985/README.md
DISTRIBUTABLES += demos/raster-dreams/check.py
DISTRIBUTABLES += demos/raster-dreams/RasterDreamsSonar.nes demos/raster-dreams/sonar.cfg
DISTRIBUTABLES += demos/raster-dreams/RasterDreamsClassic.nes
DISTRIBUTABLES += demos/raster-dreams/classic/main.s demos/raster-dreams/classic/cartridge.cfg
DISTRIBUTABLES += demos/raster-dreams/classic/build.py
DISTRIBUTABLES += demos/raster-dreams/RasterDreams.nes demos/raster-dreams/main.s
DISTRIBUTABLES += demos/raster-dreams/build.py demos/raster-dreams/cartridge.cfg demos/raster-dreams/README.md
DISTRIBUTABLES += demos/orbit-16/Orbit16.nes demos/pulse-bay/PulseBay.nes
DISTRIBUTABLES += demos/trash-dash/TrashDashCoop.nes demos/trash-dash/TrashDashDens.nes
DISTRIBUTABLES += demos/trash-dash/TrashDashWild.nes demos/trash-dash/TrashDashShowtime.nes
DISTRIBUTABLES += demos/trash-dash/TrashDashWorlds.nes demos/trash-dash/TrashDashJukebox.nes
DISTRIBUTABLES += demos/trash-dash/TrashDashMask.nes
DISTRIBUTABLES += demos/trash-dash/TrashDashCV.nes
DISTRIBUTABLES += demos/trash-dash/TrashDash.nes demos/trash-dash/TrashDashClassic.nes
# Include the cartridge's corresponding source and shared graphics helpers.
DISTRIBUTABLES += $(wildcard demos/trash-dash/*.s demos/trash-dash/*.py)
DISTRIBUTABLES += demos/trash-dash/cartridge.cfg demos/trash-dash/README.md
DISTRIBUTABLES += demos/trash-dash/clear.txt demos/trash-dash/den.txt demos/trash-dash/coop.txt
DISTRIBUTABLES += demos/acid-arcade/build.py demos/hex-moth/build.py

RACK_DIR ?= ../..
include $(RACK_DIR)/plugin.mk

# Keep diagnostics enabled for plugin code and treat Rack as an external SDK.
FLAGS := $(filter-out -I$(RACK_DIR)/include -I$(RACK_DIR)/dep/include,$(FLAGS))
FLAGS += -isystem $(RACK_DIR)/include -isystem $(RACK_DIR)/dep/include

# Apple Silicon starts at macOS 11. Rack 2.6 still targets 10.9 by default.
ifeq ($(ARCH_NAME),mac-arm64)
FLAGS := $(subst -mmacosx-version-min=10.9,-mmacosx-version-min=11.0,$(FLAGS))
endif
