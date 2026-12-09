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
from gdo.mira_challs.challs.branches.branches import branches
from gdo.mira_challs.method.branch_download import branch_download
from gdo.mira_challs.method.branches_download import branches_download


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

    @unittest.skipUnless(all(shutil.which(exe) for exe in ('make', 'as', 'ld')),
                         'requires GNU binutils and make')
    def test_fork_build_has_distinct_paths_and_an_independent_download(self):
        source = Path(__file__).resolve().parents[1] / 'challs/branches/src'
        with tempfile.TemporaryDirectory() as output:
            path = Path(output)
            subprocess.run(['make', '-s', '-C', str(source), f'OUT={output}'], check=True)
            binary = path / 'branches.elf'
            binary.chmod(0o750)
            amber, blue, amber_again = (
                subprocess.run([binary, *args], check=True, capture_output=True, timeout=2, text=True)
                for args in ([], ['sample'], [])
            )
            for run in (amber, blue, amber_again):
                self.assertRegex(run.stdout, r'^[0-9a-f]{8}\n$')
                self.assertRegex(run.stderr, r'^Ghost: (?:0|80) ms \| Stopwatch: [0-9]+ us\n$')
            self.assertTrue(amber.stderr.startswith('Ghost: 80 ms'))
            self.assertTrue(blue.stderr.startswith('Ghost: 0 ms'))
            self.assertEqual(15, int(amber.stdout, 16) - int(blue.stdout, 16))
            self.assertEqual(amber.stdout, amber_again.stdout)
            self.assertIsInstance(GDO_Challenge.load_challenge('branches'), branches)
            method = branches_download.__new__(branches_download)
            with (patch('gdo.mira_challs.method.branches_download.branches_files', return_value=path),
                  patch.object(GDO_Challenge, 'table') as table,
                  patch.object(Application, 'header')):
                response = method.gdo_execute()
            table.return_value.get_by_vals.assert_called_once_with({'chall_name': 'branches'})
            self.assertEqual(binary.read_bytes(), response.body)
