import os
import sys

# 不在这里导入Read模块，避免自动执行
# 改为在需要时动态导入
#报错提醒
def validate_file_path(filepath):
    """验证文件路径是否存在"""
    if not filepath:
        return False, "文件路径不能为空"
    if not os.path.exists(filepath):
        return False, f"文件不存在: {filepath}"
    if not os.path.isfile(filepath):
        return False, f"路径不是文件: {filepath}"
    return True, "文件路径有效"
def validate_output_dir(output_dir):
    """验证输出目录，不存在则创建"""
    if not output_dir:
        output_dir = "./output"
    
    try:
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            print(f"创建输出目录: {output_dir}")
        return True, output_dir
    except Exception as e:
        return False, f"无法创建输出目录 {output_dir}: {e}"
def get_input_with_validation(prompt, validator=None, error_msg="输入无效，请重新输入"):
    """带验证的输入函数"""
    while True:
        user_input = input(prompt).strip()
        if validator:
            is_valid, msg = validator(user_input)
            if is_valid:
                return user_input
            else:
                print(f"错误: {msg}")
        else:
            if user_input:
                return user_input
            else:
                print(error_msg)
#变量输入
def run_hdf_l1_4km_cloudonly():
    """运行HDF L1 4km云检测处理"""
    print("\n=== HDF L1 4km 云检测数据处理 ===")
    # 获取输入文件夹
    input_dir = get_input_with_validation(
        "请输入HDF文件所在文件夹路径: ",
        lambda x: (True, "有效") if x and os.path.exists(x) and os.path.isdir(x) else (False, "文件夹不存在或不是目录")
    )
    # 获取地理查找表文件路径
    raw_path = get_input_with_validation(
        "请输入地理查找表(.raw)文件路径: ",
        validate_file_path
    )
    # 获取输出目录
    output_dir = input("请输入输出目录 (默认: ./output): ").strip()
    is_valid, result = validate_output_dir(output_dir)
    if not is_valid:
        print(f"错误: {result}")
        return False
    output_dir = result
    # 获取掩膜文件夹
    mask_dir = get_input_with_validation(
        "请输入掩膜文件夹路径: ",
        lambda x: (True, "有效") if x and os.path.exists(x) and os.path.isdir(x) else (False, "文件夹不存在或不是目录")
    )

    # 获取裁剪范围
    print("裁剪范围选择:")
    print("1. 天空可视化范围 [45,170,0,58]")
    print("2. 中国范围 [73,135,4,54]") 
    print("3. 株洲范围 [110,117,25,29]")
    print("4. 自定义")
    while True:
        clip_choice = input("请选择裁剪范围 (1-4, 默认1): ").strip()
        if clip_choice == '2':
            clip_range = [73,135,4,54]
            break
        elif clip_choice == '3':
            clip_range = [110,117,25,29]
            break
        elif clip_choice == '4':
            try:
                clip_input = input("请输入裁剪范围 [最小经度,最大经度,最小纬度,最大纬度]: ").strip()
                if not clip_input:
                    print("错误: 裁剪范围不能为空")
                    continue
                clip_input = clip_input.replace('，', ',')  # 支持中文逗号
                clip_range = [float(x.strip()) for x in clip_input.split(',')]
                if len(clip_range) != 4:
                    print("错误: 裁剪范围必须包含4个值 [最小经度,最大经度,最小纬度,最大纬度]")
                    continue
                # 验证经纬度范围的合理性
                min_lon, max_lon, min_lat, max_lat = clip_range
                if min_lon >= max_lon:
                    print("错误: 最小经度必须小于最大经度")
                    continue
                if min_lat >= max_lat:
                    print("错误: 最小纬度必须小于最大纬度")
                    continue
                if not (-180 <= min_lon <= 180 and -180 <= max_lon <= 180):
                    print("错误: 经度范围必须在-180到180之间")
                    continue
                if not (-90 <= min_lat <= 90 and -90 <= max_lat <= 90):
                    print("错误: 纬度范围必须在-90到90之间")
                    continue
                break
            except ValueError:
                print("错误: 裁剪范围格式不正确，请输入数字，用逗号分隔")
                continue
        elif clip_choice in ['1', '']:
            clip_range = [45,170,0,58]
            break
        else:
            print("错误: 请选择1-4之间的选项")
    # 获取波段范围选择
    print("波段范围选择（有15个波段）:")
    while True:
        try:
            band_input = input("请输入波段范围 (用逗号分隔，如: 1,2,3): ").strip()
            if not band_input:
                print("错误: 波段范围不能为空")
                continue
            # 同时支持中文和英文逗号
            band_input = band_input.replace('，', ',')
            band_range = [int(x.strip()) for x in band_input.split(',')]
            
            # 验证波段范围
            if not all(1 <= band <= 15 for band in band_range):
                print("错误: 波段范围必须在1-15之间")
                continue
            if len(band_range) == 0:
                print("错误: 至少需要选择一个波段")
                continue
            # 去除重复波段
            band_range = list(set(band_range))
            band_range.sort()
            print(f"选择的波段: {band_range}")
            break
        except ValueError:
            print("错误: 波段输入格式不正确，请输入数字，用逗号分隔")
    
    # 获取输出文件名前缀
    while True:
        out_stamp = input("请输入输出文件名前缀 (默认: FY4B-L1-4km-): ").strip()
        if not out_stamp:
            out_stamp = "FY4B-L1-4km-"
            break
        # 检查文件名是否包含非法字符
        import re
        if re.search(r'[<>:"/\\|?*]', out_stamp):
            print("错误: 文件名前缀包含非法字符 < > : \" / \\ | ? *")
            continue
        break
    
    print("\n=== 参数确认 ===")
    print(f"输入文件夹: {input_dir}")
    print(f"地理查找表: {raw_path}")
    print(f"输出目录: {output_dir}")
    print(f"掩膜文件夹: {mask_dir}")
    print(f"裁剪范围: {clip_range}")
    print(f"波段范围: {band_range}")
    print(f"输出前缀: {out_stamp}")
    
    # 返回所有参数
    return {
        'input_dir': input_dir,
        'raw_path': raw_path,
        'output_dir': output_dir,
        'mask_dir': mask_dir,
        'clip_range': clip_range,
        'band_range': band_range,
        'out_stamp': out_stamp
    }

