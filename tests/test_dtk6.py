import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from test_dtk5 import load, sources as dtk5

sources = load('dtk6', 'scripts/dtk6-sources.py').sources
split = load('split6', 'packages/gxde-dtk6/split-files.py')


class DTK6(unittest.TestCase):
    def test_non_core_update_keeps_core_version(self):
        old = json.loads((sources.PACKAGE / 'upstream-lock.json').read_text())
        refs = [f'{old["components"][name]["commit"]} refs/tags/{old["components"][name]["tag"]}' for name in sources.MODULES]
        old['components']['dtk6log']['tag'] = '0.0.5'
        refs[0] = 'a refs/tags/0.0.6-1'
        with patch.object(sources.subprocess, 'check_output', side_effect=refs), patch.object(sources, 'download', return_value='digest'):
            result = sources.resolve(old, Path('unused'))
        self.assertEqual(result['version'], old['version'])
        self.assertEqual(result['release'], old['release'] + 1)
        self.assertEqual(dtk5.CORE_MODULE, 'dtk5core')

    def test_prepare_does_not_require_dtk5common(self):
        lock = json.loads((sources.PACKAGE / 'upstream-lock.json').read_text())
        with tempfile.TemporaryDirectory() as tmp, patch.object(sources, 'download'):
            sources.prepare(lock, Path(tmp))
            spec = (Path(tmp) / 'SPECS/gxde-dtk6.spec').read_text()
            self.assertNotIn('@VERSION@', spec)
            self.assertIn('Patch0:         0001-dtk6declarative-qt612-dpr.patch', spec)
            self.assertIn('%patch -P 0 -p1', spec)
            self.assertIn('Name:           gxde-dtk6', spec)

    def test_dtk6gui_builds_with_treeland(self):
        build = (sources.PACKAGE / 'build.sh').read_text()
        self.assertNotIn('-DDTK_DISABLE_TREELAND=ON', build)
        self.assertIn('export CMAKE_PREFIX_PATH="$stage/usr', build)
        self.assertIn('DEEPIN_WAYLAND_TEST_COMPILE_RESULT:INTERNAL=TRUE', build)
        self.assertEqual(sources.OWNERS, {'treeland-protocols': 'linuxdeepin'})
        lock = json.loads((sources.PACKAGE / 'upstream-lock.json').read_text())
        infra = json.loads((sources.ROOT / 'packages/gxde-infra/upstream-lock.json').read_text())
        self.assertEqual(lock['components']['treeland-protocols'],
                         infra['components']['treeland-protocols'])
        with tempfile.TemporaryDirectory() as tmp, patch.object(sources, 'download'):
            sources.prepare(lock, Path(tmp))
            spec = (Path(tmp) / 'SPECS/gxde-dtk6.spec').read_text()
        self.assertIn('linuxdeepin/treeland-protocols/tar.gz/', spec)
        self.assertIn('mv treeland-protocols-%{commit7} treeland-protocols', spec)
        self.assertIn('BuildRequires:  gxde-dtk5-devel >= 6.7.43-4', spec)
        self.assertIn('Requires:       gxde-dtk5 >= 6.7.43-4', spec)

    def test_qml_plugin_stays_in_runtime(self):
        self.assertEqual(split.category('/usr/lib64/qt6/qml/org/deepin/dtk/libdtkdeclarativeplugin.so', '/usr/lib64'), 'runtime')
        self.assertEqual(split.category('/usr/lib64/qt6/plugins/platforms/libqdxcb.so', '/usr/lib64'), 'runtime')
        self.assertEqual(split.category('/usr/lib64/libdtk6widget.so', '/usr/lib64'), 'devel')
        self.assertEqual(split.category('/usr/lib64/libdtk6widget.so.6', '/usr/lib64'), 'runtime')
