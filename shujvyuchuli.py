import pandas as pd
import matplotlib.pyplot as plt
from docx import Document
from docx.shared import Inches
import os
import warnings
warnings.filterwarnings('ignore')

# ===================== 基础配置 =====================
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
plt.rcParams['axes.unicode_minus'] = False

# ===================== 1. 数据加载与任务1  =====================
# 读取数据
try:
    df = pd.read_csv('超市销售数据分析数据集.csv', encoding='utf-8')
except:
    df = pd.read_csv('超市销售数据分析数据集.csv', encoding='gbk')

# 任务1.1 数据预处理
df['顾客编号'] = df['顾客编号'].fillna('未知顾客')
df = df.dropna(subset=['销售金额', '销售数量', '是否促销', '中类名称', '大类名称', '商品单价'])
df = df[(df['销售金额'] > 0) & (df['销售数量'] > 0)]
df = df.drop_duplicates()
df['销售日期'] = pd.to_datetime(df['销售日期'], format='%Y%m%d', errors='coerce')
df = df.dropna(subset=['销售日期'])
df['月份'] = df['销售日期'].dt.to_period('M')
df['周'] = df['销售日期'].dt.to_period('W-SUN')
df['日期'] = df['销售日期'].dt.date
df['是否促销'] = df['是否促销'].map({'是': 1, '否': 0})
df.to_csv('task1_1.csv', index=False, encoding='utf-8-sig')

# 任务1.2 大类销售金额
task1_2 = df.groupby('大类名称')['销售金额'].sum().reset_index()
task1_2.columns = ['大类名称', '销售金额']
task1_2.to_csv('task1_2.csv', index=False, encoding='utf-8-sig')

# 任务1.3 中类促销/非促销金额
task1_3 = df.pivot_table(
    index='中类名称', columns='是否促销', values='销售金额', aggfunc='sum', fill_value=0
).reset_index()
task1_3.columns = ['中类名称', '非促销销售金额', '促销销售金额']
task1_3.to_csv('task1_3.csv', index=False, encoding='utf-8-sig')

# 任务1.4 生鲜/一般产品每周销售额
fresh_keywords = ['生鲜', '蔬果', '肉禽', '水产', '水果', '蔬菜', '蛋', '奶']
df['商品类型'] = df['大类名称'].apply(
    lambda x: '生鲜类' if any(k in str(x) for k in fresh_keywords) else '一般产品'
)
task1_4 = df.pivot_table(
    index='周', columns='商品类型', values='销售金额', aggfunc='sum', fill_value=0
).reset_index()
task1_4.columns = ['周', '生鲜类销售额', '一般产品销售额']
task1_4.to_csv('task1_4.csv', index=False, encoding='utf-8-sig')

# 任务1.5 顾客每月消费额+消费天数
cust_df = df[df['顾客编号'] != '未知顾客'].copy()
task1_5 = cust_df.groupby(['顾客编号', '月份']).agg(
    月消费额=('销售金额', 'sum'),
    消费天数=('日期', 'nunique')
).reset_index()
task1_5.to_csv('task1_5.csv', index=False, encoding='utf-8-sig')

# ===================== 2. 任务2 可视化实现 =====================
# 任务2.1 生鲜类与一般商品每日销售额对比
daily_sales = df.groupby(['日期', '商品类型'])['销售金额'].sum().unstack(fill_value=0)
plt.figure(figsize=(14, 6))
daily_sales['生鲜类'].plot(label='生鲜类', marker='o', linewidth=2, color='#ff7f0e')
daily_sales['一般产品'].plot(label='一般产品', marker='s', linewidth=2, color='#1f77b4')
plt.title('任务2.1 生鲜类与一般商品每日销售额对比', fontsize=14, fontweight='bold')
plt.xlabel('日期', fontsize=12)
plt.ylabel('销售金额（元）', fontsize=12)
plt.legend(fontsize=11)
plt.grid(alpha=0.3)
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('任务2.1.png', dpi=300, bbox_inches='tight')
plt.close()

# 任务2.2 月度各大类商品销售占比饼图
monthly_cat = df.groupby(['月份', '大类名称'])['销售金额'].sum().unstack(fill_value=0)
first_month = monthly_cat.index[0]
month_data = monthly_cat.loc[first_month][monthly_cat.loc[first_month] > 0]
plt.figure(figsize=(9, 9))
month_data.plot(kind='pie', autopct='%1.1f%%', startangle=90, textprops={'fontsize': 10})
plt.title(f'任务2.2 {first_month} 各大类商品销售额占比', fontsize=14, fontweight='bold')
plt.ylabel('')
plt.tight_layout()
plt.savefig('任务2.2.png', dpi=300, bbox_inches='tight')
plt.close()

# 任务2.3 促销/非促销商品周环比增长率柱状图
week_prom = df.groupby(['周', '是否促销'])['销售金额'].sum().unstack(fill_value=0)
week_growth = week_prom.pct_change().fillna(0) * 100
plt.figure(figsize=(14, 6))
week_growth.plot(kind='bar', ax=plt.gca(), width=0.8)
plt.title('任务2.3 促销/非促销商品周环比增长率', fontsize=14, fontweight='bold')
plt.xlabel('周次', fontsize=12)
plt.ylabel('环比增长率（%）', fontsize=12)
plt.legend(['非促销商品', '促销商品'], fontsize=11)
plt.grid(alpha=0.3, axis='y')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('任务2.3.png', dpi=300, bbox_inches='tight')
plt.close()


