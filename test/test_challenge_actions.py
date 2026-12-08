import unittest
from unittest.mock import Mock, patch

from gdo.base.Application import Application
from gdo.base.Render import Mode
from gdo.mira_challs.method.challenges import challenges
from gdo.ui.WithIcon import WithIcon


class ChallengeActionButtonsTest(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(Application, 'get_mode', return_value=Mode.render_html))
        self.method = challenges()

    def test_owner_gets_one_compact_column_at_the_far_left(self):
        col = Mock()
        col.copy_as.return_value = col
        col.shrink.return_value = col
        col.label.return_value = col
        table = Mock()
        table.columns.return_value = dict.fromkeys((
            'chall_score', 'chall_name', 'chall_solvercount', 'chall_created',
            'chall_last_solver', 'chall_last_solved',
        ), col)
        user = self.method._env_user = Mock()
        with patch.object(challenges, 'gdo_table', return_value=table):
            user.has_permission.return_value = True
            action, *rest = self.method.gdo_table_headers()
            self.assertEqual('challenge_actions', action.get_name())
            self.assertTrue(action.is_shrink())
            self.assertFalse(action.is_filterable())
            self.assertFalse(action.is_orderable())
            user.has_permission.return_value = False
            self.assertEqual(rest, self.method.gdo_table_headers())
            user.has_permission.return_value = True
            user.is_authenticated.return_value = False
            self.assertEqual(rest, self.method.gdo_table_headers())

    def test_buttons_keep_routes_and_accessible_labels_without_visible_text(self):
        challenge = Mock()
        challenge.gdo_val.return_value = 'Example'
        labels = {'mira_challs_edit_action': 'Edit', 'mira_challs_reinstall_action': 'Re-install'}
        with (patch('gdo.mira_challs.method.challenges.t', side_effect=labels.__getitem__),
              patch.object(WithIcon, 'display_icon', side_effect=lambda name, *_: f'<i>{name}</i>')):
            result = self.method.render_challenge_actions(None, challenge)

        self.assertIn('href="/mira_challs.edit.Example.html', result)
        self.assertIn('href="/mira_challs.reinstall_one.Example.html', result)
        self.assertIn('title="Edit" aria-label="Edit"><i>edit</i></a>', result)
        self.assertIn('title="Re-install" aria-label="Re-install"><i>download</i></a>', result)
