# FY-4B 数据处理工具

> 专业的FY-4B卫星数据处理工具，支持HDF5和NetCDF格式转换，输出标准GeoTIFF格式

[![Python](https://img.shields.io/badge/Python-3.9.2-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)]()

## ✨ 功能特性

- 🔄 **多格式支持**：HDF5、NetCDF格式数据处理
- 🛰️ **多分辨率**：支持1km和4km分辨率数据处理
- ☁️ **云检测**：专业的云掩膜和云类型识别
- 🗺️ **地理校正**：GLT地理校正和坐标转换
- 📊 **可视化**：内置数据可视化工具
- 🚀 **一键运行**：提供批处理脚本，双击即可运行

## 🚀 快速开始

### 环境要求
- Python 3.9.2
- Windows/Linux/macOS

### 安装步骤

1. **下载项目**
```bash
git clone [项目地址]
cd FY-4B
```

2. **创建虚拟环境**
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **运行程序**
```bash
python main_src_template_FY-4B.py
```

## 📁 项目结构

```
FY-4B/
├── 核心程序
│   ├── main_src_template_FY-4B.py     # 主程序入口
│   ├── main_build_exe.py               # 构建可执行文件
│   └── FY4B_DataProcessor.spec         # 构建配置
├── 数据处理
│   ├── Read_hdf_L1_1km.py             # 1km HDF5数据处理
│   ├── Read_hdf_L1_4km_output_cloudonly.py  # 4km云区数据提取
│   ├── Read_nc_CLT_4km.py             # CLT云类型处理
│   └── Read_nc_CLM_4km_output_cloudmask.py  # CLM云掩膜处理
├── 功能模块
│   ├── Function_show.py                # 数据可视化
│   ├── Function_clip.py                # 地理裁剪校正
│   ├── Function_clip_2.py              # 半球形裁剪
│   ├── Function_L1_calibration_hdf.py # 辐射定标
│   ├── Function_write_tif.py           # TIF文件写入
│   ├── Function_write_tif_2.py         # 自动TIF写入
│   ├── Function_Variable_input_and_error_reminder.py  # 错误处理
│   └── Drawing.py                      # 绘图工具
├── 测试文件
│   └── test.py                         # 测试程序
└── 运行脚本
    └── run_FY-4B.bat                  # Windows批处理
```

## 🔧 核心功能

### 数据处理模块

| 程序 | 功能 | 输入格式 | 输出格式 | 分辨率 |
|------|------|----------|----------|--------|
| `Read_hdf_L1_1km.py` | 1km L1级数据处理 | HDF5 | GeoTIFF
| `Read_hdf_L1_4km_output_cloudonly.py` | 4km云区数据提取 | HDF5 | GeoTIFF
| `Read_nc_CLT_4km.py` | CLT云类型处理 | NetCDF | GeoTIFF | 0.036° |
| `Read_nc_CLM_4km_output_cloudmask.py` | CLM云掩膜处理 | NetCDF | GeoTIFF

### 功能特点

#### 🌍 地理处理
- **GLT校正**：精确的地理坐标校正
- **区域裁剪**：中国及周边区域（45-170°E, 0-58°N）
- **坐标转换**：WGS84地理坐标系

#### ☁️ 云检测
- **云掩膜**：二值化云区识别（1=有云，255=空值）
- **云类型**：9种云类型分类（0=无云，1-9=不同云类型）
- **噪声去除**：自动过滤低值噪声

#### 📊 数据输出
- **多波段支持**：单波段和多波段处理
- **时间信息**：自动提取并命名输出文件
- **标准格式**：GeoTIFF格式，兼容主流GIS软件

## 📋 环境依赖

```txt
Python==3.9.2
h5py==3.14.0
netCDF4==1.7.2
numpy==1.24.4  # 注意：2.0版本与gdal不兼容
gdal==3.6.2
scipy==1.13.1
matplotlib==3.7.1
rasterio==1.3.4
```

## 📖 使用指南

### 基本流程

1. **准备数据**
   - 下载FY-4B数据文件
   - 确认数据格式（HDF5或NetCDF）
   - 准备对应的RAW校正文件

2. **选择程序**
   - 1km数据 → `Read_hdf_L1_1km.py`
   - 4km数据 → `Read_hdf_L1_4km_output_cloudonly.py`
   - 云类型数据 → `Read_nc_CLT_4km.py`
   - 云掩膜数据 → `Read_nc_CLM_4km_output_cloudmask.py`

3. **配置参数**
   - 设置输入文件路径
   - 设置输出目录
   - 配置处理参数

4. **执行处理**
   - 运行对应程序
   - 监控处理进度
   - 检查输出结果

### 数据来源

- **官方下载**：https://data.nsmc.org.cn/DataPortal/cn/data/structure.html
- **下载工具**：https://data.nsmc.org.cn/DataPortal/cn/support/pcclient.html
- **检索条件**：仪器=AGRI，级别=1级/产品
- **RAW文件**：https://data.nsmc.org.cn/DataPortal/cn/support/document.html?TypeID=3

### 重要提醒

⚠️ **RAW文件选择**：必须根据数据星下经度选择对应的RAW文件（105E或133E）

⚠️ **版本兼容**：numpy 2.0版本与gdal不兼容，请使用1.24.4版本

⚠️ **MATLAB代码**：官方文档中的MATLAB示例代码有误，请以文字说明为准

## 🛠️ 高级功能

### 可视化工具
```python
# 使用Drawing.py进行数据可视化
python Drawing.py
```

### 批量处理
```bash
# 使用批处理脚本
run_FY-4B.bat
```

### 构建可执行文件
```bash
# 生成独立的exe文件
python main_build_exe.py
```

## ❓ 常见问题

**Q: 地理校正失败？**
A: 检查RAW文件是否与数据星下经度匹配

**Q: 内存不足？**
A: 尝试分批处理或使用更高配置的机器

**Q: 输出文件为空？**
A: 检查输入文件路径和格式是否正确

**Q: 坐标系统错误？**
A: 确认使用了正确的RAW校正文件

## 📞 技术支持

- **问题反馈**：提交Issue到项目仓库
- **功能建议**：发送邮件至维护者
- **文档更新**：定期更新使用说明

## 📄 许可证

本项目采用 [MIT许可证](LICENSE)，详见LICENSE文件。

---

**开发团队**：FY-4B数据处理工具开发组  
**最后更新**：2025.7.25  
**版本**：v1.0.0 