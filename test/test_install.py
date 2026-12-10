import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from gdo.mira_challs.method.install import discover_challenges, install
from gdo.mira_challs.method.install_one import install_one


class InstallTest(unittest.TestCase):
    def test_install_methods_require_owner(self):
        with patch('gdo.base.Application.Application.get_mode', return_value=None):
            self.assertEqual('owner', install().gdo_user_permission())
            self.assertEqual('owner', install_one().gdo_user_permission())

    def test_default_directory_uses_module_file_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            module = MagicMock()
            module.file_path.return_value = tmp
            with patch('gdo.mira_challs.method.install.module_mira_challs.instance', return_value=module):
                self.assertEqual(discover_challenges(), ([], []))
            module.file_path.assert_called_once_with('challs')

    def test_discovery_skips_installed_and_incomplete(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ('BJ', 'Already', 'Incomplete', 'Broken'):
                (root / name).mkdir()
                if name != 'Incomplete':
                    (root / name / f'{name}.py').touch()
            table = MagicMock()
            table.get_by_vals.side_effect = lambda vals: vals['chall_name'] == 'Already'
            def load(name):
                if name == 'Broken':
                    raise AttributeError(name)
                return object()
            with patch('gdo.mira_challs.method.install.GDO_Challenge.table', return_value=table), \
                 patch('gdo.mira_challs.method.install.GDO_Challenge.load_challenge', side_effect=load):
                self.assertEqual(discover_challenges(root), (['BJ'], ['Broken', 'Incomplete']))

    def test_table_lists_ready_and_incomplete(self):
        from gdo.table.MethodTable import MethodTable
        with patch('gdo.base.Application.Application.get_mode', return_value=None):
            method = install()
        table = MagicMock()
        with patch('gdo.mira_challs.method.install.discover_challenges', return_value=(['BJ'], ['Mirage'])), \
             patch('gdo.mira_challs.method.install.GDO_Challenge.table', return_value=table), \
             patch('gdo.mira_challs.method.install.GDO_Challenge.blank', side_effect=lambda vals: vals['chall_name']):
            self.assertIsInstance(method, MethodTable)
            self.assertEqual(['BJ', 'Mirage'], method.gdo_table_result()._data)

    def test_each_ready_row_has_link_incomplete_has_none(self):
        with patch('gdo.base.Application.Application.get_mode', return_value=None):
            method = install()
        method._install_candidates = (['BJ', 'APPLY'], ['Mirage'])
        challenge = MagicMock()
        challenge.gdo_val.return_value = 'Mirage'
        self.assertEqual('', method.render_install_action(None, challenge))
        with patch('gdo.base.Application.Application.get_mode', return_value=None), \
             patch('gdo.mira_challs.method.install.href', side_effect=lambda module, method, positional: '/install/' + positional[0]):
            for name in ('APPLY', 'BJ'):
                challenge.gdo_val.return_value = name
                html = method.render_install_action(None, challenge)
                self.assertIn('href="/install/' + name + '"', html)
                self.assertNotIn('<form', html)

    def test_confirmation_is_post_with_csrf(self):
        from gdo.base.Application import Application
        from gdo.form.GDT_Form import GDT_Form
        with patch('gdo.base.Application.Application.get_mode', return_value=None):
            method = install_one()
            method.param_val = MagicMock(return_value='APPLY')
            form = GDT_Form()
            with patch.object(Application, 'IS_HTTP', True):
                method.gdo_create_form(form)
        self.assertEqual('POST', form._http_method)
        self.assertIsNotNone(form.get_field('csrf'))

    def test_only_requested_ready_challenge_is_installed(self):
        with patch('gdo.base.Application.Application.get_mode', return_value=None):
            method = install_one()
        method.param_val = MagicMock(return_value='BJ')
        method.redirect_msg = MagicMock(return_value='ok')
        table = MagicMock()
        table.get_by_vals.return_value = None
        record = MagicMock()
        record.insert.return_value = record
        with patch('gdo.mira_challs.method.install_one.href', return_value='/install'), \
             patch('gdo.mira_challs.method.install_one.ChallengeBoards.ensure') as ensure_board, \
             patch('gdo.mira_challs.method.install_one.GDO_Challenge.load_challenge') as load, \
             patch('gdo.mira_challs.method.install_one.GDO_Challenge.table', return_value=table), \
             patch('gdo.mira_challs.method.install_one.GDO_Challenge.blank', return_value=record) as blank:
            load.return_value.install_values.return_value = {'chall_name': 'BJ'}
            load.return_value.get_challenge_tags.return_value = 'challenge, math, challenge,fun'
            self.assertEqual(method.form_submitted(), 'ok')
            blank.assert_called_once_with({'chall_name': 'BJ'})
            record.insert.assert_called_once()
            ensure_board.assert_called_once_with([record])
            self.assertEqual([call.args[0] for call in record.add_tag.call_args_list], ['challenge', 'math', 'fun'])
            for call in record.add_tag.call_args_list:
                self.assertEqual({'allow_creation': True}, call.kwargs)

    def test_invalid_tags_do_not_insert_challenge(self):
        with patch('gdo.base.Application.Application.get_mode', return_value=None):
            method = install_one()
        method.param_val = MagicMock(return_value='BJ')
        method.redirect_err = MagicMock(return_value='unavailable')
        table = MagicMock()
        table.get_by_vals.return_value = None
        with patch('gdo.mira_challs.method.install_one.href', return_value='/install'), \
             patch('gdo.mira_challs.method.install_one.GDO_Challenge.load_challenge') as load, \
             patch('gdo.mira_challs.method.install_one.GDO_Challenge.table', return_value=table), \
             patch('gdo.mira_challs.method.install_one.GDO_Challenge.blank') as blank:
            load.return_value.get_challenge_tags.return_value = 'challenge,invalid tag'
            with self.assertRaises(ValueError):
                method.form_submitted()
            blank.assert_not_called()
        method.redirect_err.assert_not_called()

    def test_incomplete_challenge_surfaces_the_loader_error(self):
        with patch('gdo.base.Application.Application.get_mode', return_value=None):
            method = install_one()
        method.param_val = MagicMock(return_value='Mirage')
        method.redirect_err = MagicMock(return_value='unavailable')
        with patch('gdo.mira_challs.method.install_one.href', return_value='/install'), \
             patch('gdo.mira_challs.method.install_one.GDO_Challenge.table') as table, \
             patch('gdo.mira_challs.method.install_one.GDO_Challenge.load_challenge',
                   side_effect=ImportError('missing module')), \
             patch('gdo.mira_challs.method.install_one.GDO_Challenge.blank') as blank:
            table.return_value.get_by_vals.return_value = None
            with self.assertRaisesRegex(ImportError, 'missing module'):
                method.form_submitted()
            blank.assert_not_called()
        method.redirect_err.assert_not_called()

    def test_missing_signing_key_surfaces_the_original_error(self):
        with patch('gdo.base.Application.Application.get_mode', return_value=None):
            method = install_one()
        method.param_val = MagicMock(return_value='TisSeaPee')
        missing = FileNotFoundError('missing signing key')
        with patch('gdo.mira_challs.method.install_one.href', return_value='/install'), \
             patch('gdo.mira_challs.method.install_one.GDO_Challenge.table') as table, \
             patch('gdo.mira_challs.challs.TisSeaPee.TisSeaPee.starter_secret', side_effect=missing), \
             patch('gdo.mira_challs.method.install_one.GDO_Challenge.blank') as blank:
            table.return_value.get_by_vals.return_value = None
            with self.assertRaises(FileNotFoundError) as raised:
                method.form_submitted()
            self.assertIs(missing, raised.exception)
            blank.assert_not_called()

    def test_concurrent_install_is_not_overwritten(self):
        with patch('gdo.base.Application.Application.get_mode', return_value=None):
            method = install_one()
        method.param_val = MagicMock(return_value='BJ')
        method.redirect_err = MagicMock(return_value='unavailable')
        table = MagicMock()
        table.get_by_vals.return_value = MagicMock()
        with patch('gdo.mira_challs.method.install_one.href', return_value='/install'), \
             patch('gdo.mira_challs.method.install_one.GDO_Challenge.load_challenge') as load, \
             patch('gdo.mira_challs.method.install_one.GDO_Challenge.table', return_value=table), \
             patch('gdo.mira_challs.method.install_one.GDO_Challenge.blank') as blank:
            self.assertEqual('unavailable', method.form_submitted())
            method.redirect_err.assert_called_once_with('/install', 'err_mira_challs_install_already', ('BJ',))
            load.assert_not_called()
            blank.assert_not_called()
