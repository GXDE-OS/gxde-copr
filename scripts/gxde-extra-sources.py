#!/usr/bin/env python3
"""Pin optional GXDE applications to release tags and make SRPM trees."""
import argparse
import concurrent.futures
import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / 'packages/gxde-extra'
MANIFEST = json.loads((PACKAGE / 'manifest.json').read_text())

QT6_WIDGET = {'gxde-boot-maker', 'gxde-calendar', 'gxde-dict',
              'gxde-dlna-caster', 'gxde-editor', 'gxde-filetransfer',
              'gxde-font-manager', 'gxde-image-viewer', 'gxde-music',
              'gxde-ocr', 'gxde-picker', 'gxde-system-assistant',
              'gxde-voice-recorder'}

EXTRA_BUILDREQS = {
    'dde-clipboard': ['qt6-qtbase-private-devel gio-qt6-devel',
                      'gxde-bernese-devel layer-shell-qt-devel',
                      'extra-cmake-modules kf6-kwayland-devel',
                      'cups-devel systemd-devel vulkan-headers wayland-devel'],
    'gxde-boot-maker': ['qt6-qtmultimedia-devel qt6-qtscxml-devel',
                        'pkgconfig(xext) xcb-util-devel startup-notification-devel'],
    'gxde-calendar': ['libical-devel'],
    'gxde-calculator': ['pkgconfig(mpfr) pkgconfig(gmp)'],
    'gxde-camera': ['pkgconfig(libavformat) pkgconfig(libavcodec) pkgconfig(libavutil)',
                    'pkgconfig(libswscale) pkgconfig(libswresample)',
                    'libva-devel systemd-devel',
                    'qt6-qtmultimedia-devel pkgconfig(gstreamer-1.0)',
                    'pkgconfig(gstreamer-app-1.0)',
                    'libimagevisualresult6-devel ffmpegthumbnailer-devel',
                    'portaudio-devel libusb1-devel libv4l-devel libpciaccess-devel'],
    'gxde-clone': ['qt5-qtbase-private-devel perl-interpreter',
                   'perl-XML-LibXML perl-Config-Tiny'],
    'gxde-dict': ['qt6-qtmultimedia-devel pkgconfig(x11) pkgconfig(xext) pkgconfig(xtst)'],
    'gxde-dlna-caster': ['qt6-qtwebsockets-devel pkgconfig(libpipewire-0.3)',
                         'pkgconfig(libavformat)'],
    'gxde-editor': ['qt6-qtbase-private-devel qt6-qtwebengine-devel qt6-qtwebchannel-devel',
                    'kf6-kcodecs-devel kf6-syntax-highlighting-devel',
                    'polkit-qt6-1-devel pkgconfig(xcb) xcb-util-devel'],
    'gxde-font-manager': ['pkgconfig(fontconfig) pkgconfig(freetype2)'],
    'gxde-image-viewer': ['qt6-qtmultimedia-devel qt6-qtscxml-devel',
                          'libexif-devel glib2-devel pkgconfig(x11)',
                          'pkgconfig(xext) freeimage-devel LibRaw-devel'],
    'gxde-log-viewer': ['boost-devel rapidjson-devel libzip-devel',
                        'xerces-c-devel polkit-qt6-1-devel systemd-devel',
                        'gsettings-qt6-devel gio-qt6-devel pkgconfig(zlib)'],
    'gxde-music': ['qt6-qtmultimedia-devel taglib-devel libcue-devel libicu-devel',
                   'pkgconfig(libavformat) pkgconfig(libavcodec) pkgconfig(libavutil)',
                   'pkgconfig(x11) pkgconfig(xext)'],
    'gxde-ocr': ['boost-devel eigen3-devel opencv-devel'],
    'gxde-picker': ['qt6-qtbase-private-devel',
                    'pkgconfig(x11) pkgconfig(xext) pkgconfig(xtst)',
                    'pkgconfig(egl) pkgconfig(wayland-client) pkgconfig(xcb)',
                    'xcb-util-devel'],
    'gxde-reader': ['cups-devel libgxps-devel cairo-devel glib2-devel djvulibre-devel',
                    'libjpeg-turbo-devel lcms2-devel openjpeg2-devel',
                    'libchardet-devel libarchive-devel libtiff-devel',
                    'libpng-devel gtest-devel qt6-qtwebengine-devel',
                    'pkgconfig(zlib) pkgconfig(freetype2)'],
    'gxde-roller': ['kf6-karchive-devel kf6-kcodecs-devel libarchive-devel',
                    'openssl-devel pkgconfig(zlib) libzip-devel minizip-devel',
                    'libsecret-devel poppler-cpp-devel gtest-devel'],
    'gxde-screen-recorder': ['qt6-qtmultimedia-devel qt6-qtbase-private-devel',
                             'qt6-qtwayland-devel pkgconfig(wayland-client)',
                             'opencv-devel pkgconfig(gstreamer-app-1.0)',
                             'pkgconfig(libavformat) pkgconfig(libavcodec)',
                             'pkgconfig(libavutil) pkgconfig(libswscale)',
                             'pkgconfig(libswresample) pkgconfig(libdrm)',
                             'ffmpegthumbnailer-devel libv4l-devel systemd-devel',
                             'portaudio-devel libusb1-devel libepoxy-devel',
                             'pkgconfig(x11) pkgconfig(xext) pkgconfig(xtst)',
                             'pkgconfig(xinerama)',
                             'pkgconfig(xcursor) pkgconfig(xfixes) pkgconfig(xrandr)',
                             'xcb-util-devel'],
    'gxde-system-assistant': ['qt6-qtcharts-devel libqtxdg-devel procps-ng-devel'],
    'gxde-system-monitor': ['polkit-qt6-1-devel libicu-devel libcap-devel',
                            'libpcap-devel libnl3-devel systemd-devel',
                            'pkgconfig(xcb) pkgconfig(xext)',
                            'xcb-util-wm-devel'],
    'gxde-voice-recorder': ['qt6-qtmultimedia-devel pkgconfig(libavformat)',
                            'pkgconfig(libavcodec) pkgconfig(libavutil)',
                            'pkgconfig(libavdevice)'],
    'spark-webapp-runtime': ['qt6-qtwebengine-devel'],
}

