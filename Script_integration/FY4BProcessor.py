"""
FY-4B数据处理工具类
整合所有Function功能到一个类中
"""

import numpy as np
from numpy import sqrt
from scipy.interpolate import griddata
from osgeo import gdal, osr
import h5py

class FY4BProcessor:
    """
    FY-4B数据处理工具类
    整合所有Function功能
    """
    
    def __init__(self):
        """初始化处理器"""
        self.version = "1.0.0"
        self.description = "FY-4B数据处理工具类"
    
    # ==================== 地理处理相关方法 ====================
    def read_glt(self, raw_path, shape):
        """
        读取地理对照表
        :param raw_path: 地理查找表的路径
        :param shape: 地理查找表的形状
        :return: 二维数组(lon, lat)
        """
        # 读取二进制数据，将其转换为两个2D数组（经度和纬度）
        with open(raw_path, 'rb') as f:
            raw_data = np.fromfile(f, dtype=np.float64)
        raw_lat = raw_data[::2].reshape(shape)
        raw_lon = raw_data[1::2].reshape(shape)
        
        # 数据验证
        raw_lat[(raw_lat < -90.0) | (raw_lat > 90.0)] = np.nan
        raw_lon[(raw_lon < -180.0) | (raw_lon > 180.0)] = np.nan

        return raw_lon, raw_lat
    
    def clip1_Rectangular(self, original_band, original_lon, original_lat, lon_lat_range):
        """
        裁剪, 矩形裁剪, 基于经纬度范围的裁剪并进行重组
        :param original_band: 原始数据集
        :param original_lon: 对应的经度矩阵
        :param original_lat: 对应的纬度矩阵
        :param lon_lat_range: 经纬度范围, 默认为中国区域(形式:[lon_min, lon_max, lat_min, lat_max])
        :return: 裁剪并重组好的数据集, 包括(band, lon, lat)
        """
        lon_min, lon_max, lat_min, lat_max = lon_lat_range
        # 获取经纬度范围内的掩码
        mask = (original_lon >= lon_min) & (original_lon <= lon_max) & (original_lat >= lat_min) & (original_lat <= lat_max)
        valid_lon = original_lon[mask]
        valid_lat = original_lat[mask]
        valid_band = original_band[mask]
        valid_num = np.sum(mask)
        valid_num_sqrt = int(sqrt(valid_num))
        
        # 重组数据
        reform_lon = valid_lon[:valid_num_sqrt ** 2].reshape(valid_num_sqrt, valid_num_sqrt)
        reform_lat = valid_lat[:valid_num_sqrt ** 2].reshape(valid_num_sqrt, valid_num_sqrt)
        reform_band = valid_band[:valid_num_sqrt ** 2].reshape(valid_num_sqrt, valid_num_sqrt)

        return reform_band, reform_lon, reform_lat
    # GLT校正
    def clip1_glt_warp(self, original_dataset, original_lon, original_lat, out_res, method='nearest'):
        """
        基于地理查找表的校正
        :param original_dataset: 待校正的数据
        :param original_lon: 原始数据的经度
        :param original_lat: 原始数据的纬度
        :param out_res: 输出数据的分辨率
        :param method: 插值方法, 默认为最近邻插值('linear', 'nearest', 'cubic')
        :return: 校正后的数据
        """
        # 校正数据的最大最小经纬度
        lon_min, lon_max = np.nanmin(original_lon), np.nanmax(original_lon)
        lat_min, lat_max = np.nanmin(original_lat), np.nanmax(original_lat)

        # 生成目标数据的经纬度矩阵
        grid_lon, grid_lat = np.meshgrid(
            np.arange(lon_min, lon_max, out_res),
            np.arange(lat_max, lat_min, -out_res),
        )

        # 插值
        interp_dataset = griddata(
            (original_lon.ravel(), original_lat.ravel()),
            original_dataset.ravel(),
            (grid_lon, grid_lat),
            method=method,
            fill_value=np.nan,
        )

        return interp_dataset
    
    def clip2_original(self, original_band, original_lon, original_lat, lon_lat_range):
        """
        裁剪出经纬度范围内的最小外接矩形区域，输出shape会变小
        :param original_band: 原始数据集
        :param original_lon: 原始的经度矩阵
        :param original_lat: 原始的纬度矩阵
        :param lon_lat_range: 经纬度范围 [lon_min, lon_max, lat_min, lat_max]
        :return: 裁剪后的 band, lon, lat（shape一致，且为最小外接矩形）
        """
        lon_min, lon_max, lat_min, lat_max = lon_lat_range
        mask = (original_lon >= lon_min) & (original_lon <= lon_max) & (original_lat >= lat_min) & (original_lat <= lat_max)
        if not np.any(mask):
            raise ValueError("裁剪范围内没有有效像元")
        rows, cols = np.where(mask)
        row_min, row_max = rows.min(), rows.max()
        col_min, col_max = cols.min(), cols.max()
        # 裁剪出最小外接矩形
        clipped_band = original_band[row_min:row_max+1, col_min:col_max+1]
        clipped_lon = original_lon[row_min:row_max+1, col_min:col_max+1]
        clipped_lat = original_lat[row_min:row_max+1, col_min:col_max+1]
        # 对范围外的像元设为nan
        sub_mask = mask[row_min:row_max+1, col_min:col_max+1]
        clipped_band = np.where(sub_mask, clipped_band, np.nan)
        clipped_lon = np.where(sub_mask, clipped_lon, np.nan)
        clipped_lat = np.where(sub_mask, clipped_lat, np.nan)
        return clipped_band, clipped_lon, clipped_lat 
    
    # ==================== 数据写入相关方法 ====================
    def write_tiff1(self, out_path, dataset, transform, dtype=gdal.GDT_Float32):
        """
        输出TIFF文件
        :param out_path: 输出文件的路径
        :param dataset: 待输出的数据（可以是单个数组或数组列表）
        :param transform: 坐标转换信息
        :param dtype: GDAL数据类型（默认gdal.GDT_Float32）
        :return: None
        """
        # 判断是单波段还是多波段
        if isinstance(dataset, list):
            num_bands = len(dataset)
            height, width = dataset[0].shape
        else:
            num_bands = 1
            height, width = dataset.shape
            dataset = [dataset]

        # 创建文件
        driver = gdal.GetDriverByName('GTiff')
        out_ds = driver.Create(out_path, width, height, num_bands, dtype)
        
        # 设置基本信息
        out_ds.SetGeoTransform(transform)
        out_ds.SetProjection('WGS84')

        nodata = np.nan
        # 写入数据
        for i in range(num_bands):
            band_data = dataset[i]
            out_ds.GetRasterBand(i + 1).WriteArray(band_data)
            out_ds.GetRasterBand(i + 1).SetNoDataValue(nodata)
        out_ds.FlushCache()
    
    #生成仿射变换参数
    def calc_transform(self, lon, lat):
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

    def write_tiff2(self, out_path, data, lon, lat, dtype=gdal.GDT_Float32, nodata_value=np.nan):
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

        transform = self.calc_transform(lon, lat)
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
    
    # ==================== 辐射定标相关方法 ====================
    def calibration(self, hdf_path, nom_channel_name, cal_channel_name):
        """
        获取FY4B数据集并对其进行辐射定标
        :param hdf_path: HDF5文件的路径
        :param nom_channel_name: 待定标的数据集名称
        :param cal_channel_name: 用于定标的数据集名称
        :return: 辐射定标后的数据集
        """
        with h5py.File(hdf_path, 'r') as f:
            # 读取数据集
            nom_channel = f['Data'][nom_channel_name][:]
            cal_channel = f['Calibration'][cal_channel_name][:]

            # 读取数据集属性
            nom_min, nom_max = f['Data'][nom_channel_name].attrs['valid_range']
            cal_min, cal_max = f['Calibration'][cal_channel_name].attrs['valid_range']
            nom_fill_value = f['Data'][nom_channel_name].attrs['FillValue'][0]
            cal_fill_value = f['Calibration'][cal_channel_name].attrs['FillValue'][0]

        # 数据集掩码和填充值预准备
        nom_mask = (nom_channel > nom_min) & (nom_channel < nom_max) & (nom_channel != nom_fill_value)
        cal_mask = (cal_channel > cal_min) | (cal_channel < cal_max)
        cal_channel[cal_channel == cal_fill_value] = int(cal_min - 10)

        # 辐射定标
        target_channel = np.zeros_like(nom_channel, dtype=np.float32)
        target_channel[nom_mask] = cal_channel[cal_mask][nom_channel[nom_mask]]

        # 无效值处理(包括不在范围及填充值)
        target_channel[~nom_mask] = np.nan
        target_channel[target_channel == int(cal_min - 10)] = np.nan

        return target_channel
