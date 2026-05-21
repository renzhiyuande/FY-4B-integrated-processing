# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

# 收集所有Python文件
a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        # 如果有数据文件需要包含，在这里添加
        # ('data_folder', 'data_folder'),
    ],
    hiddenimports=[
        # 动态导入的模块需要明确指定
        'Read_hdf_L1',
        'Read_NC',
        'FY4BProcessor',
        # GDAL相关
        'osgeo.gdal',
        'osgeo.osr',
        'osgeo.ogr',
        # 科学计算库
        'scipy.interpolate',
        'scipy.spatial',
        'scipy.ndimage',
        # matplotlib后端
        'matplotlib.backends.backend_tkagg',
        'matplotlib.backends.backend_agg',
        # netCDF4
        'netCDF4',
        'h5py',
        'h5py.defs',
        'h5py.utils',
        'h5py._proxy',
        # numpy相关
        'numpy.core._methods',
        'numpy.lib.format',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='FY4B_Integration_Tool',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # 可以添加图标文件路径
)