PACKAGE_PATCHES = {
    ('dtkmultimedia', '6.0.5-arch2'): ['dtkmultimedia-6.0.5-arch2-ncnn-extractor.patch',
                                    'dtkmultimedia-6.0.5-arch2-mpv-soname.patch'],
    ('gxde-ai-see', '1.1.0-beta2'): ['gxde-ai-see-1.1.0-beta2-packaged-memory.patch'],
    ('gxde-calculator', '6.6.2'): ['gxde-calculator-6.6.2-settings-header.patch'],
    ('gxde-music', '4.0.2'): ['gxde-music-4.0.2-add-missing-ui-theme-token.patch'],
    ('gxde-screen-recorder', '7.0.3-gxde4'): ['gxde-screen-recorder-7.0.3-gxde4-painter-path.patch'],
}

LICENSE_FILES = {
    'deepin-home': 'LICENSE LICENSES/',
    'deepin-liferaft': 'LICENSE',
    'fcitx5-theme-deepin': 'LICENSE',
    'gxde-deepin-gettext-tools': 'LICENSE LICENSES/',
    'gxde-mail': 'COPYING NOTICE LICENSES/',
    'gxde-ai-core': 'LICENSE NOTICE',
    'gxde-ai-see': 'LICENSE',
    'dtkmultimedia': 'LICENSES/',
    'libimageeditor': 'LICENSE.txt LICENSES/',
    'libimageeditor6': 'LICENSE.txt LICENSES/',
}

