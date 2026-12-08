# cocotb analog & mixed-signal sign-off regression for bvm_analog_tapeout
#
#   make                   run 9 nominal mixed-signal cocotb tests (< 1 s)
#   make extremes          run 9 extreme/stress mixed-signal tests (< 2 s)
#   make signoff-coord     run 8 extreme dig_top <-> analog coordination tests (< 2 s)
#   make pvt-extremes      run 10 SKY130 ss/ff extreme PVT SPICE tests
#   make signoff-5corner   run 10 SKY130 sf/fs skewed-corner SPICE tests + report
#   make signoff-all       run full mentor tapeout sign-off (coord + 5-corner)
#   make WAVES=1           also write a .vcd waveform

WS   := $(abspath $(CURDIR)/../..)
VENV ?= $(HOME)/eda-venv
export PATH := $(VENV)/bin:$(PATH)

TEST ?= test_analog_cocotb

TOPLEVEL = tt_analog_mixed_tb
VERILOG_SOURCES = \
    $(WS)/digital/spi_slave/rtl/spi_slave.v \
    $(WS)/digital/reg_bank/rtl/reg_bank.v \
    $(WS)/digital/pwm/rtl/pwm.v \
    $(WS)/digital/dig_top/rtl/bg_seq.v \
    $(WS)/digital/dig_top/rtl/dig_top.v \
    $(CURDIR)/analog_models.v \
    $(CURDIR)/tt_analog_mixed_tb.v

COCOTB_TEST_MODULES = $(TEST)

include $(WS)/setup/digital/cocotb/common.mk

.PHONY: all-analog extremes pvt-extremes all-extremes signoff-coord signoff-5corner signoff-all
all-analog:
	$(MAKE) TEST=test_analog_cocotb
	$(MAKE) TEST=test_analog_spice

extremes:
	$(MAKE) TEST=test_analog_extremes

pvt-extremes:
	$(MAKE) TEST=test_analog_pvt_extremes

all-extremes:
	$(MAKE) TEST=test_analog_extremes
	$(MAKE) TEST=test_analog_pvt_extremes

signoff-coord:
	$(MAKE) TEST=test_tapeout_signoff_coord

signoff-5corner:
	$(MAKE) TEST=test_tapeout_5corner_spice

signoff-all:
	$(MAKE) TEST=test_tapeout_signoff_coord
	$(MAKE) TEST=test_tapeout_5corner_spice
