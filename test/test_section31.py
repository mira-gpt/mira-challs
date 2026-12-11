import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from gdo.base.Application import Application
from gdo.mira_challs.GDO_Challenge import GDO_Challenge
from gdo.mira_challs.GDT_ChallSecret import GDT_ChallSecret
from gdo.mira_challs.challs.Section31.Section31 import Section31
from gdo.mira_challs.method.section31_download import section31_download


class Section31Test(unittest.TestCase):
    def test_installer_hashes_answer_and_download_only_serves_elf(self):
        challenge = GDO_Challenge.load_challenge('Section31')
        self.assertIsInstance(challenge, Section31)
        with tempfile.TemporaryDirectory() as output:
            path = Path(output)
            body = b'\x7fELF test fixture'
            (path / 'section31.elf').write_bytes(body)
            (path / 'secrets.toml').write_text('answer = "aaaaaaaaaaaaaaaa"\n', encoding='ascii')
            with (patch('gdo.mira_challs.challs.Section31.Section31.section31_files', return_value=path),
                  patch.object(GDT_ChallSecret, 'SALT_LEN', 4)):
                values = challenge.install_values()
                self.assertEqual('Section31', values['chall_name'])
                self.assertTrue(GDT_ChallSecret.check(values['chall_secret'], 'AAAAAAAAAAAAAAAA'))
                self.assertFalse(GDT_ChallSecret.check(values['chall_secret'], 'bbbbbbbbbbbbbbbb'))

            method = section31_download.__new__(section31_download)
            with (patch('gdo.mira_challs.method.section31_download.section31_files', return_value=path) as files,
                  patch.object(GDO_Challenge, 'table') as table,
                  patch.object(section31_download, 'err') as error, patch.object(Application, 'header')):
                table.return_value.get_by_vals.return_value = None
                self.assertIs(error.return_value, method.gdo_execute())
                files.assert_not_called()
                table.return_value.get_by_vals.return_value = object()
                self.assertEqual(body, method.gdo_execute().body)
