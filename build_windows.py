"""Build a Windows console folder and a portable ZIP from public inputs only."""
from pathlib import Path
import hashlib
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def build():
    if sys.platform != 'win32' or sys.maxsize < 2**32:
        raise SystemExit('Use 64-bit Windows Python.')
    output = ROOT / 'dist' / 'Haxy'
    if output.exists() or output.with_suffix('.zip').exists():
        raise SystemExit('Use a clean build directory.')
    files = ['config.json', 'events.json', 'git-benchmarks.json']
    subprocess.run([sys.executable, '-m', 'PyInstaller', '--onedir', '--console',
                    '--name', 'Haxy', '--specpath', str(ROOT / 'build'),
                    *[f'--add-data={ROOT / name}:.' for name in files],
                    str(ROOT / 'windows_entry.py')], cwd=ROOT, check=True)
    (output / 'Explore.cmd').write_text('@echo off\n"%~dp0Haxy.exe" --gui\n', encoding='ascii')
    for name in ['LICENSE', 'XITUI_LICENSE.txt', 'THIRD_PARTY_NOTICES.md', 'README.md', 'CHANGELOG.md',
                 'GIT_INTELLIGENCE.md', 'WINDOWS.md']:
        shutil.copy2(ROOT / name, output)
    shutil.copy2(Path(sys.base_prefix) / 'LICENSE.txt', output / 'PYTHON-LICENSE.txt')
    shutil.copy2(Path(sys.base_prefix) / 'tcl/tk8.6/license.terms', output / 'TK-LICENSE.txt')
    (output / 'docs').mkdir()
    for name in ['Explorer.md', 'welcome.png', 'explorer.png']:
        shutil.copy2(ROOT / 'docs' / name, output / 'docs')
    archive = Path(shutil.make_archive(str(output), 'zip', output.parent, output.name))
    archive.with_suffix('.zip.sha256').write_text(
        hashlib.sha256(archive.read_bytes()).hexdigest() + '  Haxy.zip\n', encoding='ascii')


if __name__ == '__main__':
    build()
