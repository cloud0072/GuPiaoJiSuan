"""
股债利差计算
"""

import requests
import time
import os
import json
import pandas as pd
import matplotlib.dates as mdates
import matplotlib.pylab as mpl
import matplotlib.pyplot as plt

from datetime import datetime
from openpyxl import load_workbook

# 获取项目根目录路径
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
OUTPUT_DIR = os.path.join(BASE_DIR, 'output')

mpl.rcParams['font.sans-serif'] = ['FangSong']
mpl.rcParams['axes.unicode_minus'] = False

plt.switch_backend('TkAgg')


def is_footer_row(row):
    """判断是否为包含'数据来源'或网址的页脚行"""
    str_row = row.astype(str)
    return str_row.str.contains('数据来源').any() or str_row.str.contains('www.chinamoney.com.cn').any()


def fetch_all_bond_yield_data():
    """
    获取过去10年的债券收益率数据并合并
    """
    # 基础URL
    base_url = "https://www.chinamoney.com.cn/dqs/rest/cm-u-bk-currency/SddsIntrRateGovYldHisExcel"

    # 创建临时目录存储年度数据
    temp_dir = f"../output/bond_yield"
    if not os.path.exists(temp_dir):
        os.makedirs(temp_dir)

    # 获取当前年份
    current_year = datetime.now().year

    all_dataframes = []

    # 循环获取过去10年的数据
    for i in range(11):
        year = current_year - i
        start_date = f"{year}-01-01"
        end_date = f"{year}-12-31"

        # 构造请求参数
        params = {
            'lang': 'CN',
            'startDate': start_date,
            'endDate': end_date,
            't': int(time.time() * 1000)  # 时间戳(毫秒)
        }

        try:
            print(f"正在获取 {year} 年的数据...")

            # 发送GET请求
            response = requests.post(base_url, params=params)

            # 检查响应状态
            if response.status_code == 200:
                # 保存为临时Excel文件
                temp_filename = f"{temp_dir}/bond_yield_{year}.xlsx"
                with open(temp_filename, 'wb') as f:
                    f.write(response.content)

                # 读取Excel数据
                df = pd.read_excel(temp_filename)

                # 移除包含"数据来源"的行
                df_cleaned = df[~df.apply(is_footer_row, axis=1)]
                all_dataframes.append(df_cleaned)
                print(f"{year} 年数据已获取")
            else:
                print(f"获取 {year} 年数据失败，状态码: {response.status_code}")

        except Exception as e:
            print(f"获取 {year} 年数据时发生错误: {e}")

        # 添加延时，避免请求过于频繁
        time.sleep(1)

    # 合并所有数据
    if all_dataframes:
        combined_df = pd.concat(all_dataframes, ignore_index=True)
        # 保存合并后的数据
        combined_df.to_excel(f"../output/bond_yield_10years.xlsx", index=False)
        print("所有年份数据已合并并保存至 bond_yield_10years.xlsx")

    # 清理临时文件
    for file in os.listdir(temp_dir):
        os.remove(os.path.join(temp_dir, file))
    os.rmdir(temp_dir)

    return all_dataframes


