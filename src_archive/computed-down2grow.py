import numpy as np
import pandas as pd

import matplotlib.dates as mpd
import matplotlib.pylab as mpl
import matplotlib.pyplot as plt

from openpyxl import load_workbook
from openpyxl.styles import PatternFill

mpl.rcParams['font.sans-serif'] = ['FangSong']
mpl.rcParams['axes.unicode_minus'] = False
plt.switch_backend('TkAgg')
pd.set_option('display.max_rows', None)  # 显示所有行
pd.set_option('display.max_columns', None)  # 显示所有列

symbol_list = [
    'SH510050',
    'SH510300',
    'SH510500',
]

year_range = 15  # 时间
# date_type = 'D'  # 日线
# date_type = 'W'  # 周线
date_type = 'ME'  # 月线


def calc(d1, d2):
    return round((d1 - d2) / d2 * 100, 2)

# 计算上涨的月份的百分比
# =COUNTIF(B2:B145,">0")/COUNT(B2:B145)

def apply_cell_styles(ws):
    for column in ws.columns:
        ws.column_dimensions[column[0].column_letter].width = 16

    color_value = 5
    for row in ws.iter_rows(min_row=1, min_col=1):  # 跳过标题行，并从第二列开始
        for cell in row:
            if isinstance(cell.value, (int, float)):
                if color_value <= cell.value:
                    cell.fill = PatternFill(start_color="ff7875", end_color="ff7875", fill_type="solid")  # 红色
                elif -color_value >= cell.value:
                    cell.fill = PatternFill(start_color="95de64", end_color="95de64", fill_type="solid")  # 绿色
                elif color_value > cell.value > 0:
                    cell.fill = PatternFill(start_color="ffccc7", end_color="ffccc7", fill_type="solid")  # 浅红色
                elif -color_value < cell.value < 0:
                    cell.fill = PatternFill(start_color="d9f7be", end_color="d9f7be", fill_type="solid")  # 浅绿色


# 涨跌幅
def calc_month_percent():
    # end_date = pd.Timestamp("2021-12-31")
    end_date = pd.Timestamp.now()
    start_date = end_date - pd.DateOffset(months=year_range * 12)
    aggs = []

    for symbol in symbol_list:
        # symbol = symbol_list[0]
        df = pd.read_excel(f'../data/download_{symbol}.xlsx')
        df['date'] = pd.to_datetime(df['日期Date'], format='%Y%m%d')
        df = df[(df['date'] >= start_date) & (df['date'] <= end_date)]
        df.set_index('date', inplace=True)
        # 按月重采样，获取每月第一个交易日的开盘价和最后一个交易日的收盘价
        agg = df.resample(date_type).agg({
            #     '开盘Open': 'first',
            '收盘Close': 'last'
        })
        # # 计算涨跌幅
        agg[f'{symbol}涨幅'] = calc(agg['收盘Close'], agg['收盘Close'].shift(1))
        aggs.append(agg[[f'{symbol}涨幅']])

    merged_df = pd.concat(aggs, axis=1, join='inner')
    # merged_df['Date'] = [d.strftime('%Y-%m-%d') for d in merged_df.index]
    merged_df.index = merged_df.index.strftime('%Y-%m-%d')

    # 打印结果查看
    # print("月涨跌幅对比:")

    output_path = f'../output/computed_down2grow_percent_{date_type}.xlsx'
    sheet_name = 'percent'
    with pd.ExcelWriter(output_path) as writer:
        # for col in merged_df.columns:
        #     merged_df[col].to_excel(writer, sheet_name=col)
        merged_df.to_excel(writer, sheet_name=sheet_name)

    # 加载工作簿并应用样式
    wb = load_workbook(output_path)

    apply_cell_styles(wb[sheet_name])

    # 保存修改后的工作簿
    wb.save(output_path)


calc_month_percent()
