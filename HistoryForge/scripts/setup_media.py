"""Compatibility entry point for the single shared Windows dependency installer."""
from pathlib import Path
import subprocess
import sys


def main():
    setup = Path(__file__).resolve().parents[2] / 'Setup.ps1'
    if sys.platform != 'win32' or not setup.is_file():
        raise SystemExit('Use Setup.cmd from the complete ContentFactory Windows checkout.')
    return subprocess.call(['powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass',
                            '-File', str(setup), *sys.argv[1:]])


if __name__ == '__main__':
    raise SystemExit(main())