def run_hdf_l1_1km():
    """运行HDF L1 1km处理"""
    print("\n=== HDF L1 1km 处理 ===")
    # 获取输入文件夹
    input_dir = get_input_with_validation(
        "请输入HDF文件所在文件夹路径: ",
        lambda x: (True, "有效") if x and os.path.exists(x) and os.path.isdir(x) else (False, "文件夹不存在或不是目录")
    )
    # 获取地理查找表文件路径
    raw_path = get_input_with_validation(
        "请输入地理查找表(.raw)文件路径: ",
        validate_file_path
    )
    # 获取输出目录
    output_dir = input("请输入输出目录 (默认: ./output): ").strip()
    is_valid, result = validate_output_dir(output_dir)
    if not is_valid:
        print(f"错误: {result}")
        return False
    output_dir = result
    # 获取裁剪范围
    print("裁剪范围选择:")
    print("1. 天空可视化范围 [45,170,0,58]")
    print("2. 中国范围 [73,135,4,54]") 
    print("3. 株洲范围 [110,117,25,29]")
    print("4. 自定义")
    while True:
        clip_choice = input("请选择裁剪范围 (1-4, 默认1): ").strip()
        if clip_choice == '2':
            clip_range = [73,135,4,54]
            break
        elif clip_choice == '3':
            clip_range = [110,117,25,29]
            break
        elif clip_choice == '4':
            try:
                clip_input = input("请输入裁剪范围 [最小经度,最大经度,最小纬度,最大纬度]: ").strip()
                if not clip_input:
                    print("错误: 裁剪范围不能为空")
                    continue
                clip_input = clip_input.replace('，', ',')  # 支持中文逗号
                clip_range = [float(x.strip()) for x in clip_input.split(',')]
                if len(clip_range) != 4:
                    print("错误: 裁剪范围必须包含4个值 [最小经度,最大经度,最小纬度,最大纬度]")
                    continue
                # 验证经纬度范围的合理性
                min_lon, max_lon, min_lat, max_lat = clip_range
                if min_lon >= max_lon:
                    print("错误: 最小经度必须小于最大经度")
                    continue
                if min_lat >= max_lat:
                    print("错误: 最小纬度必须小于最大纬度")
                    continue
                if not (-180 <= min_lon <= 180 and -180 <= max_lon <= 180):
                    print("错误: 经度范围必须在-180到180之间")
                    continue
                if not (-90 <= min_lat <= 90 and -90 <= max_lat <= 90):
                    print("错误: 纬度范围必须在-90到90之间")
                    continue
                break
            except ValueError:
                print("错误: 裁剪范围格式不正确，请输入数字，用逗号分隔")
                continue
        elif clip_choice in ['1', '']:
            clip_range = [45,170,0,58]
            break
        else:
            print("错误: 请选择1-4之间的选项")
    # 获取波段范围选择
    print("波段范围选择（有3个波段）:")
    while True:
        try:
            band_input = input("请输入波段范围 (用逗号分隔，如: 1,2,3): ").strip()
            if not band_input:
                print("错误: 波段范围不能为空")
                continue
            # 同时支持中文和英文逗号
            band_input = band_input.replace('，', ',')
            band_range = [int(x.strip()) for x in band_input.split(',')]
            
            # 验证波段范围
            if not all(1 <= band <= 3 for band in band_range):
                print("错误: 波段范围必须在1-3之间")
                continue
            if len(band_range) == 0:
                print("错误: 至少需要选择一个波段")
                continue
            # 去除重复波段
            band_range = list(set(band_range))
            band_range.sort()
            print(f"选择的波段: {band_range}")
            break
        except ValueError:
            print("错误: 波段输入格式不正确，请输入数字，用逗号分隔")
    
    # 获取输出文件名前缀
    while True:
        out_stamp = input("请输入输出文件名前缀 (默认: FY4B-L1-4km-): ").strip()
        if not out_stamp:
            out_stamp = "FY4B-L1-4km-"
            break
        # 检查文件名是否包含非法字符
        import re
        if re.search(r'[<>:"/\\|?*]', out_stamp):
            print("错误: 文件名前缀包含非法字符 < > : \" / \\ | ? *")
            continue
        break
    
    print("\n=== 参数确认 ===")
    print(f"输入文件夹: {input_dir}")
    print(f"地理查找表: {raw_path}")
    print(f"输出目录: {output_dir}")
    print(f"裁剪范围: {clip_range}")
    print(f"波段范围: {band_range}")
    print(f"输出前缀: {out_stamp}")
    
    # 返回所有参数
    return {
        'input_dir': input_dir,
        'raw_path': raw_path,
        'output_dir': output_dir,
        'clip_range': clip_range,
        'band_range': band_range,
        'out_stamp': out_stamp
    }

