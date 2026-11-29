# cocotb analog & mixed-signal regression for bvm_analog_tapeout
#
#   make                         run 9 nominal mixed-signal cocotb tests (< 1 s)
#   make extremes                run 9 extreme/stress mixed-signal cocotb tests (< 1 s)
#   make TEST=test_analog_spice  run 8 nominal SKY130 transistor-level ngspice tests
#   make pvt-extremes            run 10 SKY130 extreme PVT corner tests (ss/-40C/1.62V, ff/125C/1.98V)
#   make all-analog              run nominal mixed-signal + nominal SPICE
#   make all-extremes            run extreme mixed-signal + extreme PVT SPICE
#   make WAVES=1                 also write a .vcd waveform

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

.PHONY: all-analog extremes pvt-extremes all-extremes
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
