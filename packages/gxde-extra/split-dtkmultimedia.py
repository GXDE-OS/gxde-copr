#!/usr/bin/env python3
"""Partition multimedia's standard runtime and SDK lists by DTK module."""
import subprocess
import sys
from pathlib import Path


def main():
    root, libdir, splitter = sys.argv[1:]
    subprocess.run([sys.executable, splitter, root, libdir], check=True)
    groups = {(name, kind): [] for name in ('dtkmultimedia', 'dtkocr', 'dtktablerecognizer')
              for kind in ('runtime', 'devel')}
    for kind in ('runtime', 'devel'):
        for line in Path(f'{kind}.files').read_text().splitlines(keepends=True):
            owner = 'dtkmultimedia'
            if 'dtk6ocr' in line:
                owner = 'dtkocr'
            if 'dtk6tablerecognizer' in line:
                owner = 'dtktablerecognizer'
            target_kind = 'devel' if '/mkspecs' in line else kind
            groups[owner, target_kind].append(line)
    for (owner, kind), paths in groups.items():
        if not paths:
            raise ValueError(f'{owner} has no {kind} files')
        prefix = '' if owner == 'dtkmultimedia' else f'{owner}-'
        Path(f'{prefix}{kind}.files').write_text(''.join(paths))


if __name__ == '__main__':
    main()
