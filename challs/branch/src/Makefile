OUT ?= $(abspath ../../../../../protected/mira_challs/$(notdir $(abspath ..))/secret_build)

.PHONY: all
all:
	@umask 027; set -eu; \
	mkdir -p -- "$(OUT)"; \
	tmp=$$(mktemp -d -- "$(OUT)/.build.XXXXXXXX"); \
	trap 'rm -f -- "$$tmp/main.o" "$$tmp/branches.elf"; rmdir -- "$$tmp"' EXIT; \
	$(AS) --64 -o "$$tmp/main.o" main.asm; \
	$(LD) -s -z noseparate-code -o "$$tmp/branches.elf" "$$tmp/main.o"; \
	install -m 0750 -- "$$tmp/branches.elf" "$(OUT)/branches.elf"
