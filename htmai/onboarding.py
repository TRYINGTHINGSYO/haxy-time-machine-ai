"""Local-only startup checks and interactive history import."""
from pathlib import Path
import re
import shutil
import sqlite3

from .git_intelligence import resolve, run


def dependencies():
    with sqlite3.connect(':memory:') as db:
        try:
            db.execute('CREATE VIRTUAL TABLE probe USING fts5(content)')
            fts = True
        except sqlite3.Error:
            fts = False
    return {'SQLite FTS5': fts, 'Git': bool(shutil.which('git')),
            'Ollama CLI (optional)': bool(shutil.which('ollama'))}


def guided_import(index, read=input, show=print):
    checks = dependencies()
    if not checks['SQLite FTS5'] or not checks['Git']:
        raise ValueError('History import requires Git on PATH and SQLite FTS5. Run dependencies.')
    raw = read('Trusted local working tree (Enter cancels): ').strip().strip('"')
    if not raw:
        return None
    if raw.startswith(('\\\\', '//')) or '://' in raw:
        raise ValueError('Use a local directory.')
    root = Path(raw).expanduser().resolve()
    if not root.is_dir() or not (root / '.git').exists():
        raise ValueError('Select the root of an existing Git working tree.')
    if run(root, 'rev-parse', '--is-inside-work-tree').strip() != b'true':
        raise ValueError('Expected a Git working tree.')
    tip = resolve(root, 'HEAD')
    default = re.sub('[^A-Za-z0-9_.-]', '-', root.name)[:80] or 'project'
    name = read(f'Local project name [{default}]: ').strip() or default
    if not re.fullmatch('[A-Za-z0-9_.-]{1,80}', name) or name in ('.', '..', 'haxy'):
        raise ValueError('Choose a unique project name. The demo uses haxy.')
    limit = int(read('Maximum commits [200]: ').strip() or '200')
    if not 1 <= limit <= 100000:
        raise ValueError('Commit limit must be 1..100000.')
    show(f'{root} at {tip}\nUp to {limit} commits. Local storage includes code and commit metadata.')
    if read('Index locally as ' + name + '? [y/N] ').strip().lower() not in ('y', 'yes'):
        return None
    result = index.index(name, str(root), tip, limit)
    show(f"Indexed {result['commits']} commits. Try git-search followed by a term from your code.")
    return name
