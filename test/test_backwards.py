import platform
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

from gdo.mira_challs.GDO_Challenge import GDO_Challenge
from gdo.mira_challs.GDT_ChallSecret import GDT_ChallSecret
from gdo.mira_challs.challs.backwards.backwards import read_opcodes


class BackwardsTest(unittest.TestCase):
    @unittest.skipUnless(
        sys.platform == 'linux' and platform.machine() == 'x86_64'
        and all(shutil.which(exe) for exe in ('make', 'as', 'ld', 'objcopy')),
        'requires Linux x86-64, GNU binutils and make',
    )
    def test_dump_reverses_text_and_decoy_is_not_a_valid_solve(self):
        source = Path(__file__).resolve().parents[1] / 'challs/backwards/src'
        with tempfile.TemporaryDirectory() as output:
            path = Path(output)
            subprocess.run(['make', '-s', '-C', str(source), f'OUT={path}', f'PYTHON={sys.executable}'], check=True)
            elf = path / 'backwards.elf'
            raw = path / 'text.bin'
            subprocess.run(['objcopy', '-O', 'binary', '--only-section=.text', str(elf), str(raw)], check=True)
            code = raw.read_bytes()
            self.assertEqual(code, bytes.fromhex(read_opcodes(path))[::-1])
            self.assertIn(bytes.fromhex('0f 05 0f 04 62 90 e8 48 83 ec 08'), code)
            self.assertEqual(bytes.fromhex('0f 05'), code[-2:])
            decoy = subprocess.check_output([elf], timeout=2, text=True).strip()
            answer = tomllib.loads((path / 'secrets.toml').read_text(encoding='ascii'))['answer']
            with (patch('gdo.mira_challs.challs.backwards.backwards.fixture_dir', return_value=path),
                  patch.object(GDT_ChallSecret, 'SALT_LEN', 4)):
                installed = GDO_Challenge.load_challenge('backwards').install_values()
            self.assertTrue(GDT_ChallSecret.check(installed['chall_secret'], answer))
            self.assertFalse(GDT_ChallSecret.check(installed['chall_secret'], decoy))

    def test_rejects_non_hex_dump(self):
        with tempfile.TemporaryDirectory() as output:
            path = Path(output)
            (path / 'opcodes.txt').write_text('0f 05 <br>\n', encoding='ascii')
            with self.assertRaises(ValueError):
                read_opcodes(path)
