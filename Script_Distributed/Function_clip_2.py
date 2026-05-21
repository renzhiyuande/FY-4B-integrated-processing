import numpy as np

def mask_clip(original_band, original_lon, original_lat, lon_lat_range):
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