import glob
import os
import netCDF4 as nc4
import numpy as np
import re
from osgeo import gdal
from Function_clip import clip,read_glt,glt_warp
from Function_clip_2 import mask_clip
from Function_write_tif import write_tiff
from Function_write_tif_2 import write_tiff_with_lonlat
from Function_Variable_input_and_error_reminder import run_nc_clm_4km

# 获取用户输入的参数
params = run_nc_clm_4km()
in_path = params['input_dir']# 产品所在文件夹
raw_path = params['raw_path']# 地理对照表(地理查找表)文件路径
out_path = params['output_dir']# 输出文件夹
# 输入裁剪范围前面是经度，后面是纬度。天空可视化范围[45,170,0,58]。中国范围[73,135,4,54]。株洲范围[110,117,25,29].[0,180,-90,90]
clip_range = params['clip_range']
#文件名戳。构建输出文件名。FY-4B-CLM-4km-mask
out_Stamp = params['out_stamp']


# 从文件名中提取时间信息，参考show.py的load_tif_files函数
# 使用正则表达式提取YYYYMMDDHHMMSS格式的时间
time_pattern = r'(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})'
# 检索NC文件
paths = glob.iglob(in_path + r'\*FY4B*DISK*CLM*.NC')
# 读取地理查找表
lon, lat = read_glt(raw_path, (2748, 2748))  # 地理查找表的shape与band的shape相同,或可从官方文档中获取

# 循环处理每一个NC文件
for path in paths:
    # 将处理后的数据和地理查找表的信息写入GeoTIFF文件
    NC_name = os.path.basename(path).split('.')[0]
    match = re.search(time_pattern, NC_name)
    if match:
        time_info = ''.join(match.groups())  # 组合成YYYYMMDDHHMMSS格式
    else:
        time_info = 'unknown_time'
    # 构建输出文件名
    output_filename = f"{out_Stamp}{time_info}.tif"
    output_path = os.path.join(out_path, output_filename)

    # 读取NC文件
    myNC = nc4.Dataset(path, 'r')
    clm_var = myNC.variables['CLM']
    clm_channel = clm_var[:]
    #读取clt的相关属性
    # clt_Description = clt_var.getncattr('Description')
    # clt_valid_min, clt_valid_max = clt_var.getncattr('valid_range')
    # clt_fill_value = clt_var.getncattr('FillValue')
    #填充值变成空值
    clm_data = clm_channel.filled(np.nan)
    # 掩膜处理。 1表示有云，255表示空值
    mask_data = np.full_like(clm_data, 255, dtype=np.uint8)  # 初始化为255（空值）
    # 提取有云：0-有云，1：可能有云
    mask_data[(clm_data == 0) ] = 1

    # # 重组的裁剪。进行GLT校正，把曲面转成平面的规则格网，要事先设置分辨率，手动构造放射变换参数。使用clip、write_tif脚本
    # clip_clt, clip_lon, clip_lat = clip(clt_data, lon, lat,[45,170,-10,55])
    # processed_clt = glt_warp(clip_clt, clip_lon, clip_lat, out_res, method='nearest')# GLT校正
    # processed_clt[processed_clt == 0] = np.nan# 将0值设为空值
    # # 仿射变换参数
    # transform = (
    #     np.nanmin(clip_lon),  # 左上角经度
    #     out_res,  # x方向分辨率
    #     0,  # 旋转角度
    #     np.nanmax(clip_lat),  # 左上角纬度
    #     0,  # 旋转角度
    #     -out_res,  # y方向分辨率, 由于自左上角开始(纬度往下逐渐减小), 因此为负;
    # )
    # write_tiff(output_path, processed_clt, transform,gdal.GDT_Byte)# 输出TIF，并指定数据类型

    #只适用于小范围。原始裁剪，截取经纬范围，保留完整曲面（假设是规则格网），自动计算分辨率，自动构造仿射变换参数。使用clip_2和write_tif_2脚本
    clip_mask_data, clip_lon, clip_lat = mask_clip(mask_data, lon, lat,clip_range)
    clip_mask_data [clip_mask_data == 0] = np.nan
    # 输出TIF，自动推算transform
    write_tiff_with_lonlat(
        out_path=output_path,
        data=clip_mask_data,
        lon=clip_lon,
        lat=clip_lat,
        dtype=gdal.GDT_Byte,
        nodata_value=255
    )
print('done')










