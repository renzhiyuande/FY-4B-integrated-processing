import glob
import os
import re
import h5py
import numpy as np
from osgeo import gdal
from Function_L1_calibration_hdf import calibration
from Function_clip import clip,read_glt,glt_warp
from Function_clip_2 import mask_clip
from Function_write_tif import write_tiff
from Function_write_tif_2 import write_tiff_with_lonlat
from Function_Variable_input_and_error_reminder import run_hdf_l1_4km_cloudonly

"""
需要设置的全局变量：
- in_path: FY4B L1(DISK全圆盘)产品所在文件夹
- raw_path: 地理对照表(地理查找表)文件路径
- out_path: 输出文件夹
- mask_path: 掩膜文件夹
- out_res: 输出分辨率(°/度)
- clip_range: 裁剪范围[最小经度, 最大经度, 最小纬度, 最大纬度]
- band_range: 波段范围
- out_Stamp: 输出文件名前缀
需要设置的其他变量：
地理查找表的shape
需要处理的波段：[1、2、3]
"""
# 获取用户输入的参数
params = run_hdf_l1_4km_cloudonly()
in_path = params['input_dir']# FY4B L1(DISK全圆盘)产品所在文件夹
raw_path = params['raw_path']# 地理对照表(地理查找表)文件路径
out_path = params['output_dir']# 输出文件夹
mask_path = params['mask_dir']# 掩膜文件夹
# 输入裁剪范围前面是经度，后面是纬度。天空可视化范围[45,170,0,58]。中国范围[73,135,4,54]。株洲范围[110,117,25,29].[0,180,-90,90]
clip_range = params['clip_range']
band_range = params['band_range']#波段范围
#文件名戳。构建输出文件名。FY-4B-L1-4km-cloudonly-Denoising0.35-35000-[1、2、3]-[45,170,0,58]
out_Stamp = params['out_stamp']

# 使用正则表达式提取YYYYMMDDHHMMSS格式的时间
# 从文件名中提取时间信息，参考show.py的load_tif_files函数
time_pattern = r'(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})'
# 检索HDF5文件
paths = glob.iglob(in_path + r'\*DISK*FDI*.HDF')
# 检索掩膜文件
mask_paths = glob.iglob(mask_path + r'\*CLM*.tif')
# 读取地理查找表
lon, lat = read_glt(raw_path, (2748, 2748))  # 地理查找表的shape与band的shape相同,或可从官方文档中获取