def run_nc_clm_4km():
    """运行NetCDF CLM 4km处理"""
    print("\n=== NetCDF CLM 4km 数据处理 ===")
    # 获取输入文件夹
    input_dir = get_input_with_validation(
        "请输入NetCDF文件所在文件夹路径: ",
        lambda x: (True, "有效") if x and os.path.exists(x) and os.path.isdir(x) else (False, "文件夹不存在或不是目录")
    )
    # 获取地理查找表文件路径
    raw_path = get_input_with_validation(
        "请输入地理查找表(.raw)文件路径: ",
        validate_file_path
    )
    # 获取输出目录
    output_dir = input("请输入输出目录 (默认: ./output): ").strip()
    is_valid, result = validate_output_dir(output_dir)
    if not is_valid:
        print(f"错误: {result}")
        return False
    output_dir = result
    # 获取裁剪范围
    print("裁剪范围选择:")
    print("1. 天空可视化范围 [45,170,0,58]")
    print("2. 中国范围 [73,135,4,54]") 
    print("3. 株洲范围 [110,117,25,29]")
    print("4. 自定义")
    while True:
        clip_choice = input("请选择裁剪范围 (1-4, 默认1): ").strip()
        if clip_choice == '2':
            clip_range = [73,135,4,54]
            break
        elif clip_choice == '3':
            clip_range = [110,117,25,29]
            break
        elif clip_choice == '4':
            try:
                clip_input = input("请输入裁剪范围 [最小经度,最大经度,最小纬度,最大纬度]: ").strip()
                if not clip_input:
                    print("错误: 裁剪范围不能为空")
                    continue
                clip_input = clip_input.replace('，', ',')  # 支持中文逗号
                clip_range = [float(x.strip()) for x in clip_input.split(',')]
                if len(clip_range) != 4:
                    print("错误: 裁剪范围必须包含4个值 [最小经度,最大经度,最小纬度,最大纬度]")
                    continue
                # 验证经纬度范围的合理性
                min_lon, max_lon, min_lat, max_lat = clip_range
                if min_lon >= max_lon:
                    print("错误: 最小经度必须小于最大经度")
                    continue
                if min_lat >= max_lat:
                    print("错误: 最小纬度必须小于最大纬度")
                    continue
                if not (-180 <= min_lon <= 180 and -180 <= max_lon <= 180):
                    print("错误: 经度范围必须在-180到180之间")
                    continue
                if not (-90 <= min_lat <= 90 and -90 <= max_lat <= 90):
                    print("错误: 纬度范围必须在-90到90之间")
                    continue
                break
            except ValueError:
                print("错误: 裁剪范围格式不正确，请输入数字，用逗号分隔")
                continue
        elif clip_choice in ['1', '']:
            clip_range = [45,170,0,58]
            break
        else:
            print("错误: 请选择1-4之间的选项")
    # 获取输出文件名前缀
    while True:
        out_stamp = input("请输入输出文件名前缀 (默认: FY4B-CLM-4km-): ").strip()
        if not out_stamp:
            out_stamp = "FY4B-CLM-4km-"
            break
        # 检查文件名是否包含非法字符
        import re
        if re.search(r'[<>:"/\\|?*]', out_stamp):
            print("错误: 文件名前缀包含非法字符 < > : \" / \\ | ? *")
            continue
        break
    
    print("\n=== 参数确认 ===")
    print(f"输入文件夹: {input_dir}")
    print(f"地理查找表: {raw_path}")
    print(f"输出目录: {output_dir}")
    print(f"裁剪范围: {clip_range}")
    print(f"输出前缀: {out_stamp}")
    
    # 返回所有参数
    return {
        'input_dir': input_dir,
        'raw_path': raw_path,
        'output_dir': output_dir,
        'clip_range': clip_range,
        'out_stamp': out_stamp
    }

