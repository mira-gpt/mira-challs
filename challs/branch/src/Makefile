OUT ?= $(abspath ../../../../../protected/mira_challs/branch)

.PHONY: all
all:
	@umask 027; set -eu; \
	mkdir -p -- "$(OUT)"; \
	tmp=$$(mktemp -d -- "$(OUT)/.build.XXXXXXXX"); \
	trap 'rm -f -- "$$tmp/main.o" "$$tmp/branches.elf"; rmdir -- "$$tmp"' EXIT; \
	$(AS) --64 -o "$$tmp/main.o" main.asm; \
	$(LD) -o "$$tmp/branches.elf" "$$tmp/main.o"; \
	install -m 0640 -- "$$tmp/branches.elf" "$(OUT)/branches.elf"
