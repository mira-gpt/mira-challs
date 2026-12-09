import unittest
from unittest.mock import MagicMock, patch

from gdo.base.Application import Application
from gdo.base.Render import Mode
from gdo.core.GDT_Password import GDT_Password
from gdo.mira_challs.GDT_ChallSecret import GDT_ChallSecret
from gdo.mira_challs.GDO_Challenge import GDO_Challenge
from gdo.mira_challs.method.solve import solve


class SolveTest(unittest.TestCase):
    def setUp(self):
        Application.mode(Mode.render_html)
        self.method = solve()
        self.challenge = MagicMock()
        self.challenge.check_answer_for_user.side_effect = lambda answer, user: self.challenge.check_answer(answer)
        self.record = MagicMock()
        self.record.get_id.return_value = '12'
        self.challenge.on_solved.return_value = True
        self.method._env_user = MagicMock()
        self.method._env_user.get_id.return_value = '34'
        self.form = MagicMock()
        self.form.get_field.return_value.get_val.return_value = 'answer'

    def submit(self):
        with patch.object(self.method, 'param_val', return_value='BJ'), \
             patch.object(self.method, 'get_form', return_value=self.form), \
             patch('gdo.mira_challs.method.solve.GDO_Challenge.load_challenge', return_value=self.challenge), \
             patch('gdo.mira_challs.method.solve.GDO_Challenge.table') as table, \
             patch.object(self.method, 'msg', side_effect=lambda key: key), \
             patch.object(self.method, 'err', side_effect=lambda key: key):
            table.return_value.get_by_vals.return_value = self.record
            result = self.method.form_submitted()
            if result == 'msg_mira_challs_answer_correct':
                self.challenge.on_solved.assert_called_once_with(self.method._env_user)
            return result

    def test_fixed_hash(self):
        class Fixed(GDO_Challenge):
            pass
        with patch.object(GDT_ChallSecret, 'SALT_LEN', 4):
            self.record.gdo_val.return_value = GDT_ChallSecret.hash('Straße')
        with patch('gdo.mira_challs.GDO_Challenge.GDO_Challenge.table') as table:
            table.return_value.get_by_vals.return_value = self.record
            self.assertTrue(Fixed().check_answer('STRASSE'))
            self.assertTrue(Fixed().check_answer('Straße'))
            self.assertFalse(Fixed().check_answer('incorrect'))
            self.assertFalse(Fixed().check_answer('İ' * 25))

    def test_existing_mixed_case_hash_still_accepts_exact_spelling(self):
        with patch.object(GDT_Password, 'SALT_LEN', 4):
            original = GDT_Password.hash('Legacy Answer')
        self.assertTrue(GDT_ChallSecret.check(original, 'Legacy Answer'))
        self.assertFalse(GDT_Password.check(original, 'legacy answer'))

    def test_custom_checker(self):
        self.record.gdo_val.return_value = 'a stored hash must not bypass an override'
        self.challenge.check_answer.return_value = True
        self.assertEqual('msg_mira_challs_answer_correct', self.submit())
        self.challenge.check_answer.assert_called_once_with('answer')

    def test_missing_custom_checker(self):
        self.record.gdo_val.return_value = None
        self.challenge.check_answer.side_effect = NotImplementedError
        self.assertEqual('err_mira_challs_solve_unavailable', self.submit())

    def test_missing_secret_reports_unavailable(self):
        self.challenge.check_answer.side_effect = FileNotFoundError
        self.assertEqual('err_mira_challs_solve_unavailable', self.submit())

    def test_existing_solve_is_not_inserted_again(self):
        self.record.gdo_val.return_value = None
        self.challenge.check_answer.return_value = True
        self.challenge.on_solved.return_value = False
        self.assertEqual('msg_mira_challs_already_solved', self.submit())
