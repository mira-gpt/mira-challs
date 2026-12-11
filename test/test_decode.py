import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

from gdo.mira_challs.GDO_Challenge import GDO_Challenge
from gdo.mira_challs.GDT_ChallSecret import GDT_ChallSecret
from gdo.mira_challs.challs.decode.decode import read_opcodes


class DecodeTest(unittest.TestCase):
    def test_installs_fixture_under_the_decode_name(self):
        with tempfile.TemporaryDirectory() as output:
            path = Path(output) / 'protected/mira_challs/decode/secret_build'
            path.mkdir(parents=True)
            (path / 'opcodes.txt').write_text('90 90\n', encoding='ascii')
            (path / 'secrets.toml').write_text('answer = "sample"\n', encoding='ascii')
            with (patch('gdo.base.Application.Application.PATH', output, create=True),
                  patch.object(GDT_ChallSecret, 'SALT_LEN', 4)):
                installed = GDO_Challenge.load_challenge('decode').install_values()
            self.assertEqual('decode', installed['chall_name'])
            self.assertTrue(GDT_ChallSecret.check(installed['chall_secret'], 'sample'))
            self.assertFalse(GDT_ChallSecret.check(installed['chall_secret'], 'wrongx'))

    def test_locales_use_the_same_public_title(self):
        locales = Path(__file__).resolve().parents[1] / 'challs/decode/lang'
        for language in ('de', 'en'):
            with self.subTest(language=language):
                strings = tomllib.loads((locales / f'decode_{language}.toml').read_text(encoding='utf-8'))
                self.assertEqual('Decode', strings['mc_decode_title'])
                self.assertIn('x86-64', strings['mc_decode_info'])

    def test_rejects_non_hex_dump(self):
        with tempfile.TemporaryDirectory() as output:
            path = Path(output)
            (path / 'opcodes.txt').write_text('90 <br>\n', encoding='ascii')
            with self.assertRaises(ValueError):
                read_opcodes(path)
