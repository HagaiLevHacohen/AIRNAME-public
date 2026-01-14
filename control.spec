import os
import pymupdf

pymupdf_dir = os.path.dirname(pymupdf.__file__)

base_dir = os.getcwd()
poppler_dir = os.path.join(base_dir, "poppler")
tesseract_dir = os.path.join(base_dir, "tesseract")

a = Analysis(
    ['control.py'],
    pathex=[],
    binaries=[
        (os.path.join(pymupdf_dir, '_mupdf.pyd'), '.'),
    ],
    datas=[
        ('VISION', 'VISION'),
        ('CUTS', 'CUTS'),
        ('TYPEFINDING', 'TYPEFINDING'),
        (poppler_dir, 'poppler'),       # include Poppler
        (tesseract_dir, 'tesseract'),   # include Tesseract
    ],
    hiddenimports=['pymupdf'],
    hookspath=['hooks'],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='control',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
)
