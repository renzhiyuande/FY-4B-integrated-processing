#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FY-4B卫星数据处理工具流程图生成器
生成项目整体流程的可视化图表
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import numpy as np

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def create_box(ax, x, y, width, height, text, color, style='round'):
    """创建带文本的方框"""
    if style == 'diamond':
        # 菱形判断框
        diamond = patches.RegularPolygon(
            (x, y), 4, radius=max(width, height)/2,
            orientation=np.pi/4, facecolor=color, 
            edgecolor='black', linewidth=1.5
        )
        ax.add_patch(diamond)
    else:
        # 圆角矩形
        box = FancyBboxPatch(
            (x - width/2, y - height/2), width, height,
            boxstyle="round,pad=0.02",
            facecolor=color, edgecolor='black', linewidth=1.5
        )
        ax.add_patch(box)
    
    ax.text(x, y, text, ha='center', va='center', 
            fontsize=9, weight='bold', wrap=True)

def create_arrow(ax, start_x, start_y, end_x, end_y, text=''):
    """创建箭头连接"""
    ax.annotate('', xy=(end_x, end_y), xytext=(start_x, start_y),
                arrowprops=dict(arrowstyle='->', lw=2, color='black'))
    
    if text:
        mid_x, mid_y = (start_x + end_x) / 2, (start_y + end_y) / 2
        ax.text(mid_x + 0.3, mid_y, text, fontsize=8, 
                bbox=dict(boxstyle="round,pad=0.2", facecolor='white', alpha=0.8))

def draw_complete_flowchart():
    """绘制完整的FY-4B数据处理流程图"""
    fig, ax = plt.subplots(1, 1, figsize=(14, 18))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 28)
    ax.axis('off')
    
    # 定义颜色
    colors = {
        'start_end': '#FF6B6B',      # 红色 - 开始/结束
        'process': '#4ECDC4',        # 青色 - 处理过程
        'decision': '#45B7D1',       # 蓝色 - 判断
        'input_output': '#96CEB4',   # 绿色 - 输入/输出
        'function': '#FFEAA7',       # 黄色 - 功能模块
        'data': '#DDA0DD'            # 紫色 - 数据
    }
    
    # 标题
    ax.text(7, 26.5, 'FY-4B卫星数据处理工具完整流程图', 
            fontsize=16, weight='bold', ha='center')
    
    # 主流程 - 每个框后面直接跟连线
    create_box(ax, 7, 24, 2, 0.6, '程序启动\n(main.py)', colors['start_end'])
    create_arrow(ax, 7, 23.7, 7, 23.3)
    
    create_box(ax, 7, 23, 2, 0.6, '显示功能菜单', colors['process'])
    create_arrow(ax, 7, 22.7, 7, 22.5)
    
    create_box(ax, 7, 22, 2, 0.8, '用户选择功能', colors['decision'], 'diamond')
    # 分支连接
    create_arrow(ax, 6, 21.5, 4.2, 20.8, 'HDF')
    create_arrow(ax, 8, 21.5, 9.8, 20.8, 'NetCDF')
    create_arrow(ax, 7, 21.5, 7, 3, '退出')
    
    # HDF处理分支 (左侧) - 每个框后面直接跟连线
    create_box(ax, 3.5, 20.5, 2.2, 0.6, 'HDF L1级数据处理', colors['function'])
    create_arrow(ax, 3.5, 20.2, 3.5, 19.8)
    
    create_box(ax, 3.5, 19.5, 2, 0.6, '选择分辨率\n500m/1km/2km/4km', colors['input_output'])
    create_arrow(ax, 3.5, 19.2, 3.5, 18.8)
    
    create_box(ax, 3.5, 18.5, 2, 0.6, '设置处理参数', colors['input_output'])
    create_arrow(ax, 3.5, 18.2, 3.5, 17.8)
    
    create_box(ax, 3.5, 17.5, 2, 0.6, '读取地理查找表', colors['process'])
    create_arrow(ax, 3.5, 17.2, 3.5, 16.8)
    
    create_box(ax, 3.5, 16.5, 2, 0.6, '辐射定标处理', colors['function'])
    create_arrow(ax, 3.5, 16.2, 3.5, 15.8)
    
    create_box(ax, 3.5, 15.5, 2, 0.6, '数据裁剪', colors['function'])
    create_arrow(ax, 3.5, 15.2, 3.5, 14.8)
    
    create_box(ax, 3.5, 14.5, 2, 0.8, '是否云处理?', colors['decision'], 'diamond')
    create_arrow(ax, 2.8, 14, 1.8, 13.3, '是')
    create_arrow(ax, 4.2, 14, 5.2, 13.3, '否')
    
    create_box(ax, 1.5, 13, 1.8, 0.6, '应用云掩膜', colors['function'])
    create_arrow(ax, 2.2, 12.7, 5.5, 3.6)
    
    create_box(ax, 5.5, 13, 1.8, 0.6, '直接处理', colors['function'])
    create_arrow(ax, 6.2, 12.7, 6.5, 3.6)
    
    # NetCDF处理分支 (右侧) - 每个框后面直接跟连线
    create_box(ax, 10.5, 20.5, 2.2, 0.6, 'NetCDF产品数据处理', colors['function'])
    create_arrow(ax, 10.5, 20.2, 10.5, 19.8)
    
    create_box(ax, 10.5, 19.5, 2, 0.6, '输入数据类型\nCLM/CLT等', colors['input_output'])
    create_arrow(ax, 10.5, 19.2, 10.5, 18.8)
    
    create_box(ax, 10.5, 18.5, 2, 0.6, '设置处理参数', colors['input_output'])
    create_arrow(ax, 10.5, 18.2, 10.5, 17.8)
    
    create_box(ax, 10.5, 17.5, 2, 0.6, '读取地理查找表', colors['process'])
    create_arrow(ax, 10.5, 17.2, 10.5, 16.8)
    
    create_box(ax, 10.5, 16.5, 2, 0.6, '读取NetCDF数据', colors['process'])
    create_arrow(ax, 10.5, 16.2, 10.5, 15.8)
    
    create_box(ax, 10.5, 15.5, 2, 0.8, '是否制作云掩膜?', colors['decision'], 'diamond')
    create_arrow(ax, 9.8, 15, 8.8, 14.3, '是')
    create_arrow(ax, 11.2, 15, 12.2, 14.3, '否')
    
    create_box(ax, 8.5, 14, 1.8, 0.6, '制作云掩膜', colors['function'])
    create_arrow(ax, 8.8, 13.7, 7.5, 3.6)
    
    create_box(ax, 12.5, 14, 1.8, 0.6, '处理原始数据', colors['function'])
    create_arrow(ax, 12.2, 13.7, 8.5, 3.6)
    
    # 核心处理引擎
    create_box(ax, 7, 3, 3.5, 1, 'FY4BProcessor核心处理引擎\n地理处理·辐射定标·数据裁剪·文件输出', colors['data'])
    create_arrow(ax, 7, 2.5, 7, 2)
    
    # 输出结果
    create_box(ax, 7, 1.5, 2.5, 0.6, '输出GeoTIFF文件', colors['start_end'])
    
    plt.tight_layout()
    plt.savefig('Script integration/fy4b_complete_flowchart.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("FY-4B数据处理工具完整流程图生成完成！")
    print("文件保存为: fy4b_complete_flowchart.png")

if __name__ == "__main__":
    draw_complete_flowchart()