OUT ?= $(abspath ../build)
OBJCOPY ?= objcopy
PYTHON ?= python3

.PHONY: all
all:
	@umask 077; set -eu; \
	mkdir -p -- "$(OUT)"; \
	tmp=$$(mktemp -d -- "$(OUT)/.build.XXXXXXXX"); \
	trap 'rm -f -- "$$tmp/main.o" "$$tmp/text.bin" "$$tmp/backwards.elf" "$$tmp/check.elf" "$$tmp/opcodes.txt" "$$tmp/secrets.toml"; rmdir -- "$$tmp"' EXIT; \
	$(AS) --64 -o "$$tmp/main.o" main.asm; \
	$(LD) -o "$$tmp/backwards.elf" "$$tmp/main.o"; \
	$(LD) -e second_entry -o "$$tmp/check.elf" "$$tmp/main.o"; \
	$(OBJCOPY) -O binary --only-section=.text "$$tmp/backwards.elf" "$$tmp/text.bin"; \
	$(PYTHON) build_fixture.py "$$tmp"; \
	install -m 0700 -- "$$tmp/backwards.elf" "$(OUT)/backwards.elf"; \
	install -m 0600 -- "$$tmp/opcodes.txt" "$(OUT)/opcodes.txt"; \
	install -m 0600 -- "$$tmp/secrets.toml" "$(OUT)/secrets.toml"
