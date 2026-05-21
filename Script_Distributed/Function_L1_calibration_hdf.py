import h5py
import numpy as np

#辐射定标
def calibration(hdf_path, nom_channel_name, cal_channel_name):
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