# 循环处理每一个HDF5文件
for path,mask_path in zip(paths,mask_paths):
    # HDF5文件的文件名与时间戳读取
    hdf_name = os.path.basename(path).split('.')[0]
    match = re.search(time_pattern, hdf_name)
    if match:
        time_info = ''.join(match.groups())  # 组合成YYYYMMDDHHMMSS格式
    else:
        time_info = 'unknown_time'
    # 掩膜文件的文件名与时间戳读取
    mask_name = os.path.basename(mask_path).split('.')[0]
    mask_match = re.search(time_pattern, mask_name)
    if mask_match:
        mask_time_info = ''.join(mask_match.groups())  # 组合成YYYYMMDDHHMMSS格式
    else:
        mask_time_info = 'unknown_time'
    
    output_filename = f"{out_Stamp}{time_info}.tif"
    output_path = os.path.join(out_path, output_filename)

    # 读取掩膜文件
    mask_ds = gdal.Open(mask_path)
    mask_data = mask_ds.ReadAsArray()
    mask_ds = None  # 关闭掩膜文件
    # 读取HDF5文件
    hdf = h5py.File(path, 'r')
    nom_channels_name = [key for key in hdf['Data'].keys() if 'NOMChannel' in key]  # 读取各个波段的通道名
    cal_channels_name = [key for key in hdf['Calibration'].keys() if 'CALChannel' in key]  # 读取对应各个波段的辐射定标通道名
    # 提取第1、2、3个通道（RGB波段）波段B--0.47um、G--0.65um、R--0.825um
    # 提取第12、13、14个通道（红外波段）R:12.0μm, G:10.8μm, B:8.55μm
    channel_names = list(zip(nom_channels_name, cal_channels_name))  
    # 循环处理每一个通道
    bands = []
    # # 重组的裁剪。进行GLT校正，把曲面转成平面的规则格网，要事先设置分辨率，手动构造放射变换参数。使用clip、write_tif脚本
    # transform = None
    # for nom_channel_name, cal_channel_name in channel_names:
    #     # 辐射定标
    #     band = calibration(path, nom_channel_name, cal_channel_name)
    #     # 裁剪。输入裁剪范围前面是经度，后面是纬度。天空可视化范围[45,170,0,58]。中国范围[73,135,4,54]。株洲范围[110,117,25,29]
    #     clip_band, clip_lon, clip_lat = clip(band, lon, lat,[110,117,25,29])
    #     # GLT校正
    #     processed_band = glt_warp(clip_band, clip_lon, clip_lat, out_res, method='linear')
    #     # 仿射变换参数
    #     transform = (
    #         np.nanmin(clip_lon),  # 左上角经度
    #         out_res,  # x方向分辨率
    #         0,  # 旋转角度
    #         np.nanmax(clip_lat),  # 左上角纬度
    #         0,  # 旋转角度
    #         -out_res,  # y方向分辨率, 由于自左上角开始(纬度往下逐渐减小), 因此为负;
    #     )
    #     bands.append(processed_band)
    # # 将处理后的数据和地理查找表的信息写入GeoTIFF文件
    # #RGB置换。原始数据的123通道为BGR。要江西调整后，再写成tif
    # band_rgb=bands
    # bands[0]=band_rgb[2]
    # bands[2]=band_rgb[0]
    # write_tiff(output_path, bands, transform)

    # 原始裁剪，截取经纬范围，保留完整曲面（假设是规则格网），自动计算分辨率，自动构造仿射变换参数。使用clip_2和write_tif_2脚本
    for band_index in band_range:
        # 获取当前波段的通道元组 (nom, cal)
        index = band_index-1
        nom_channel_name, cal_channel_name = channel_names[index]     
        # 辐射定标
        band = calibration(path, nom_channel_name, cal_channel_name)
        clip_band, clip_lon, clip_lat = mask_clip(band, lon, lat, clip_range)
        # 掩膜处理：只有掩膜值为1的区域保留，其他设为nan
        mask_band = np.full_like(clip_band, np.nan, dtype=clip_band.dtype)
        mask_band[mask_data == 1] = clip_band[mask_data == 1]  # 只有掩膜为1的区域保留原始值
        #可见光波段去黑夜处理
        mask_band[mask_band < 0.01] = np.nan  # 小于的值设为nan
        # 去噪声处理（主要是黑夜）--RGB。无法处理热红外波段
        # mask_band[mask_band < 0.35] = np.nan  # 小于的值设为nan
        # # 设置35000个像素，值从0.00001到0.35递增，随机分布在NaN像素中。方便arcgis调色。arcgis波段中有一个nan就不显示了，所以随机点很少
        # nan_indices = np.argwhere(np.isnan(mask_band))
        # num_nan = nan_indices.shape[0]
        # #print("NaN的像素数:", num_nan)
        # num_to_set = min(35000, num_nan)
        # if num_to_set > 0:
        #     selected_indices = np.random.choice(num_nan, num_to_set, replace=False)
        #     low_values = np.linspace(0.00001, 0.35, num_to_set)
        #     for idx, value in zip(selected_indices, low_values):
        #         row, col = nan_indices[idx]
        #         mask_band[row, col] = value
        bands.append(mask_band)
    # 假设 bands[0], bands[1], bands[2] 都已存在。这样会导致随机点过多
    # nan_mask = np.isnan(bands[0]) & np.isnan(bands[1]) & np.isnan(bands[2])
    # nan_indices = np.argwhere(nan_mask)
    # num_nan = nan_indices.shape[0]
    # num_to_set = min(35000, num_nan)
    # print("三个波段都为NaN的像素数:", num_nan)
    # if num_to_set > 0:
    #     selected_indices = np.random.choice(num_nan, num_to_set, replace=False)
    #     low_values = np.linspace(0.00001, 0.35, num_to_set)
    #     for idx, value in zip(selected_indices, low_values):
    #         row, col = nan_indices[idx]
    #         bands[0][row, col] = value
    #         bands[1][row, col] = value
    #         bands[2][row, col] = value
    # 输出TIF，自动推算transform
    # #RGB置换。原始数据的123通道为BGR。要调整后再写成tif
    # band_rgb=bands
    # bands[0]=band_rgb[2]#R
    # bands[1]=band_rgb[1]#G
    # bands[2]=band_rgb[0]#B
    write_tiff_with_lonlat(
        out_path=output_path,
        data=bands,
        lon=clip_lon,
        lat=clip_lat,
    )
print('done')




