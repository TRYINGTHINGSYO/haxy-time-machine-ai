# Portable Windows preview

Extract the whole Haxy.zip folder. Open Haxy.exe. Keep _internal beside it.
Python is bundled. The default dashboard uses deterministic answers. No model download or account is required.
The demo is fictional. Type dependencies to check local tools. Git for Windows on PATH is required to import a checkout.
Ollama is optional. No installation, model lookup or network request is performed by the dependency check.

Type wizard, select a trusted local working tree by entering its full directory path, choose a name and commit count,
review the exact commit, then confirm. Try git-search followed by a term and git-ask followed by a question.
Use cite 1 after a sourced answer to inspect the first result. Reopen with use NAME.
Code and author history are stored under %LOCALAPPDATA%\HaxyTimeMachineAI. Keep this directory private.
Use a local drive and existing complete checkout for offline work. Avoid sync, which is an explicit network feature.

Build on Windows x64 in a clean checkout with Python 3.14 and PyInstaller 6.22.3.
Run python -m unittest discover -v and python build_windows.py. Compare Get-FileHash dist\Haxy.zip
with dist\Haxy.zip.sha256 before transferring the folder. The preview is unsigned.

## History explorer

Run Explore.cmd for a local graphical search window, or Haxy.exe for the terminal.
Select Import folder, choose a trusted checkout and review the exact commit before importing.
Type a search term, press Enter and select a result to see its snapshot, line range and original diff.
Reimport with the same project name to update the index. Keep your old folder and back up
the local data directory before upgrading. Close the dashboard before rolling back to the old folder.
If import fails, report the error category and Git version. Never attach the index or private diffs.

For a noninteractive launch check, run Haxy.exe --check-gui. It initializes Tk in a
temporary data directory, checks the initial panel and closes. To verify a fresh
package on the build machine run python check_windows.py after building.
