import glob
import sys
import os
import re
import numpy as np
from osgeo import gdal
from FY4BProcessor import FY4BProcessor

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

def process_hdf_data(params):
    """
    使用FY4BProcessor处理HDF数据
    :param params: 参数字典，包含所有必要的参数
    """
    try:
        # 创建处理器实例
        processor = FY4BProcessor()
        
        # 获取参数
        input_dir = params['input_dir']
        raw_path = params['raw_path']
        output_dir = params['output_dir']
        clip_range = params['clip_range']
        band_range = params['band_range']
        out_stamp = params['out_stamp']
        resolution = params['resolution']
        
        # 4km分辨率需要询问云处理
        mask_dir = None
        use_cloud_mask = False
        if resolution == "4km":
            print("\n=== 云处理选项 ===")
            cloud_choice = input("是否需要提取？(y/n, 默认n): ").strip().lower()
            if cloud_choice in ['y', 'yes', '是']:
                use_cloud_mask = True
                mask_dir = input("请输入云掩膜文件夹路径: ").strip()
                if not os.path.exists(mask_dir) or not os.path.isdir(mask_dir):
                    print("错误: 云掩膜文件夹不存在或不是目录")
                    return False
        
        # 地理查找表shape（根据分辨率确定）
        if resolution == "500m":
            glt_shape = (21984, 21984)
        elif resolution == "1km":
            glt_shape = (10992, 10992)
        elif resolution == "2km":
            glt_shape = (5496, 5496)
        else:  # 4km
            glt_shape = (2748, 2748)
        
        print("开始处理HDF数据...")
        
        # 1. 读取地理对照表
        print("读取地理对照表...")
        lon, lat = processor.read_glt(raw_path, glt_shape)
    
        # 2. 处理每个HDF文件
        hdf_files = glob.glob(os.path.join(input_dir, "*.HDF"))
        if not hdf_files:
            print(f"在 {input_dir} 中未找到HDF文件")
            return False
        time_pattern = r'(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})'
        for hdf_file in hdf_files:
            print(f"处理文件: {os.path.basename(hdf_file)}")
            
            # 从HDF文件名提取时间戳
            hdf_name = os.path.basename(hdf_file).split('.')[0]
            match = re.search(time_pattern, hdf_name)
            if match:
                time_info = ''.join(match.groups())  # 组合成YYYYMMDDHHMMSS格式
            else:
                time_info = 'unknown_time'
            
            # 处理所有波段
            bands = []
            for band in band_range:
                nom_channel = f'NOMChannel{band:02d}'
                cal_channel = f'CALChannel{band:02d}'
                
                try:
                    # 3. 辐射定标
                    calibrated_data = processor.calibration(hdf_file, nom_channel, cal_channel)
                    
                    # 4. 裁剪数据
                    clipped_band, clipped_lon, clipped_lat = processor.clip2_original(
                        calibrated_data, lon, lat, clip_range
                    )
                    
                    # 5. 云处理（仅4km分辨率且选择云处理时）
                    if use_cloud_mask and resolution == "4km":
                        print(f"  应用云掩膜处理...")
                        
                        # 查找对应的掩膜文件
                        mask_files = glob.glob(os.path.join(mask_dir, "*mask*.tif"))
                        matching_mask = None
                        for mask_file in mask_files:
                            mask_name = os.path.basename(mask_file).split('.')[0]
                            mask_match = re.search(time_pattern, mask_name)
                            if mask_match:
                                mask_time_info = ''.join(mask_match.groups())
                                if mask_time_info == time_info:
                                    matching_mask = mask_file
                                    break
                        
                        if matching_mask is None:
                            print(f"  错误: 未找到时间戳为 {time_info} 的掩膜文件")
                            continue
                        
                        print(f"  找到匹配的掩膜文件: {os.path.basename(matching_mask)}")
                        
                        # 读取掩膜文件
                        mask_ds = gdal.Open(matching_mask)
                        mask_data = mask_ds.ReadAsArray()
                        mask_ds = None  # 关闭掩膜文件
                        
                        # 应用掩膜处理：只有掩膜值为1的区域保留，其他设为nan
                        mask_band = np.full_like(clipped_band, np.nan, dtype=clipped_band.dtype)
                        mask_band[mask_data == 1] = clipped_band[mask_data == 1]
                        
                        # 可见光波段去黑夜处理（仅对前3个波段）
                        if band <= 3:
                            mask_band[mask_band < 0.01] = np.nan
                        
                        clipped_band = mask_band
                    
                    bands.append(clipped_band)
                    print(f"  波段 {band} 处理完成")
                    
                except Exception as e:
                    print(f"  波段 {band} 处理失败: {e}")
                    continue
            
            # 6. 生成输出文件名
            band_str = "[" + ",".join(str(b) for b in band_range) + "]"
            clip_str = "[" + ",".join(str(c) for c in clip_range) + "]"
            if use_cloud_mask:
                output_filename = f"{out_stamp}{time_info}_{band_str}-{clip_str}_cloudonly.tif"
            else:
                output_filename = f"{out_stamp}{time_info}_{band_str}-{clip_str}.tif"
            
            output_file = os.path.join(output_dir, output_filename)
            
            # 7. 写入多波段TIFF文件
            if bands:
                processor.write_tiff2(output_file, bands, clipped_lon, clipped_lat)
                print(f"  多波段文件输出完成: {os.path.basename(output_file)}")
            else:
                print(f"  错误: 没有成功处理的波段")
        
        print("HDF数据处理完成！")
        return True
        
    except Exception as e:
        print(f"HDF数据处理失败: {e}")
        return False

