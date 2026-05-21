from osgeo import gdal
import numpy as np


# 输出TIF
def write_tiff(out_path, dataset, transform, dtype=gdal.GDT_Float32):
    """
    输出TIFF文件
    :param out_path: 输出文件的路径
    :param dataset: 待输出的数据（可以是单个数组或数组列表）
    :param transform: 坐标转换信息(形式:[左上角经度, 经度分辨率, 旋转角度, 左上角纬度, 旋转角度, 纬度分辨率])
    :param dtype: GDAL数据类型（默认gdal.GDT_Float32）
    :param nodata: 无效值
    :return: None
    """

    # 判断是单波段还是多波段
    if isinstance(dataset, list):
        # 多波段数据
        num_bands = len(dataset)
        height, width = dataset[0].shape
    else:
        # 单波段数据
        num_bands = 1
        height, width = dataset.shape
        dataset = [dataset]  # 转换为列表以便统一处理

    # 创建文件
    driver = gdal.GetDriverByName('GTiff')
    out_ds = driver.Create(out_path, width, height, num_bands, dtype)
    # 设置基本信息
    out_ds.SetGeoTransform(transform)
    out_ds.SetProjection('WGS84')

    nodata=np.nan
    # 写入数据
    for i in range(num_bands):
        band_data = dataset[i]
        out_ds.GetRasterBand(i + 1).WriteArray(band_data)
        out_ds.GetRasterBand(i + 1).SetNoDataValue(nodata)
    out_ds.FlushCache()