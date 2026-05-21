from osgeo import gdal, osr
import numpy as np
#生成仿射变换参数
def calc_transform(lon, lat):
    """
    根据经纬度矩阵自动推算仿射变换参数（假设规则网格）。
    :param lon: 经度矩阵
    :param lat: 纬度矩阵
    :return: transform元组
    """
    lon_min = np.nanmin(lon)
    lon_max = np.nanmax(lon)
    lat_min = np.nanmin(lat)
    lat_max = np.nanmax(lat)
    width = lon.shape[1]
    height = lat.shape[0]
    x_res = (lon_max - lon_min) / (width - 1)
    y_res = (lat_max - lat_min) / (height - 1)
    # 仿射变换参数: 左上角经度, 经度分辨率, 0, 左上角纬度, 0, 负的纬度分辨率
    transform = (lon_min, x_res, 0, lat_max, 0, -abs(y_res))
    return transform

def write_tiff_with_lonlat(out_path, data, lon, lat, dtype=gdal.GDT_Float32, nodata_value=np.nan):
    """
    根据经纬度自动推算transform并写GeoTIFF，支持单波段和多波段
    :param out_path: 输出文件路径
    :param data: 数据数组（2D单波段，或3D多波段，或list）
    :param lon: 经度矩阵（2D，与单波段数据同shape，或与每个波段同shape）
    :param lat: 纬度矩阵（2D，与单波段数据同shape，或与每个波段同shape）
    :param dtype: GDAL数据类型
    :param nodata_value: 无效值
    :return: None
    """
    # 判断单波段还是多波段
    if isinstance(data, list):
        bands = data
    elif isinstance(data, np.ndarray) and data.ndim == 3:
        bands = [data[i, :, :] for i in range(data.shape[0])]
    else:
        bands = [data]

    # 检查经纬度shape
    for band in bands:
        assert band.shape == lon.shape == lat.shape, "数据和经纬度shape必须一致"

    transform = calc_transform(lon, lat)
    driver = gdal.GetDriverByName('GTiff')
    out_ds = driver.Create(out_path, lon.shape[1], lat.shape[0], len(bands), dtype)
    out_ds.SetGeoTransform(transform)
    # 设置WGS84投影
    srs = osr.SpatialReference()
    srs.SetWellKnownGeogCS('WGS84')
    out_ds.SetProjection(srs.ExportToWkt())
    # 写入每个波段
    for i, band_data in enumerate(bands):
        band_data = np.where(np.isnan(band_data), nodata_value, band_data)
        out_ds.GetRasterBand(i + 1).WriteArray(band_data)
        out_ds.GetRasterBand(i + 1).SetNoDataValue(nodata_value)
    out_ds.FlushCache() 