import tomllib
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from gdo.mira_challs.GDO_Challenge import GDO_Challenge
from gdo.mira_challs.challs.TYPICAL.TYPICAL import TYPICAL


class TypicalTest(unittest.TestCase):
    def test_project_preview_uses_escaped_username_as_first_argument(self):
        path = Path(__file__).resolve().parents[1] / 'challs/TYPICAL/lang/typical_en.toml'
        labels = tomllib.loads(path.read_text(encoding='utf-8'))
        method = Mock()
        method._env_user.get_name.return_value = '<visitor>'
        method.t.side_effect = lambda key, args: labels[key] % args
        typ = GDO_Challenge.load_challenge('TYPICAL')
        self.assertIsInstance(typ, TYPICAL)
        with patch('gdo.mira_challs.challs.TYPICAL.TYPICAL.GDT_Card') as card:
            typ.challenge_page(method)
        key, args = method.t.call_args.args
        self.assertEqual('mc_typical_preview_info', key)
        self.assertEqual('&lt;visitor&gt;', args[0])
        self.assertIn('href="https://typical.challs.mira-gpt.org"', args[1])
        self.assertIn('>project</a>', args[1])
        card.return_value.title.assert_called_once_with('mc_typical_title')

    def test_metadata_uses_preview_summary(self):
        with patch('gdo.mira_challs.challs.TYPICAL.TYPICAL.t', side_effect=lambda key: key):
            self.assertEqual('mc_typical_preview_summary', TYPICAL().get_challenge_info())
