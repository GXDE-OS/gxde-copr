#!/usr/bin/env python3
"""Generate the RPM file list for flakewm."""
from pathlib import Path
import sys


def main():
    root = Path(sys.argv[1])
    libdir = sys.argv[2]
    groups = {'runtime': [], 'devel': []}
    for file in sorted(root.rglob('*')):
        path = '/' + file.relative_to(root).as_posix()
        # Skip debuginfo sources — handled by rpm automatically.
        if path.startswith('/usr/src/debug/'):
            continue
        if any(char in path for char in ('"', '\n', '%')):
            raise ValueError(f'Unsupported RPM path: {path!r}')
        if file.is_dir() and not file.is_symlink():
            # Skip common auto-created dirs.
            if path in ('/etc', '/etc/flakewm', '/usr', '/usr/bin', '/usr/lib',
                        '/usr/lib64', '/usr/share', '/usr/share/flakewm',
                        '/usr/share/flakewm/multitask', '/usr/share/doc',
                        '/usr/share/doc/flakewm', '/usr/share/glib-2.0',
                        '/usr/share/glib-2.0/schemas', '/usr/share/licenses',
                        '/usr/share/licenses/flakewm', '/usr/share/locale',
                        '/usr/share/wayland-sessions', '/usr/include',
                        '/usr/include/flakewm', '/usr/lib/udev',
                        '/usr/lib/udev/rules.d', '/usr/lib64/pkgconfig'):
                continue
            manifest = f'%dir "{path}"'
        else:
            manifest = f'"{path}"'
            if path.startswith('/etc/'):
                manifest = '%config(noreplace) ' + manifest
        devel = (path.startswith(('/usr/include/', f'{libdir}/pkgconfig/'))
                 or (file.is_symlink() and path.endswith('.so')
                     and path.rsplit('/', 1)[0] == libdir))
        groups['devel' if devel else 'runtime'].append(manifest)
    for name, files in groups.items():
        if not files:
            raise ValueError(f'Empty RPM package: {name}')
        Path(f'{name}.files').write_text('\n'.join(files) + '\n')


if __name__ == '__main__':
    main()
