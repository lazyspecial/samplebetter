# -*- mode: python ; coding: utf-8 -*-
# ─────────────────────────────────────────────────────────────────────────────
#  SampleBetter v2.0 — PyInstaller spec
#  Usage:  pyinstaller SampleBetter.spec   (from the src\ folder)
#
#  Hidden imports cover librosa / scipy / sklearn / numba dynamic imports
#  that PyInstaller cannot detect through static analysis alone.
# ─────────────────────────────────────────────────────────────────────────────

import sys
from pathlib import Path

APP_NAME    = "SampleBetter"
APP_VERSION = "2.0.0"
SCRIPT      = "lofi_detector_qt.py"
ICON        = "samplebetter_icon.ico"

block_cipher = None

# ── Hidden imports ──────────────────────────────────────────────────────────
# librosa dynamically loads many sub-modules; list the critical ones explicitly.
hidden_imports = [
    # librosa core
    "librosa",
    "librosa.core",
    "librosa.core.audio",
    "librosa.core.spectrum",
    "librosa.core.pitch",
    "librosa.core.constantq",
    "librosa.core.convert",
    "librosa.core.intervals",
    "librosa.core.notation",
    "librosa.feature",
    "librosa.feature.spectral",
    "librosa.feature.rhythm",
    "librosa.effects",
    "librosa.beat",
    "librosa.util",
    "librosa.util.decorators",
    "librosa.util.exceptions",
    "librosa.filters",
    "librosa.display",
    # scipy
    "scipy",
    "scipy.signal",
    "scipy.signal.windows",
    "scipy.fft",
    "scipy._lib.messagestream",
    "scipy.special._ufuncs_cxx",
    "scipy.linalg.cython_blas",
    "scipy.linalg.cython_lapack",
    "scipy.sparse",
    "scipy.sparse.csgraph",
    "scipy.sparse.linalg",
    # numpy
    "numpy",
    "numpy.core._methods",
    "numpy.lib.format",
    "numpy.fft",
    # numba (optional JIT used by librosa)
    "numba",
    "numba.core",
    "numba.core.types",
    "numba.typed",
    # audio
    "soundfile",
    "sounddevice",
    "audioread",
    "audioread.gstreamer",
    "audioread.mediafoundation",
    "soxr",
    # sklearn (used by librosa for NMF/decompose)
    "sklearn",
    "sklearn.utils",
    "sklearn.utils._cython_blas",
    "sklearn.neighbors.typedefs",
    "sklearn.neighbors._partition_nodes",
    "sklearn.decomposition",
    "sklearn.decomposition._nmf",
    # pydub (MP3 export helper, optional)
    "pydub",
    # urllib (stdlib, but make sure it's bundled)
    "urllib.request",
    "urllib.parse",
    "urllib.error",
    # PySide6 extras sometimes missed
    "PySide6.QtCore",
    "PySide6.QtGui",
    "PySide6.QtWidgets",
    "PySide6.QtNetwork",
]

# ── Data files to bundle ────────────────────────────────────────────────────
datas = [
    ("samplebetter_icon.ico", "."),
]

# ── Analysis ─────────────────────────────────────────────────────────────────
a = Analysis(
    [SCRIPT],
    pathex=[str(Path(".").resolve())],
    binaries=[],
    datas=datas,
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Exclude test suites to keep the binary smaller
        "matplotlib",
        "IPython",
        "jupyter",
        "notebook",
        "pytest",
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,       # --onedir: DLLs live next to EXE
    name=APP_NAME,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,                    # compress; remove if UPX causes false positives
    console=False,               # GUI app, no console window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=ICON,
    version_file=None,           # optional: add version_info.txt here later
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[
        # Never UPX these — causes crashes
        "vcruntime140.dll",
        "python3*.dll",
        "Qt6*.dll",
        "PySide6*.pyd",
    ],
    name=APP_NAME,
)
