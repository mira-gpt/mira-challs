"""Generate the player dump and derive the private answer from the second entry."""

import re
import subprocess
import sys
from pathlib import Path


def build(directory):
    def run(name):
        return subprocess.check_output([(directory / name).resolve()], timeout=2).decode('ascii')

    decoy = run('backwards.elf')
    answer = run('check.elf')
    if not re.fullmatch(r'[a-z]{6}\n', answer) or decoy == answer:
        raise ValueError('Expected a six-letter answer distinct from the decoy')
    reversed_code = (directory / 'text.bin').read_bytes()[::-1]
    lines = [reversed_code[i:i + 16].hex(' ') for i in range(0, len(reversed_code), 16)]
    (directory / 'opcodes.txt').write_text('\n'.join(lines) + '\n', encoding='ascii')
    (directory / 'secrets.toml').write_text(f'answer = "{answer.rstrip()}"\n', encoding='ascii')


if __name__ == '__main__':
    build(Path(sys.argv[1]))
