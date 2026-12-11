import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from gdo.base.Application import Application
from gdo.mira_challs.GDO_Challenge import GDO_Challenge
from gdo.mira_challs.GDT_ChallSecret import GDT_ChallSecret
from gdo.mira_challs.method.thirteen_download import thirteen_download


class ThirteenTest(unittest.TestCase):
    def test_hash_and_public_download(self):
        challenge = GDO_Challenge.load_challenge('thirteen')
        with tempfile.TemporaryDirectory() as output:
            path = Path(output)
            body = b'\x7fELF test fixture'
            (path / 'thirteen.elf').write_bytes(body)
            (path / 'secrets.toml').write_text('answer = "deadbeefdeadbeef"\n', encoding='ascii')
            with (patch('gdo.mira_challs.challs.thirteen.thirteen.private_challenge_dir', return_value=path),
                  patch.object(GDT_ChallSecret, 'SALT_LEN', 4)):
                values = challenge.install_values()
                self.assertEqual('thirteen', values['chall_name'])
                self.assertTrue(GDT_ChallSecret.check(values['chall_secret'], 'DEADBEEFDEADBEEF'))
                self.assertFalse(GDT_ChallSecret.check(values['chall_secret'], '0' * 16))

            method = thirteen_download.__new__(thirteen_download)
            with (patch('gdo.mira_challs.method.thirteen_download.private_challenge_dir', return_value=path) as files,
                  patch.object(GDO_Challenge, 'table') as table,
                  patch.object(thirteen_download, 'err') as error, patch.object(Application, 'header') as header):
                table.return_value.get_by_vals.return_value = None
                self.assertIs(error.return_value, method.gdo_execute())
                files.assert_not_called()
                table.return_value.get_by_vals.return_value = object()
                self.assertEqual(body, method.gdo_execute().body)
                header.assert_called_once_with('Content-Disposition', 'attachment; filename="thirteen.elf"')