def fetch_index_pe_data(index_code, token="5f77818651b8764f26f4f08847072a32"):
    """
    获取指数PE数据并保存为Excel文件

    Args:
        index_code (str): 指数代码，例如 "000300.SH"
        token (str): API访问令牌
    """
    # 构造API URL
    url = f"https://legulegu.com/api/stockdata/index-basic-pe?indexCode={index_code}&token={token}"
    params = {
        # "indexCode": index_code,
        # "token": token
    }
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36",
        "Cookie": "acw_tc=0bdd343e17656124429147602ed610ddbd1ca2d9247920822a984ccffc8100; LAAA=e0954b09-8c0c-43e3-b2d3-f27e04b99872; JSESSIONID=473B6A0A99D6D09397BF8B116F141ECB"
    }

    try:
        print(f"正在获取指数 {index_code} 的PE数据...")

        # 发送GET请求
        response = requests.get(url, params=params, headers=headers)
        response.raise_for_status()  # 检查HTTP错误

        # 解析JSON数据
        res_data = response.json()

        if not res_data:
            print("未获取到数据")
            return

        data = res_data.get('data')

        # 提取所需字段
        extracted_data = []
        for item in data:
            # 保留毫秒级时间戳
            timestamp = item.get('date')
            add_ttm_pe = item.get('addTtmPe')
            add_lyr_pe = item.get('addLyrPe')

            # 只添加非空数据
            if timestamp is not None and add_ttm_pe is not None and add_lyr_pe is not None:
                extracted_data.append({
                    '日期': datetime.fromtimestamp(timestamp / 1000).strftime('%Y-%m-%d'),
                    '滚动市盈率': add_ttm_pe,
                    '静态市盈率': add_lyr_pe
                })

        if not extracted_data:
            print("未提取到有效数据")
            return

        # 创建DataFrame
        df = pd.DataFrame(extracted_data)

        # 按日期排序
        df = df.sort_values('date')

        # 生成文件名
        filename = f"../output/index_pe_{index_code.replace('.', '_')}.xlsx"

        # 保存为Excel文件
        df.to_excel(filename, index=False)

        print(f"数据已成功保存至: {filename}")
        print(f"共处理 {len(df)} 条记录")

        return df
    except Exception as e:
        print(f"发生错误: {e}")


def apply_range_styles(ws):
    for column in ws.columns:
        ws.column_dimensions[column[0].column_letter].width = 16


def calculate_equity_bond_spread():
    """
    计算股债利差并生成综合指标Excel文件
    """
    try:
        date_col = '日期'
        yield_col = '10年期国债收益率'
        pe_col = '滚动市盈率'

        index_df = pd.read_excel('../data/download_SH510300.xlsx')

        # 读取沪深300 PE数据
        pe_df = pd.read_excel('../output/index_pe_000300_SH.xlsx')
        print(f"PE数据加载完成，共 {len(pe_df)} 条记录")

        # 读取国债收益率数据
        bond_df = pd.read_excel('../output/bond_yield_10years.xlsx')
        print(f"国债收益率数据加载完成，共 {len(bond_df)} 条记录")

        index_df[date_col] = pd.to_datetime(index_df['日期Date'], format='%Y%m%d')
        pe_df[date_col] = pd.to_datetime(pe_df[date_col], errors='coerce')
        bond_df[date_col] = pd.to_datetime(bond_df[date_col], errors='coerce')

        # 合并两个数据集
        merged_df = pd.merge(pe_df, bond_df, on=date_col, how='inner')
        merged_df = pd.merge(merged_df, index_df, on=date_col, how='inner')
        print(f"数据合并完成，共 {len(merged_df)} 条匹配记录")

        if len(merged_df) == 0:
            print("警告: 未找到匹配的日期数据，请检查两个数据集的时间范围")
            return

        # 计算股债利差
        # 股债利差 = 滚动市盈率倒数 - 国债收益率
        merged_df['股债利差'] = 100 / merged_df[pe_col] - merged_df[yield_col]

        # 计算百分位排名
        merged_df['百分位'] = merged_df['股债利差'].rank(pct=True) * 100

        # 只保留指定列
        merged_df = merged_df[[date_col, pe_col, yield_col, '股债利差', '百分位', '收盘Close']].copy()

        # 将日期转换为年月日字符串格式
        merged_df[date_col] = merged_df[date_col].dt.strftime('%Y-%m-%d')

        # 保存结果到Excel文件
        output_file = '../output/equity_bond_spread_analysis.xlsx'
        sheet_name = '股债利差分析'
        merged_df.to_excel(output_file, index=False, sheet_name=sheet_name)

        # 加载工作簿并应用样式
        wb = load_workbook(output_file)
        apply_range_styles(wb[sheet_name])

        # 保存修改后的工作簿
        wb.save(output_file)

        print(f"分析完成，结果已保存至: {output_file}")
        print("\n统计摘要:")
        print(f"数据时间范围: {merged_df[date_col].min()} 至 {merged_df[date_col].max()}")

        # 显示最新几条记录
        print("\n最新数据预览:")
        print(merged_df.tail())

    except FileNotFoundError as e:
        print(f"文件未找到错误: {e}")
    except Exception as e:
        print(f"处理过程中发生错误: {e}")
        import traceback
        traceback.print_exc()


