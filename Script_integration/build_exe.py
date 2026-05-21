#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
PyInstaller打包脚本
用于将FY-4B卫星数据处理集成工具打包成可执行文件
"""

import os
import sys
import subprocess
import shutil

def check_dependencies():
    """检查必要的依赖是否已安装"""
    # 检查PyInstaller命令是否可用
    try:
        result = subprocess.run(['pyinstaller', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✓ pyinstaller 已安装 (版本: {result.stdout.strip()})")
            pyinstaller_available = True
        else:
            print("✗ pyinstaller 未安装")
            pyinstaller_available = False
    except FileNotFoundError:
        print("✗ pyinstaller 未安装")
        pyinstaller_available = False
    
    # 检查Python包
    required_packages = [
        ('numpy', 'numpy'),
        ('scipy', 'scipy'), 
        ('h5py', 'h5py'),
        ('netCDF4', 'netCDF4'),
        ('osgeo', 'gdal'),  # GDAL通过osgeo模块导入
        ('rasterio', 'rasterio'),
        ('matplotlib', 'matplotlib')
    ]
    
    missing_packages = []
    for import_name, package_name in required_packages:
        try:
            __import__(import_name)
            print(f"✓ {package_name} 已安装")
        except ImportError:
            missing_packages.append(package_name)
            print(f"✗ {package_name} 未安装")
    
    if not pyinstaller_available:
        missing_packages.append('pyinstaller')
    
    if missing_packages:
        print(f"\n缺少以下依赖包: {', '.join(missing_packages)}")
        print("请先安装缺少的包，例如:")
        print(f"pip install {' '.join(missing_packages)}")
        return False
    
    return True

def create_spec_file():
    """创建PyInstaller的spec文件"""
    # 切换到Script integration目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    original_dir = os.getcwd()
    os.chdir(script_dir)
    
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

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
'''
    
    try:
        # 在Script integration目录创建spec文件
        with open('FY4B_Integration_Tool.spec', 'w', encoding='utf-8') as f:
            f.write(spec_content)
        
        print(f"✓ 已创建 {os.path.abspath('FY4B_Integration_Tool.spec')} 文件")
    finally:
        # 恢复原始目录
        os.chdir(original_dir)

def build_executable():
    """执行打包"""
    print("开始打包...")
    
    # 切换到Script integration目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    original_dir = os.getcwd()
    os.chdir(script_dir)
    
    try:
        # 清理之前的构建
        if os.path.exists('build'):
            shutil.rmtree('build')
            print("✓ 清理了 build 目录")
        
        if os.path.exists('dist'):
            shutil.rmtree('dist')
            print("✓ 清理了 dist 目录")
        
        # 执行PyInstaller
        cmd = ['pyinstaller', '--clean', 'FY4B_Integration_Tool.spec']
        
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✓ 打包成功!")
        print(f"可执行文件位置: {os.path.abspath('dist/FY4B_Integration_Tool.exe')}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ 打包失败: {e}")
        print(f"错误输出: {e.stderr}")
        return False
    finally:
        # 恢复原始目录
        os.chdir(original_dir)

def main():
    """主函数"""
    print("FY-4B卫星数据处理集成工具 - PyInstaller打包脚本")
    print("=" * 60)
    
    # 检查依赖
    if not check_dependencies():
        return
    
    print("\n" + "=" * 60)
    
    # 创建spec文件
    create_spec_file()
    
    print("\n" + "=" * 60)
    
    # 执行打包
    if build_executable():
        print("\n打包完成! 可执行文件在 dist 目录中")
        print("注意: 运行时可能需要安装GDAL运行时库")
        print("\n使用说明:")
        print("1. 将生成的 FY4B_Integration_Tool.exe 复制到目标机器")
        print("2. 确保目标机器安装了GDAL运行时库")
        print("3. 双击运行exe文件即可使用")
    else:
        print("\n打包失败，请检查错误信息")

if __name__ == '__main__':
    main()