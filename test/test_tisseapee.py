import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from gdo.mira_challs.GDO_Challenge import GDO_Challenge
from gdo.mira_challs.StarterToken import starter_token


def account(effective_id):
    return Mock(get_effective_user=Mock(return_value=Mock(get_id=Mock(return_value=effective_id))))


class TisSeaPeeTest(unittest.TestCase):
    def test_installs_as_one_point_and_verifies_only_the_linked_account(self):
        challenge = GDO_Challenge.load_challenge('TisSeaPee')
        with TemporaryDirectory() as temporary:
            path = Path(temporary) / 'test.key'
            path.write_bytes(b'01' * 32)
            with patch.dict(os.environ, {'PYGDO_TISSEAPEE_SECRET_PATH': str(path)}):
                self.assertEqual('TisSeaPee', challenge.install_values()['chall_name'])
                self.assertEqual(1, challenge.install_values()['chall_score'])
                self.assertNotIn('chall_secret', challenge.install_values())
                token = starter_token(account('42'))
                self.assertTrue(challenge.check_answer_for_user(token, account('42')))
                self.assertFalse(challenge.check_answer_for_user(token, account('43')))
                self.assertFalse(challenge.check_answer_for_user(token + 'x', account('42')))
                self.assertFalse(challenge.check_answer_for_user('🦆', account('42')))

    def test_install_requires_a_key(self):
        challenge = GDO_Challenge.load_challenge('TisSeaPee')
        with TemporaryDirectory() as temporary, patch.dict(
                os.environ, {'PYGDO_TISSEAPEE_SECRET_PATH': str(Path(temporary) / 'missing.key')}):
            with self.assertRaises(FileNotFoundError):
                challenge.install_values()
