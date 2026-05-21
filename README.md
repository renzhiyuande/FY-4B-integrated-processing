# FY-4B 项目说明

本项目用于将FY-4B 1Km AGRI DISK（全圆盘）L1级（原始数据）和FY-4B 4Km AGRI DISK（全圆盘）产品类型转成geotif格式。

## 数据说明：
- `FY-4B下载地址`：https://data.nsmc.org.cn/DataPortal/cn/data/structure.html。小规模的数据可以在官网登录下载，大规模的数据需要使用官网提供的“风云卫星数据下载客户端”工具进行下载https://data.nsmc.org.cn/DataPortal/cn/support/pcclient.html。
- `FY-4B检索条件`：仪器：AGRI；级别：1级、产品。
- `FY-4B 1级数据说明`：分辨率从500m~4km，分辨率越低波段越多，下载的原始数据为HDF格式。
- `FY-4B 产品数据说明`：提供多个产品，分辨率基本都是都是4km，下载的原始数据为nc格式。
- `RAW文件`：https://data.nsmc.org.cn/DataPortal/cn/support/document.html?TypeID=3。地理对照表，用于地理校正的文件。提供两种产品星下经度为105E或133E。使用时需要查看待校正数据的星下经度，选择对应的RAW文件，不然校正的图像会错误。
- `说明文档`：在官网选定好需要下载的数据后，可以在旁边查看pdf说明文档（大部分都有，小部分没）进行下载。文档对数据的说明比较详细，下载好后必须要仔细阅读，以避免出现低级错误。也可以通过https://data.nsmc.org.cn/DataPortal/cn/support/document.html?TypeID=3，下载说明文档。
- `注意事项`：RAW文件给出的说明文档前半部分文字说明的正确，后面给出的matlab示范代码是错误的。

## 项目结构说明：
- `Function_show.py`：TIF文件动画显示程序。
- `Function_clip.py`：裁剪同时GLT地理校正，进行重投影，输出矩形。
- `Function_clip_2.py`：原始的经纬度范围裁剪，输出半球形，适合展示。
- `Function_L1_calibration_hdf.py`：对L1级各波段数据进行辐射定标。
- `Function_write_tif.py`：手动设置transform，支持单波段和多波段，与`Function_clip.py`配合使用。
- `Function_write_tif_2.py`：支持自动推算transform和多波段写入，与`Function_clip2.py`配合使用。
- `Read_hdf_L1_1km.py`：负责读取HDF5文件、辐射定标、裁剪与GLT校正，最后转换为tif。适用于处理1KM三通道的数据。
- `Read_hdf_L1_4km_output_cloudonly.py`：负责读取HDF5文件、云的掩膜文件，输出仅包含云区的数据。适用于处理4KM，15通道的数据。
- `Read_nc_CLT_4km.py`：CLT云类型产品处理程序。负责读取NetCDF文件、地理校正并裁剪至中国及周边区域，最后转换为tif。
- `Read_nc_CLM_4km_output_cloudmask.py`：CLM云掩膜产品处理程序，生成二值云掩膜。
- `Function_Variable_input_and_error_reminder.py`：用于变量的输入与报错提醒
- `README.md`：项目说明文档。

## 主程序功能说明：

### Read_hdf_L1_1km.py
- 处理FY-4B 1km L1级HDF5数据
- 支持多波段辐射定标
- 裁剪并进行GLT校正
- 输出分辨率：0.009°（约1km）
- 自动提取时间信息并命名输出文件

### Read_hdf_L1_4km_output_cloudonly.py
- 处理FY-4B 4km L1级HDF5数据
- 支持多波段辐射定标
- 使用云掩膜过滤，只输出有云区域的数据
- 去除低值噪声
- 裁剪至中国及周边区域（45-170°E, 0-58°N）
- 输出分辨率：0.036°（约4km）

### Read_nc_CLT_4km.py
- 处理FY-4B 4km CLT云类型NetCDF数据
- 云类型分类：0-9（0为无云，1-9为不同云类型）
- 裁剪至中国及周边区域（45-170°E, -10-55°N）
- 输出分辨率：0.036°（约4km）
- 自动提取时间信息并命名输出文件

### Read_nc_CLM_4km_output_cloudmask.py
- 处理FY-4B 4km CLM云掩膜NetCDF数据
- 生成二值云掩膜：1（有云）、255（空值）
- 裁剪至中国及周边区域（45-170°E, 0-58°N）
- 支持时间匹配，确保掩膜文件与数据文件时间一致

### tool_src_template_FY-4B.py
- FY-4B数据处理工具主程序入口
- 提供交互式菜单界面，方便用户选择不同的处理功能
- 支持的功能模块：
  - HDF L1 1km 数据处理
  - HDF L1 4km 云检测数据处理
  - NetCDF CLM 4km 云掩膜数据处理
  - NetCDF CLT 4km 云类型数据处理
- 包含异常处理和用户友好的反馈信息

### run_FY-4B.bat
@echo off
cd /d "D:\1-code\python project\FY-4B"
"d:/1-code/python project/FY-4B/.venv/Scripts/python.exe" tool_src_template_FY-4B.py
pause
- Windows批处理文件，双击直接运行。
- 只需设置好路径即可


## requirements
- Python 版本: 3.9.2
- pip 版本: 25.1.1
- h5py 版本: 3.14.0
- netCDF4 版本: 1.7.2
- numpy 版本: 1.24.4（2.0版本与gdal不兼容）
- gdal 版本: 3.6.2
- scipy 版本: 1.13.1
- matplotlib 版本: 3.7.1
- rasterio 版本: 1.3.4 