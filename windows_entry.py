"""Offline by default. All data is outside the application bundle."""
import sys
from htmai.app import main

if __name__ == '__main__':
    if sys.argv[1:] == ['--gui']:
        from htmai.explorer import main as explore
        explore()
        sys.exit(0)
    if len(sys.argv) == 1:
        sys.argv.extend(['--mode', 'deterministic', 'dashboard'])
    main()
