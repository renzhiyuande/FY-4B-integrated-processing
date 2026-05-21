import glob
import sys
import os
import re
import numpy as np
from osgeo import gdal
import netCDF4 as nc
from FY4BProcessor import FY4BProcessor

def process_nc_data(params):
    """
    使用FY4BProcessor处理NetCDF数据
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
        out_stamp = params['out_stamp']
        data_type = params.get('data_type', 'CLM')  # CLM或其他
        
        # 地理查找表shape（NC数据通常是4km分辨率）
        glt_shape = (2748, 2748)
        
        print(f"开始处理NetCDF {data_type}数据...")
        time_pattern = r'(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})'
        # 1. 读取地理对照表
        print("读取地理对照表...")
        lon, lat = processor.read_glt(raw_path, glt_shape)
        
        # 2. 处理每个NC文件
        nc_files = glob.glob(os.path.join(input_dir, "*.nc"))
        if not nc_files:
            print(f"在 {input_dir} 中未找到NC文件")
            return False
            
        for nc_file in nc_files:
            print(f"处理文件: {os.path.basename(nc_file)}")
            
            try:
                # 3. 读取NC数据
                with nc.Dataset(nc_file, 'r') as dataset:
                    # 根据数据类型读取对应的变量
                    if data_type not in dataset.variables:
                        print(f"  无法找到{data_type}数据变量")
                        continue
                    
                    NC_name = os.path.basename(nc_file).split('.')[0]
                    match = re.search(time_pattern, NC_name)
                    if match:
                        time_info = ''.join(match.groups())  # 组合成YYYYMMDDHHMMSS格式
                    else:
                        time_info = 'unknown_time'

                    data_var = dataset.variables[data_type]
                    # 读取数据
                    nc_data = data_var[:]
                    
                    # 4. 生成输出文件名
                    clip_str = "[" + ",".join(str(c) for c in clip_range) + "]"                    
                    # 5. 判断是否要制作云掩膜
                    if data_type == "CLM" and params.get("make_cloud_mask", False):
                        # 制作云掩膜
                        print("  制作云掩膜...")
                        clm_data = nc_data.copy()
                        if hasattr(data_var, "filled"):
                            clm_data = data_var.filled(np.nan)
                        mask_data = np.full_like(clm_data, 255, dtype=np.uint8)
                        mask_data[(clm_data == 0)] = 1
                        
                        # 裁剪掩膜
                        mask_clip, mask_lon, mask_lat = processor.clip2_original(
                            mask_data, lon, lat, clip_range
                        )
                    
                        # 输出掩膜文件
                        mask_filename = f"{out_stamp}_{time_info}_{data_type}_{clip_str}_cloud_mask.tif"
                        mask_output_file = os.path.join(output_dir, mask_filename)
                        processor.write_tiff2(mask_output_file, mask_clip, mask_lon, mask_lat, dtype=gdal.GDT_Byte, nodata_value=255)
                        print(f"  云掩膜输出完成: {os.path.basename(mask_output_file)}")
                    else:
                        # 不制作云掩膜，直接处理原始数据
                        # 裁剪原始数据
                        clipped_band, clipped_lon, clipped_lat = processor.clip2_original(
                            nc_data, lon, lat, clip_range
                        )
                        
                        # 输出原始数据文件
                        output_filename = f"{out_stamp}_{time_info}_{data_type}_{clip_str}.tif"
                        output_file = os.path.join(output_dir, output_filename)
                        processor.write_tiff2(output_file, clipped_band, clipped_lon, clipped_lat)
                        print(f"  {data_type}数据处理完成: {os.path.basename(output_file)}")
                    
            except Exception as e:
                print(f"  文件处理失败: {e}")
                continue
        
        print("NetCDF数据处理完成！")
        return True
        
    except Exception as e:
        print(f"NetCDF数据处理失败: {e}")
        return False

def get_nc_params():
    """获取NC处理参数"""
    print("\n=== NetCDF数据处理参数设置 ===")
    
    # 获取输入文件夹
    input_dir = input("请输入NetCDF文件所在文件夹路径: ").strip()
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
    
    # 获取数据类型
    data_type = input("请输入数据类型 (如CLM、CLT等，默认CLM): ").strip()
    if not data_type:
        data_type = "CLM"
    
    # 只有CLM类型才询问是否制作云掩膜
    make_cloud_mask = False
    if data_type == "CLM":
        make_cloud_mask = input("是否要制作云掩膜？(y/n, 默认n): ").strip().lower() in ['y', 'yes', '是']
    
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
    
    # 获取输出文件名前缀
    out_stamp = input("请输入输出文件名前缀 (默认: FY4B-NC-4Km-): ").strip()
    if not out_stamp:
        out_stamp = "FY4B-NC-4Km-"
    
    return {
        'input_dir': input_dir,
        'raw_path': raw_path,
        'output_dir': output_dir,
        'data_type': data_type,
        'clip_range': clip_range,
        'out_stamp': out_stamp,
        'make_cloud_mask': make_cloud_mask # 添加到返回参数中
    }

def main():
    """主函数：获取参数并处理NC数据"""
    print("=== NetCDF数据处理 ===")
    
    # 获取参数
    params = get_nc_params()
    
    if params:
        # 处理数据
        success = process_nc_data(params)
        if success:
            print("数据处理成功完成！")
        else:
            print("数据处理失败！")
    else:
        print("参数获取失败，程序退出")

if __name__ == "__main__":
    main()
