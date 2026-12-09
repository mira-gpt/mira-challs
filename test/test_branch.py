import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from gdo.base.Application import Application
from gdo.mira_challs.GDO_Challenge import GDO_Challenge
from gdo.mira_challs.GDT_ChallSecret import GDT_ChallSecret
from gdo.mira_challs.challs.branch.branch import branch
from gdo.mira_challs.method.branch_download import branch_download


class BranchTest(unittest.TestCase):
    @unittest.skipUnless(all(shutil.which(exe) for exe in ('make', 'as', 'ld')),
                         'requires GNU binutils and make')
    def test_build_install_and_download_use_separate_artifacts(self):
        source = Path(__file__).resolve().parents[1] / 'challs/branch/src'
        with tempfile.TemporaryDirectory() as output:
            path = Path(output)
            subprocess.run(['make', '-s', '-C', str(source), f'OUT={output}'], check=True)
            self.assertFalse((path / 'secrets.toml').exists())
            (path / 'secrets.toml').write_text('answer = "ab12cd34"\n', encoding='utf-8')
            with (patch('gdo.mira_challs.challs.branch.branch.branch_files', return_value=path),
                  patch.object(GDT_ChallSecret, 'SALT_LEN', 4)):
                self.assertIn('chall_secret', branch().install_values())
            method = branch_download.__new__(branch_download)
            with (patch('gdo.mira_challs.method.branch_download.branch_files', return_value=path) as files,
                  patch.object(GDO_Challenge, 'table') as table,
                  patch.object(branch_download, 'err') as error, patch.object(Application, 'header')):
                table.return_value.get_by_vals.return_value = None
                self.assertIs(error.return_value, method.gdo_execute())
                files.assert_not_called()
                table.return_value.get_by_vals.return_value = object()
                response = method.gdo_execute()
            self.assertEqual((path / 'branches.elf').read_bytes(), response.body)
            self.assertTrue(response.body.startswith(b'\x7fELF'))
