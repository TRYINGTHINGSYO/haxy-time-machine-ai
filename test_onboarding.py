from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from htmai.onboarding import dependencies, guided_import
from htmai.app import default_data, open_app
from htmai.git_intelligence import GitIndex


class WizardTests(unittest.TestCase):
    def test_local_import(self):
        with TemporaryDirectory() as temp:
            root = Path(temp) / 'demo repo'
            subprocess.run(['git','init','-q',str(root)], check=True)
            (root / 'example.txt').write_text('first')
            subprocess.run(['git','add','example.txt'], cwd=root, check=True)
            subprocess.run(['git','-c','user.name=Example','-c','user.email=example@localhost',
                            'commit','-qm','First revision'], cwd=root, check=True)
            store = open_app(Path(temp))
            try:
                index = GitIndex(store)
                def ask(confirm):
                    answers = iter([str(root), '', '1', confirm])
                    return guided_import(index, lambda _: next(answers), lambda _: None)
                self.assertIsNone(ask(''))
                self.assertEqual(store.db.execute('SELECT count(*) FROM git_repos').fetchone()[0], 0)
                self.assertEqual(ask('y'), 'demo-repo')
                tip = subprocess.check_output(['git','rev-parse','HEAD'], cwd=root, text=True).strip()
                self.assertEqual(index.registered('demo-repo')['tip'], tip)
            finally:
                store.close()

    def test_no_network_path(self):
        for value in ['https://example.invalid', r'\\server\share']:
            with self.assertRaisesRegex(ValueError, 'local directory'):
                guided_import(Mock(), lambda _: value)

    @patch('htmai.onboarding.shutil.which', return_value=None)
    def test_no_git(self, _):
        self.assertFalse(dependencies()['Git'])
        with self.assertRaisesRegex(ValueError, 'Git on PATH'):
            guided_import(Mock())

    @patch('sys.frozen', True, create=True)
    @patch.dict('os.environ', LOCALAPPDATA='AppData')
    def test_portable_storage(self):
        self.assertEqual(default_data(), Path('AppData/HaxyTimeMachineAI'))
