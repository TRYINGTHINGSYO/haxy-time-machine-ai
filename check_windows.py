"""Exercise an extracted distribution using a synthetic, temporary Git history."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import tempfile
import zipfile


def check():
    bundle = Path(__file__).resolve().parent / 'dist' / 'Haxy.zip'
    assert hashlib.sha256(bundle.read_bytes()).hexdigest() == bundle.with_suffix('.zip.sha256').read_text().split()[0]
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        with zipfile.ZipFile(bundle) as archive:
            assert not any(name.endswith(('.sqlite', '.sqlite3', '.db', '.log', '.pem', '.key')) for name in archive.namelist())
            archive.extractall(root)
        repo = root / 'fixture with spaces'
        repo.mkdir()

        def git(*args):
            return subprocess.check_output(['git', '-C', str(repo), *args], text=True).strip()

        git('init', '-q')
        (repo / 'fruit.py').write_text('def kumquat():\n    return 42\n')
        git('add', 'fruit.py')
        git('-c', 'user.name=Fixture', '-c', 'user.email=test@localhost', 'commit', '-qm', 'Add kumquat')
        tip = git('rev-parse', 'HEAD')
        env = dict(os.environ, LOCALAPPDATA=str(root / 'private data'))

        def run(*args, text=''):
            return subprocess.run([str(root / 'Haxy/Haxy.exe'), *args], input=text,
                                  capture_output=True, encoding='utf-8', timeout=60,
                                  env=env, cwd=root, check=True).stdout

        assert 'History explorer initialized' in run('--check-gui')
        result = run(text=f'wizard\n{repo}\nfruit\n1\ny\ngit-ask kumquat\ncite 1\nquit\n')
        assert tip in result and 'fruit.py' in result and 'Error:' not in result
        rows = json.loads(run('--repo', 'fruit', 'git-search', 'kumquat'))
        evidence = next(row for row in rows if row['path'] == 'fruit.py')
        opened = json.loads(run('--repo', 'fruit', 'git-open', evidence['id']))
        assert tip in json.dumps(opened) and 'return 42' in json.dumps(opened)
        env['PATH'] = str(Path(os.environ['SystemRoot']) / 'System32')
        assert not json.loads(run('dependencies'))['Git']
    print('Portable import, persisted evidence and missing Git checks passed.')


if __name__ == '__main__':
    check()