def get_hdf_params(resolution):
    """根据分辨率获取HDF处理参数"""
    print(f"\n=== HDF {resolution}数据处理参数设置 ===")
    
    # 获取输入文件夹
    input_dir = input("请输入HDF文件所在文件夹路径: ").strip()
    if not os.path.exists(input_dir) or not os.path.isdir(input_dir):
        print("错误: 文件夹不存在或不是目录")
        return None
    
    # 获取地理查找表文件路径
    while True:
        raw_path = input("请输入地理查找表(.raw)文件路径: ").strip()
        if not raw_path.endswith('.raw'):
            print("错误: 文件名必须以 .raw 结尾")
            continue
        if not os.path.exists(raw_path):
            print("错误: 地理查找表文件不存在")
            continue
        break
    
    # 获取输出目录
    output_dir = input("请输入输出目录 (默认: ./output): ").strip()
    if not output_dir:
        output_dir = "./output"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # 获取裁剪范围
    print("裁剪范围选择:")
    print("1. 天空可视化范围 [45,170,0,58]")
    print("2. 中国范围 [73,135,4,54]") 
    print("3. 株洲范围 [110,117,25,29]")
    print("4. 自定义")
    clip_choice = input("请选择裁剪范围 (1-4, 默认1): ").strip()
    
    if clip_choice == '2':
        clip_range = [73,135,4,54]
    elif clip_choice == '3':
        clip_range = [110,117,25,29]
    elif clip_choice == '4':
        try:
            clip_input = input("请输入裁剪范围 [最小经度,最大经度,最小纬度,最大纬度]: ").strip()
            clip_input = clip_input.replace('，', ',')
            clip_range = [float(x.strip()) for x in clip_input.split(',')]
            if len(clip_range) != 4:
                print("错误: 裁剪范围必须包含4个值")
                return None
        except ValueError:
            print("错误: 裁剪范围格式不正确")
            return None
    else:
        clip_range = [45,170,0,58]
    
    # 根据分辨率设置波段范围
    if resolution == "500m":
        max_bands = 1
        default_bands = [1]
    elif resolution == "1km":
        max_bands = 3
        default_bands = [1,2,3]
    elif resolution == "2km":
        max_bands = 8
        default_bands = [1,2,3,4,5,6,7,8]
    else:  # 4km
        max_bands = 15
        default_bands = [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15]
    
    # 获取波段范围
    print(f"波段范围选择（{resolution}有{max_bands}个波段）:")
    while True:
        try:
            band_input = input(f"请输入波段范围 (用逗号分隔，如: 1,2,3): ").strip()
            if not band_input:
                print("错误: 波段范围不能为空")
                continue
            band_input = band_input.replace('，', ',')
            band_range = [int(x.strip()) for x in band_input.split(',')]
            
            if not all(1 <= band <= max_bands for band in band_range):
                print(f"错误: 波段范围必须在1-{max_bands}之间")
                continue
            if len(band_range) == 0:
                print("错误: 至少需要选择一个波段")
                continue
            band_range = list(set(band_range))
            band_range.sort()
            print(f"选择的波段: {band_range}")
            break
        except ValueError:
            print("错误: 波段输入格式不正确，请输入数字，用逗号分隔")
    
    # 获取输出文件名前缀
    out_stamp = input(f"请输入输出文件名前缀 (默认: FY4B-L1-{resolution}-): ").strip()
    if not out_stamp:
        out_stamp = f"FY4B-{resolution}-"
    
    return {
        'input_dir': input_dir,
        'raw_path': raw_path,
        'output_dir': output_dir,
        'clip_range': clip_range,
        'band_range': band_range,
        'out_stamp': out_stamp,
        'resolution': resolution
    }

def main():
    """主函数：获取参数并处理HDF数据"""
    print("=== HDF数据处理 ===")
    
    while True:
        # 选择分辨率
        print("\n请选择分辨率：")
        print("1. 500m分辨率")
        print("2. 1km分辨率")
        print("3. 2km分辨率")
        print("4. 4km分辨率")
        print("5. 退出")
        
        resolution_choice = input("请选择分辨率 (1-5): ").strip()
        
        if resolution_choice == "5":
            print("退出程序")
            return
        elif resolution_choice in ["1", "2", "3", "4"]:
            # 根据选择设置分辨率
            resolution_map = {
                "1": "500m", 
                "2": "1km",
                "3": "2km",
                "4": "4km"
            }
            resolution = resolution_map[resolution_choice]
            
            # 获取参数
            params = get_hdf_params(resolution)
            
            if params:
                # 处理数据
                success = process_hdf_data(params)
                if success:
                    print("数据处理成功完成！")
                else:
                    print("数据处理失败！")
                break
            else:
                print("参数获取失败，请重新选择")
                continue
        else:
            print("错误：请选择1-5之间的数字")
            print("输入错误，请重新选择...")
            continue

if __name__ == "__main__":
    main()