def run_nc_clT_4km():
    """运行NetCDF CLM 4km处理"""
    print("\n=== NetCDF CLM 4km 数据处理 ===")
    # 获取输入文件夹
    input_dir = get_input_with_validation(
        "请输入NetCDF文件所在文件夹路径: ",
        lambda x: (True, "有效") if x and os.path.exists(x) and os.path.isdir(x) else (False, "文件夹不存在或不是目录")
    )
    # 获取地理查找表文件路径
    raw_path = get_input_with_validation(
        "请输入地理查找表(.raw)文件路径: ",
        validate_file_path
    )
    # 获取输出目录
    output_dir = input("请输入输出目录 (默认: ./output): ").strip()
    is_valid, result = validate_output_dir(output_dir)
    if not is_valid:
        print(f"错误: {result}")
        return False
    output_dir = result
    # 获取裁剪范围
    print("裁剪范围选择:")
    print("1. 天空可视化范围 [45,170,0,58]")
    print("2. 中国范围 [73,135,4,54]")
    print("3. 株洲范围 [110,117,25,29]")
    print("4. 自定义")
    while True:
        clip_choice = input("请选择裁剪范围 (1-4, 默认1): ").strip()
        if clip_choice == '2':
            clip_range = [73, 135, 4, 54]
            break
        elif clip_choice == '3':
            clip_range = [110, 117, 25, 29]
            break
        elif clip_choice == '4':
            try:
                clip_input = input("请输入裁剪范围 [最小经度,最大经度,最小纬度,最大纬度]: ").strip()
                if not clip_input:
                    print("错误: 裁剪范围不能为空")
                    continue
                clip_input = clip_input.replace('，', ',')  # 支持中文逗号
                clip_range = [float(x.strip()) for x in clip_input.split(',')]
                if len(clip_range) != 4:
                    print("错误: 裁剪范围必须包含4个值 [最小经度,最大经度,最小纬度,最大纬度]")
                    continue
                # 验证经纬度范围的合理性
                min_lon, max_lon, min_lat, max_lat = clip_range
                if min_lon >= max_lon:
                    print("错误: 最小经度必须小于最大经度")
                    continue
                if min_lat >= max_lat:
                    print("错误: 最小纬度必须小于最大纬度")
                    continue
                if not (-180 <= min_lon <= 180 and -180 <= max_lon <= 180):
                    print("错误: 经度范围必须在-180到180之间")
                    continue
                if not (-90 <= min_lat <= 90 and -90 <= max_lat <= 90):
                    print("错误: 纬度范围必须在-90到90之间")
                    continue
                break
            except ValueError:
                print("错误: 裁剪范围格式不正确，请输入数字，用逗号分隔")
                continue
        elif clip_choice in ['1', '']:
            clip_range = [45, 170, 0, 58]
            break
        else:
            print("错误: 请选择1-4之间的选项")
    # 获取输出文件名前缀
    while True:
        out_stamp = input("请输入输出文件名前缀 (默认: FY4B-L1-4km-): ").strip()
        if not out_stamp:
            out_stamp = "FY4B-L1-4km-"
            break
        # 检查文件名是否包含非法字符
        import re
        if re.search(r'[<>:"/\\|?*]', out_stamp):
            print("错误: 文件名前缀包含非法字符 < > : \" / \\ | ? *")
            continue
        break

    print("\n=== 参数确认 ===")
    print(f"输入文件夹: {input_dir}")
    print(f"地理查找表: {raw_path}")
    print(f"输出目录: {output_dir}")
    print(f"裁剪范围: {clip_range}")
    print(f"输出前缀: {out_stamp}")

    # 返回所有参数
    return {
        'input_dir': input_dir,
        'raw_path': raw_path,
        'output_dir': output_dir,
        'clip_range': clip_range,
        'out_stamp': out_stamp
    }

def which_run():
    """主函数：让用户选择处理类型"""
    print("=== FY-4B 数据处理工具 ===")
    print("请选择要处理的数据类型：")
    print("1. HDF L1 4km 云检测数据")
    print("2. HDF L1 1km 数据")
    print("3. NetCDF CLM 4km 云掩膜数据")
    print("4. NetCDF CLT 4km 数据")
    print("5. 退出")
    
    while True:
        choice = input("\n请输入选择 (1-5): ").strip()
        
        if choice == '1':
            return run_hdf_l1_4km_cloudonly()
        elif choice == '2':
            return run_hdf_l1_1km()
        elif choice == '3':
            return run_nc_clm_4km()
        elif choice == '4':
            return run_nc_clT_4km()
        elif choice == '5':
            print("退出程序")
            return None
        else:
            print("错误：请输入1-5之间的数字")