def load_script(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


core = load_script('gxde-core-sources')
sources = load_script('dtk5-sources')


def resolve_one(name, meta, previous):
    if meta.get('manual_assets'):
        if not previous or set(previous.get('assets', {})) != {'x86_64', 'aarch64'}:
            raise ValueError(f'{name}: pin the release and both published architecture assets first')
        print(f'{name}: preserving manually pinned release {previous["tag"]}', flush=True)
        return name, previous
    repo = meta['repo']
    refs = subprocess.check_output(
        ['git', 'ls-remote', '--tags', f'https://github.com/{repo}.git'],
        text=True, timeout=120)
    tag, commit = core.latest_tag(refs)
    if previous:
        if core.tag_key(tag) < core.tag_key(previous['tag']):
            raise ValueError(f'{name}: release tag rolled back')
        if tag == previous['tag'] and commit != previous['commit']:
            raise ValueError(f'{name}: released tag moved')
    url = f'https://codeload.github.com/{repo}/tar.gz/{commit}'
    filename = f'{meta["upstream"]}-{commit}.tar.gz'
    cache = ROOT / 'build/source-cache' / filename
    digest = sources.download(url, cache, previous['sha256'] if previous and commit == previous['commit'] else None)
    version = core.rpm_version(tag)
    release = (previous.get('release', 1) + 1 if previous and previous['commit'] != commit and
               previous['version'] == version else previous.get('release', 1) if previous and
               previous['commit'] == commit else 1)
    print(f'{name}: {tag} ({commit[:12]})', flush=True)
    return name, {'version': version, 'release': release, 'tag': tag,
                  'commit': commit, 'url': url, 'sha256': digest}


def update(selected):
    path = PACKAGE / 'upstream-lock.json'
    old = json.loads(path.read_text()) if path.exists() else {}
    result = dict(old)
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        futures = [pool.submit(resolve_one, name, MANIFEST[name], old.get(name)) for name in selected]
        for future in concurrent.futures.as_completed(futures):
            name, value = future.result()
            result[name] = value
    path.write_text(json.dumps(dict(sorted(result.items())), indent=2) + '\n')


def prepare_web_cache(source, destination):
    """Populate one lockfile-driven npm cache for both Fedora build architectures."""
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        work = Path(temp)
        with tarfile.open(source) as archive:
            for filename in ('package.json', 'package-lock.json'):
                member = next(item for item in archive.getmembers()
                              if item.name.endswith(f'/src/web_ui/{filename}'))
                (work / filename).write_bytes(archive.extractfile(member).read())
        cache = work / 'cache'
        for cpu in ('x64', 'arm64'):
            subprocess.run(['npm', 'ci', '--ignore-scripts', '--no-audit', '--no-fund',
                            '--os=linux', f'--cpu={cpu}', f'--cache={cache}'],
                           cwd=work, check=True, timeout=300)
        with tarfile.open(destination, 'w:gz') as archive:
            archive.add(cache / '_cacache', arcname='_cacache')


def prepare_one(name, lock):
    meta = MANIFEST[name]
    item = lock[name]
    commit = item['commit']
    if not re.fullmatch(r'[0-9a-f]{40}', commit):
        raise ValueError(f'{name}: invalid commit')
    output = ROOT / 'build' / f'{name}-rpmbuild'
    for directory in ('SOURCES', 'SPECS', 'BUILD', 'BUILDROOT', 'RPMS', 'SRPMS'):
        (output / directory).mkdir(parents=True, exist_ok=True)
    filename = f'{meta["upstream"]}-{commit}.tar.gz'
    source = output / 'SOURCES' / filename
    cache = ROOT / 'build/source-cache' / filename
    if cache.exists() and hashlib.sha256(cache.read_bytes()).hexdigest() == item['sha256']:
        shutil.copyfile(cache, source)
    sources.download(item['url'], source, item['sha256'])
    checks = [f'{item["sha256"]}  {filename}']
    extra_sources = []
    build_setup = ''
    build_args = ''
    if 'assets' in item:
        for index, arch in enumerate(('x86_64', 'aarch64'), start=10):
            asset = item['assets'][arch]
            asset_name = asset['url'].rsplit('/', 1)[-1]
            cached_asset = ROOT / 'build/source-cache' / asset_name
            sources.download(asset['url'], cached_asset, asset['sha256'])
            shutil.copyfile(cached_asset, output / 'SOURCES' / asset_name)
            checks.append(f'{asset["sha256"]}  {asset_name}')
            extra_sources.append(f'Source{index}:       {asset["url"]}')
        build_setup = ('%ifarch x86_64\nrelease_payload="%{SOURCE10}"\n'
                       '%else\nrelease_payload="%{SOURCE11}"\n%endif')
        build_args = ' "$release_payload"'
    if name == 'gxde-ai-see':
        npm_cache = output / 'SOURCES/ai-see-npm-cache.tar.gz'
        prepare_web_cache(source, npm_cache)
        checks.append(f'{hashlib.sha256(npm_cache.read_bytes()).hexdigest()}  {npm_cache.name}')
        extra_sources.append(f'Source12:       {npm_cache.name}')
        build_args += ' "%{SOURCE12}"'
    infra = json.loads((ROOT / 'packages/gxde-infra/upstream-lock.json').read_text())
    tool = infra['components']['deepin-gettext-tools']
    tool_archive = ROOT / 'build/source-cache' / f'deepin-gettext-tools-{tool["commit"]}.tar.gz'
    sources.download(tool['url'], tool_archive, tool['sha256'])
    with tarfile.open(tool_archive) as tar:
        for source_name, output_name in (('src/policy_ts_convert.py', 'deepin-policy-ts-convert'),
                                         ('src/desktop_ts_convert.pl', 'deepin-desktop-ts-convert')):
            member_name = f'deepin-gettext-tools-{tool["commit"]}/{source_name}'
            content = tar.extractfile(member_name).read()
            (output / 'SOURCES' / output_name).write_bytes(content)
            checks.append(f'{hashlib.sha256(content).hexdigest()}  {output_name}')
    sdk_package = name in ('dtkmultimedia', 'gio-qt6', 'gxde-font-manager',
                           'gxde-log-viewer', 'gxde-music', 'gxde-reader',
                           'libimageeditor', 'libimageeditor6', 'libimagevisualresult6')
    splitter = core.PACKAGE if sdk_package else PACKAGE
    shutil.copyfile(PACKAGE / 'build.sh', output / 'SOURCES/build.sh')
    shutil.copyfile(splitter / 'split-files.py', output / 'SOURCES/split-files.py')
    patches = PACKAGE_PATCHES.get((name, item['tag']), [])
    for patch in patches:
        patch_source = PACKAGE / patch
        shutil.copyfile(patch_source, output / 'SOURCES' / patch)
        checks.append(f'{hashlib.sha256(patch_source.read_bytes()).hexdigest()}  {patch}')
    (output / 'SOURCES/sources.sha256').write_text('\n'.join(checks) + '\n')
    (output / 'SOURCES/upstream-lock.json').write_text(json.dumps(item, indent=2) + '\n')
    spec = (PACKAGE / 'extra.spec.in').read_text()
    devel_package = ('\n%package devel\n'
                     'Summary:        Development files for %{name}\n'
                     'Requires:       %{name}%{?_isa} = %{version}-%{release}\n'
                     '\n%description devel\n'
                     'Headers, pkg-config metadata and linker files for %{name}.\n')
    component_packages = ''
    component_files = ''
    split_args = ' %{_libdir}' if sdk_package else ''
    if name == 'dtkmultimedia':
        component_packages, component_files = (PACKAGE / 'dtkmultimedia.spec.inc').read_text().split(
            '\n%files', maxsplit=1)
        component_files = '\n%files' + component_files
        shutil.copyfile(PACKAGE / 'split-dtkmultimedia.py',
                        output / 'SOURCES/split-dtkmultimedia.py')
    values = {'@NAME@': name, '@VERSION@': item['version'], '@RELEASE@': str(item['release']),
              '@TAG@': item['tag'], '@COMMIT@': commit, '@REPO@': meta['repo'],
              '@UPSTREAM@': meta['upstream'], '@SUMMARY@': meta['summary'],
              '@LICENSE@': meta['license'],
              '@SOURCE@': f'Source0:        {item["url"]}#/{filename}',
              '@EXTRA_SOURCES@': '\n'.join(extra_sources),
              '@BUILD_SETUP@': build_setup,
              '@BUILD_ARGS@': build_args,
              '@PATCHES@': '\n'.join(f'Patch{index}:         {patch}'
                                     for index, patch in enumerate(patches)),
              '@PREP_PATCHES@': ('pushd upstream\n' +
                                 '\n'.join(f'%patch -P {index} -p1'
                                           for index in range(len(patches))) +
                                 '\npopd' if patches else ''),
              '@BUILDREQS@': build_requires(name, meta),
              '@REQUIRES@': runtime_requires(name, meta),
              '@PROVIDES@': provides(name, meta),
              '@DEVEL_PACKAGE@': (devel_package if sdk_package else '') + component_packages,
              '@COMPONENT_SOURCE@': ('Source106:      split-dtkmultimedia.py'
                                     if name == 'dtkmultimedia' else ''),
              '@SPLIT_FILES@': (f'python3 %{{SOURCE106}} %{{buildroot}}{split_args} %{{SOURCE102}}'
                                if name == 'dtkmultimedia' else
                                f'python3 %{{SOURCE102}} %{{buildroot}}{split_args}'),
              '@DEVEL_FILES@': ('\n%files devel -f devel.files' if sdk_package else '')
                               + component_files,
              '@LICENSE_FILES@': ('%license ' + ' '.join(f'upstream/{path}' for path in
                                                       LICENSE_FILES[name].split())
                                  if name in LICENSE_FILES else ''),
              '@DEBUG@': ('%global debug_package %{nil}\n%global __brp_strip %{nil}'
                          if meta['build'] == 'release-payload' else
                          '%global debug_package %{nil}' if meta['build'] in ('copy', 'make') or
                          name == 'libimagevisualresult6' else ''),
              '@ARCH@': 'BuildArch:      noarch' if meta['build'] in ('copy', 'make') else
                       'ExclusiveArch:  x86_64 aarch64'}
    for key, value in values.items():
        spec = spec.replace(key, value)
    (output / 'SPECS' / f'{name}.spec').write_text(spec)


def prepare_meta():
    """Build a source tree for the installation-only aggregate package."""
    output = ROOT / 'build/gxde-extra-rpmbuild'
    for directory in ('SOURCES', 'SPECS', 'BUILD', 'BUILDROOT', 'RPMS', 'SRPMS'):
        (output / directory).mkdir(parents=True, exist_ok=True)
    applications = sorted(name for name, item in MANIFEST.items()
                          if item.get('include_in_meta', bool(item['aur'])))
    if not applications:
        raise ValueError('No optional applications in manifest')
    readme = ('This package installs every GXDE optional application in the\n'
              'charofstring/gxde-extra COPR project:\n\n' +
              '\n'.join(applications) + '\n')
    (output / 'SOURCES/README.meta').write_text(readme)
    spec = (PACKAGE / 'meta.spec.in').read_text().replace(
        '@REQUIRES@', '\n'.join(f'Requires:       {name}' for name in applications))
    (output / 'SPECS/gxde-extra.spec').write_text(spec)


def build_requires(name, meta):
    if name == 'gxde-deepin-gettext-tools':
        return 'BuildRequires:  make python3 perl-XML-LibXML perl-Config-Tiny'
    if name == 'gxde-ai-core':
        return 'BuildRequires:  python3 tar xz zstd'
    if name == 'gxde-ai-see':
        return ('BuildRequires:  gcc gcc-c++ cmake ninja-build python3 npm tar xz zstd\n'
                'BuildRequires:  pkgconf-pkg-config qt6-qtbase-private-devel qt6-qtwayland-devel\n'
                'BuildRequires:  qt6-qtdeclarative-devel qt6-qtwebengine-devel qt6-qtwebchannel-devel\n'
                'BuildRequires:  qt6-qtsvg-devel qt6-qttools-devel qt6-linguist\n'
                'BuildRequires:  gxde-dtk2-qt6-devel gxde-dtk6-devel gxde-bernese-devel\n'
                'BuildRequires:  layer-shell-qt-devel libicu-devel libxcb-devel wayland-devel')
    if meta['build'] == 'copy':
        return 'BuildRequires:  python3'
    if meta['build'] == 'make':
        reqs = ['make python3 qt6-qttools-devel qt6-linguist']
        if name == 'gxde-hardware-viewer':
            reqs.append('python3-pyqt6-base')
        return '\n'.join('BuildRequires:  ' + req for req in reqs)
    if name == 'gio-qt6':
        return ('BuildRequires:  gcc-c++ cmake ninja-build pkgconf-pkg-config\n'
                'BuildRequires:  qt5-qtbase-devel qt6-qtbase-devel glibmm2.4-devel')
    if name == 'libimagevisualresult6':
        return 'BuildRequires:  gcc-c++ cmake ninja-build'
    if name in ('libimageeditor', 'libimageeditor6'):
        qt = 'qt5' if name == 'libimageeditor' else 'qt6'
        dtk = ('gxde-dtk5-devel gxde-dtk5-widget-devel' if qt == 'qt5'
               else 'gxde-dtk6-devel gxde-file-manager-devel')
        return ('BuildRequires:  gcc-c++ cmake ninja-build pkgconf-pkg-config\n'
                f'BuildRequires:  {qt}-qtbase-devel {qt}-qtsvg-devel {qt}-qttools-devel {qt}-linguist\n'
                f'BuildRequires:  {dtk} libtiff-devel libmediainfo-devel glib2-devel '
                'ffmpegthumbnailer-devel')
    if name == 'dtkmultimedia':
        return ('BuildRequires:  gcc-c++ cmake ninja-build pkgconf-pkg-config\n'
                'BuildRequires:  qt6-qtbase-private-devel qt6-qttools-devel qt6-linguist\n'
                'BuildRequires:  qt6-qtmultimedia-devel gxde-dtk6-devel glib2-devel\n'
                'BuildRequires:  pkgconfig(libavcodec) pkgconfig(libavformat) pkgconfig(libavutil)\n'
                'BuildRequires:  ffmpegthumbnailer-devel mpv-devel\n'
                'BuildRequires:  gstreamer1-plugins-base-devel portaudio-devel libusb1-devel\n'
                'BuildRequires:  libv4l-devel systemd-devel libXtst-devel libglvnd-devel\n'
                'BuildRequires:  ncnn-devel >= 20250916\n'
                'BuildRequires:  opencv-devel onnxruntime-devel zlib-devel')
    if name in ('deepin-home', 'deepin-liferaft'):
        reqs = ['gcc-c++ cmake ninja-build gxde-dtk6-devel qt6-qtbase-devel qt6-qttools-devel qt6-linguist']
        if name == 'deepin-home':
            reqs.append('qt6-qtdeclarative-devel openssl-devel')
        return '\n'.join('BuildRequires:  ' + part for part in reqs)
    if name == 'gxde-mail':
        return '\n'.join('BuildRequires:  ' + part for part in (
            'gcc gcc-c++ libstdc++-static cmake make ninja-build pkgconf-pkg-config',
            'autoconf automake libtool chrpath',
            'pkgconfig(libsecret-1) pkgconfig(wayland-client)',
            'libX11-devel libxcb-devel',
            'qt6-qtbase-devel qt6-qtdeclarative-devel qt6-qtsvg-devel qt6-qtwebengine-devel',
            'gxde-gxtk7',
            'pkgconfig(glib-2.0) pkgconfig(openssl) pkgconfig(libsasl2)',
            'pkgconfig(libcurl) pkgconfig(libcares) pkgconfig(libxml-2.0)',
            'libtidy-devel libicu-devel libuuid-devel pkgconfig(zlib) pkgconfig(liblzma)',
        ))
    reqs = ['gcc gcc-c++ make pkgconf-pkg-config python3 gettext',
            'qt6-qtbase-devel qt6-qttools-devel qt6-linguist',
            'qt6-qtsvg-devel qt6-qtdeclarative-devel qt6-qt5compat-devel',
            'perl-interpreter perl-XML-LibXML perl-Config-Tiny']
    if meta['build'] == 'cmake':
        reqs.append('cmake ninja-build')
    if name == 'gxde-clone':
        reqs = ['gcc gcc-c++ make cmake ninja-build pkgconf-pkg-config python3 gettext',
                'qt5-qtbase-devel qt5-qttools-devel qt5-linguist qt5-qtsvg-devel',
                'gxde-dtk5-devel gxde-dtk2-devel gxde-dtk2-widget-devel']
    else:
        reqs.append('gxde-dtk6-devel')
        if name in QT6_WIDGET:
            reqs.append('gxde-dtk2-qt6-devel')
    if name in ('dde-clipboard', 'gxde-calendar', 'gxde-roller'):
        reqs.append('gxde-infra-devel')
    if name == 'gxde-reader':
        reqs.append('gxde-core')
    if name in ('gxde-font-manager', 'gxde-reader'):
        reqs.append('gxde-file-manager-devel')
    if name == 'gxde-reader':
        reqs.append('gxde-search-devel')
    if name == 'gxde-system-monitor':
        reqs.append('gxde-dock-devel gxde-app-management-devel')
    reqs += EXTRA_BUILDREQS.get(name, [])
    return '\n'.join('BuildRequires:  ' + part for part in reqs)


def runtime_requires(name, meta):
    if name == 'gxde-deepin-gettext-tools':
        return 'Requires:       gettext python3 perl-XML-LibXML perl-Config-Tiny'
    if name == 'gxde-ai-core':
        return 'Requires:       libsecret\nRecommends:     git-core poppler-utils'
    if name == 'gxde-ai-see':
        return ('Requires:       gxde-gxtk7 qt6-qtwebengine\n'
                'Recommends:     gxde-ai-core')
    if name == 'libimageeditor6':
        return 'Requires:       libimagevisualresult6'
    if name == 'dtkmultimedia':
        return ('Requires:       libmpv.so.2()(64bit) ffmpegthumbnailer-libs\n'
                'Requires:       gstreamer1-plugins-base portaudio libv4l libusb1\n'
                'Requires:       libavdevice.so.63()(64bit) libswresample.so.7()(64bit) '
                'libswscale.so.10()(64bit)')
    if name == 'libimageeditor':
        return ''
    if name == 'deepin-home':
        return 'Requires:       inxi qt6-qt5compat'
    if name == 'deepin-liferaft':
        return 'Requires:       gxde-infra'
    if name == 'fcitx5-theme-deepin':
        return 'Requires:       fcitx5'
    if name == 'gxde-mail':
        return ('Requires:       gxde-gxtk7 qt6-qtdeclarative qt6-qtwebengine libtidy\n'
                'Requires:       gnome-keyring gnome-online-accounts gnome-online-accounts-gtk\n'
                'Requires:       cyrus-sasl-plain')
    if name == 'gxde-downloader-neo':
        return 'Requires:       spark-webapp-runtime aria2 unzip python3 python3-requests bash'
    if name == 'gxde-hardware-viewer':
        return 'Requires:       python3 python3-pyqt6-base python3-psutil python3-dbus pciutils usbutils polkit bash'
    if name in ('gio-qt6', 'libimagevisualresult6'):
        return ''
    reqs = []
    if name == 'gxde-clone':
        reqs.extend(('gxde-dtk5', 'gxde-dtk2', 'partclone', 'ntfs-3g', 'xfsprogs'))
    else:
        reqs.append('gxde-dtk6')
        if name in QT6_WIDGET:
            reqs.append('gxde-dtk2-qt6')
    if name in ('dde-clipboard', 'gxde-calendar', 'gxde-roller'):
        reqs.append('gxde-infra')
    if name in ('dde-clipboard', 'gxde-reader', 'gxde-screen-recorder'):
        reqs.append('gxde-core')
    if name == 'gxde-system-monitor':
        reqs.append('gxde-app-management')
    return 'Requires:       ' + ' '.join(reqs)


def provides(name, meta):
    aliases = {'dde-clipboard': 'deepin-clipboard', 'gxde-calculator': 'deepin-calculator',
               'gxde-deepin-gettext-tools': 'deepin-gettext-tools',
               'gxde-calendar': 'dde-calendar', 'gxde-camera': 'deepin-camera',
               'gxde-clone': 'deepin-clone', 'gxde-font-manager': 'gxde-font-installer',
               'gxde-log-viewer': 'deepin-log-viewer', 'gxde-ocr': 'deepin-ocr',
               'gxde-reader': 'deepin-reader', 'gxde-roller': 'deepin-compressor',
               'gxde-screen-recorder': 'deepin-screen-recorder',
               'gxde-system-monitor': 'deepin-system-monitor',
               'gxde-downloader-neo': 'gxde-downloader'}
    alias = aliases.get(name)
    return f'Provides:       {alias} = %{{version}}-%{{release}}' if alias else ''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('update', 'prepare'))
    parser.add_argument('--package', choices=tuple(MANIFEST) + ('all', 'gxde-extra'), default='all')
    args = parser.parse_args()
    if args.package == 'gxde-extra':
        if args.command != 'prepare':
            parser.error('gxde-extra is a metapackage and has no upstream tag to update')
        prepare_meta()
        print('prepared gxde-extra', flush=True)
        return
    selected = list(MANIFEST) if args.package == 'all' else [args.package]
    if args.command == 'update':
        update(selected)
    else:
        lock = json.loads((PACKAGE / 'upstream-lock.json').read_text())
        for name in selected:
            prepare_one(name, lock)
            print(f'prepared {name}', flush=True)


if __name__ == '__main__':
    main()