def create_equity_bond_spread_chart(excel_file_path='../output/equity_bond_spread_analysis.xlsx'):
    """
    创建股债利差可视化图表
    """
    try:
        # 读取Excel数据
        df = pd.read_excel(excel_file_path)

        # 确保日期列为datetime类型
        df['日期'] = pd.to_datetime(df['日期'])

        # 按日期排序
        df = df.sort_values('日期')

        # 创建图表和轴
        fig, ax1 = plt.subplots(figsize=(12, 6))

        # 绘制10年期国债收益率（左轴）
        # line1 = ax1.plot(df['日期'], df['10年期国债收益率'],
        #                  color='blue', linewidth=1.5, label='10年期国债收益率')
        # ax1.set_ylabel('10年期国债收益率', color='blue')
        # ax1.tick_params(axis='y', labelcolor='blue')

        # 绘制股债利差（左轴）
        line2 = ax1.plot(df['日期'], df['股债利差'],
                         color='red', linewidth=1.5, label='股债利差')
        ax1.set_ylabel('股债利差', color='black')

        # 创建右轴绘制滚动市盈率
        # ax2 = ax1.twinx()
        # line3 = ax2.plot(df['日期'], df['滚动市盈率'],
        #                  color='green', linewidth=1.5, label='滚动市盈率')
        # ax2.set_ylabel('滚动市盈率', color='green')
        # ax2.tick_params(axis='y', labelcolor='green')

        ax2 = ax1.twinx()
        line4 = ax2.plot(df['日期'], df['收盘Close'], color='green', linewidth=1.5, label='沪深300ETF')
        ax2.set_ylabel('沪深300ETF', color='green')
        ax2.tick_params(axis='y', labelcolor='green')

        # 添加水平参考线（20%, 40%, 60%, 80%分位数）
        percentiles = [20, 40, 60, 80]
        spread_min = df['股债利差'].min()
        spread_max = df['股债利差'].max()
        spread_range = spread_max - spread_min

        for p in percentiles:
            y_value = spread_min + (spread_range * p / 100)
            ax1.axhline(y=y_value, color='gray', linestyle='--', alpha=0.5, linewidth=0.8)
            ax1.text(df['日期'].iloc[0], y_value, f'{p}%',
                     verticalalignment='bottom', fontsize=8, color='gray')

        # 设置X轴格式
        ax1.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
        ax1.xaxis.set_major_locator(mdates.YearLocator())
        plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45)

        # 添加图例
        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')

        # 设置标题和网格
        plt.title('股债利差分析图表', fontsize=16, pad=20)
        # ax1.grid(True, alpha=0.3)

        # 调整布局
        plt.tight_layout()

        # 保存图表
        output_image = '../output/equity_bond_spread_chart.png'
        plt.savefig(output_image, dpi=240, bbox_inches='tight')
        # plt.show()

        print(f"图表已保存至: {output_image}")

    except FileNotFoundError:
        print(f"文件未找到: {excel_file_path}")
        print("请确保已生成股债利差分析Excel文件")
    except Exception as e:
        print(f"生成图表时发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    """
    示例：获取沪深300指数PE数据 乐咕乐股网 https://legulegu.com/stockdata/hs300-ttm-lyr
    """
    #     index_code = "000300.SH"
    #     token = "5f77818651b8764f26f4f08847072a32"
    #     fetch_index_pe_data(index_code, token)
    #     fetch_all_bond_yield_data()
    calculate_equity_bond_spread()
    create_equity_bond_spread_chart()
