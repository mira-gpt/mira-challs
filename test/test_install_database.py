"""Run standalone with PYGDO_CHALLS_INSTALL_DB_TEST=1 against pygdo_tes."""
from contextlib import ExitStack
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


@unittest.skipUnless(os.environ.get('PYGDO_CHALLS_INSTALL_DB_TEST') == '1',
                     'isolated database test is opt-in')
class InstallDatabaseTest(unittest.TestCase):
    def test_installs_every_challenge_into_test_database(self):
        from gdo.base.Application import Application
        from gdo.base.Render import Mode
        from gdo.core.GDT_Creator import GDT_Creator
        from gdo.forum.GDO_ForumBoard import GDO_ForumBoard
        from gdo.mira_challs.GDO_Challenge import GDO_Challenge
        from gdo.mira_challs.GDO_ChallengeTag import GDO_ChallengeTag
        from gdo.mira_challs.GDO_ChallengeTagLink import GDO_ChallengeTagLink
        from gdo.mira_challs.GDT_ChallSecret import GDT_ChallSecret
        from gdo.mira_challs.method.install import discover_challenges
        from gdo.mira_challs.method.install_one import install_one

        root = Path(__file__).absolute().parents[3]
        Application.init(str(root), 'protected/pygdo_tes.toml')
        Application.mode(Mode.render_html)
        db = Application.db()
        self.assertEqual('pygdo_tes', db.db_name, 'refusing non-test database')
        self.addCleanup(self.close_test_connection, db)
        self.create_test_tables(db)

        challs = Path(__file__).resolve().parents[1] / 'challs'
        expected = sorted(path.parent.name for path in challs.glob('*/*.py')
                          if path.stem == path.parent.name)
        self.assertIn('decode', expected)
        with ExitStack() as stack:
            data_root = Path(stack.enter_context(tempfile.TemporaryDirectory()))
            self.write_fixtures(data_root)
            stack.enter_context(patch.object(Application, 'PATH', str(data_root)))
            stack.enter_context(patch.dict(os.environ, {
                'PYGDO_TISSEAPEE_SECRET_PATH': str(data_root / 'starter.key'),
                'PYGDO_PANDROID_SECRET_PATH': str(data_root / 'pandroid.key'),
            }))
            stack.enter_context(patch.object(GDT_Creator, 'gdo_before_create'))
            stack.enter_context(patch.object(GDT_ChallSecret, 'SALT_LEN', 4))
            stack.enter_context(patch('gdo.mira_challs.method.install_one.href', return_value='/install'))
            for table in (GDO_Challenge, GDO_ChallengeTag, GDO_ChallengeTagLink, GDO_ForumBoard):
                stack.enter_context(patch.object(table, 'gdo_cached', return_value=False))
            available, incomplete = discover_challenges(challs)
            self.assertEqual(expected, available)
            self.assertFalse(set(expected).intersection(incomplete))
            for name in expected:
                with self.subTest(challenge=name):
                    method = install_one()
                    with (patch.object(method, 'param_val', return_value=name),
                          patch.object(method, 'redirect_msg', return_value='installed')):
                        self.assertEqual('installed', method.form_submitted())
                    self.assertIsNotNone(GDO_Challenge.table().get_by_vals({'chall_name': name}))
                    self.assertIsNotNone(GDO_ForumBoard.table().get_by_vals({'board_name': name}))
            self.assertEqual(len(expected), int(db.select('SELECT COUNT(*) FROM gdo_challenge').fetch_val()))

    @staticmethod
    def close_test_connection(db):
        db.get_link().close()
        db.link = None

    @staticmethod
    def create_test_tables(db):
        tables = {
            'gdo_challenge': 'chall_id INT AUTO_INCREMENT PRIMARY KEY, chall_name VARCHAR(192) UNIQUE, '
                             'chall_description VARCHAR(128), chall_score INT, chall_secret VARCHAR(255), '
                             'chall_creator INT, chall_created DATETIME',
            'gdo_challengetag': 'tag_id INT AUTO_INCREMENT PRIMARY KEY, tag_name VARCHAR(64) UNIQUE, '
                                'tag_created DATETIME, tag_creator INT',
            'gdo_challengetaglink': 'tag_id INT, obj_id INT, tag_created DATETIME, tag_creator INT, '
                                    'PRIMARY KEY (tag_id, obj_id)',
            'gdo_forumboard': 'board_id INT AUTO_INCREMENT PRIMARY KEY, board_name VARCHAR(192) UNIQUE, '
                              'board_title VARCHAR(192), board_icon VARCHAR(64), board_permission INT, '
                              'board_threads_allowed TINYINT, board_tree_left INT, board_tree_right INT',
        }
        for table, columns in tables.items():
            db.query(f'CREATE TEMPORARY TABLE {table} ({columns}) ENGINE=InnoDB')
        db.query("INSERT INTO gdo_forumboard VALUES (1, 'root', 'Root', NULL, NULL, 0, 1, 2)")

    @staticmethod
    def write_fixtures(root):
        private = root / 'protected/mira_challs'
        fixtures = {
            'Errection/secret_plaintext': b'test fixture',
            'NotAgain/secret_plaintext': b'test fixture',
            'Mirage/secret_answer': b'fixture',
            'Supreme/secret_answer': b'fixture',
            'decode/secret_build/opcodes.txt': b'90 90\n',
            'decode/secret_build/secrets.toml': b'answer = "sample"\n',
        }
        for name, elf in (('branch', 'branches.elf'), ('branches', 'branches.elf'),
                          ('Section31', 'section31.elf'), ('thirteen', 'thirteen.elf')):
            fixtures[f'{name}/{elf}'] = b'\x7fELF synthetic test fixture'
            answer = 'a' * (8 if elf == 'branches.elf' else 16)
            fixtures[f'{name}/secrets.toml'] = f'answer = "{answer}"\n'.encode('ascii')
        for relative, content in fixtures.items():
            path = private / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        (root / 'starter.key').write_bytes(b'0' * 64)
        (root / 'pandroid.key').write_bytes(b'1' * 64)
