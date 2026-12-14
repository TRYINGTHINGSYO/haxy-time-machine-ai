"""Offline by default. All data is outside the application bundle."""
import sys
from htmai.app import main

if __name__ == '__main__':
    if sys.argv[1:] == ['--check-gui']:
        import tempfile
        from pathlib import Path
        from htmai.explorer import Explorer, tk
        with tempfile.TemporaryDirectory() as folder:
            root = tk.Tk()
            app = Explorer(root, Path(folder))
            try:
                import time
                deadline = time.monotonic() + 5
                while not app.code.winfo_ismapped() and time.monotonic() < deadline:
                    root.update()
                    time.sleep(0.025)
                root.update()
                if not app.code.winfo_ismapped() or 'Find a change' not in app.code.get('1.0', 'end'):
                    raise RuntimeError(f'Explorer startup check failed (state={root.state()}, mapped={app.code.winfo_ismapped()})')
                print('History explorer initialized')
            finally:
                app.close()
        sys.exit(0)
    if sys.argv[1:] == ['--gui']:
        from htmai.explorer import main as explore
        explore()
        sys.exit(0)
    if len(sys.argv) == 1:
        sys.argv.extend(['--mode', 'deterministic', 'dashboard'])
    main()
