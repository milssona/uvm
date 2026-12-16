"""Запуск: python -m uvm -i program.uvm -o program.bin [--test]"""

import sys

from uvm.assembler_cli import main

if __name__ == "__main__":
    sys.exit(main())
