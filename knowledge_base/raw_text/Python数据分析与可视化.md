# Python数据分析与可视化

## 概述

数据分析是从原始数据中提取有价值信息的过程，而可视化则是将分析结果以图形方式直观呈现的技术。Python凭借其丰富的生态系统（NumPy、Pandas、Matplotlib、Seaborn等），已成为数据科学领域最受欢迎的编程语言。从数据清洗到特征工程，从统计分析到可视化呈现，Python提供了一站式的解决方案。

> 数据分析的核心不在于工具，而在于思维——提出正确的问题，选择合适的方法，得出可靠的结论。

## 学习目标

1. 掌握NumPy的核心数据结构ndarray及其广播、向量化运算机制
2. 熟练使用Pandas进行数据读取、清洗、变换和聚合操作
3. 掌握Matplotlib的多种图表类型与自定义技巧
4. 使用Seaborn快速创建专业级统计图表
5. 掌握数据清洗与特征工程的实战方法

---

## 一、NumPy核心

### 1.1 概念定义

NumPy（Numerical Python）是Python科学计算的基础库，其核心是**ndarray**——一个高效的多维数组对象。与Python原生列表相比，ndarray具有固定类型、连续内存布局和向量化运算等优势，在大规模数值计算中性能可提升数十倍。

### 1.2 ndarray基础

```python
import numpy as np

# 创建ndarray的多种方式
print("=== ndarray创建 ===")

# 从列表创建
arr1 = np.array([1, 2, 3, 4, 5])
print(f"一维数组: {arr1}, dtype: {arr1.dtype}")

arr2 = np.array([[1, 2, 3], [4, 5, 6]])
print(f"二维数组:\n{arr2}, shape: {arr2.shape}")

# 特殊数组创建
zeros = np.zeros((3, 4))
ones = np.ones((2, 3, 2))
arange = np.arange(0, 10, 2)
linspace = np.linspace(0, 1, 5)
random_arr = np.random.randn(3, 3)

print(f"\nzeros(3,4):\n{zeros}")
print(f"arange(0,10,2): {arange}")
print(f"linspace(0,1,5): {linspace}")

# 数组属性
print(f"\n=== 数组属性 ===")
arr = np.random.randn(3, 4, 5)
print(f"ndim: {arr.ndim}")
print(f"shape: {arr.shape}")
print(f"size: {arr.size}")
print(f"dtype: {arr.dtype}")
print(f"itemsize: {arr.itemsize} bytes")
print(f"nbytes: {arr.nbytes} bytes")

# 数据类型转换
int_arr = np.array([1, 2, 3], dtype=np.int32)
float_arr = int_arr.astype(np.float64)
print(f"\n类型转换: {int_arr.dtype} → {float_arr.dtype}")
```

### 1.3 广播机制

广播（Broadcasting）是NumPy处理不同形状数组间运算的机制，它无需复制数据即可实现向量化运算。

**广播规则**：
1. 如果两个数组的维度不同，较小维度数组的形状在左侧补1
2. 如果两个数组在某个维度上大小不同，大小为1的维度会被拉伸
3. 如果两个数组在某个维度上大小既不相同也不为1，则报错

```python
import numpy as np

print("=== 广播机制 ===")

# 标量与数组
a = np.array([1, 2, 3])
print(f"标量广播: {a} + 10 = {a + 10}")

# 一维数组与二维数组
b = np.array([[1, 2, 3], [4, 5, 6]])
c = np.array([10, 20, 30])
print(f"\n一维与二维广播:")
print(f"b shape: {b.shape}, c shape: {c.shape}")
print(f"b + c =\n{b + c}")

# 列向量与行向量
col = np.array([[1], [2], [3]])  # shape (3, 1)
row = np.array([10, 20, 30])     # shape (3,)
print(f"\ncol shape: {col.shape}, row shape: {row.shape}")
print(f"col + row =\n{col + row}")

# 广播的实际应用：数据标准化
data = np.random.randn(100, 5)  # 100个样本，5个特征
mean = data.mean(axis=0)         # 每个特征的均值
std = data.std(axis=0)           # 每个特征的标准差
normalized = (data - mean) / std  # 广播实现标准化
print(f"\n数据标准化:")
print(f"  原始数据均值: {data.mean(axis=0).round(2)}")
print(f"  标准化后均值: {normalized.mean(axis=0).round(10)}")
print(f"  标准化后标准差: {normalized.std(axis=0).round(10)}")

# 广播错误示例
try:
    a = np.array([1, 2, 3])      # shape (3,)
    b = np.array([1, 2])          # shape (2,)
    result = a + b
except ValueError as e:
    print(f"\n广播错误: {e}")
```

### 1.4 向量化运算

向量化运算是NumPy性能优势的核心——用数组级操作替代Python循环。

```python
import numpy as np
import time

print("=== 向量化运算 vs 循环 ===")

# 性能对比：计算100万个数的平方
size = 1_000_000
data = np.random.randn(size)

start = time.time()
result_loop = [x ** 2 for x in data]
time_loop = time.time() - start

start = time.time()
result_vectorized = data ** 2
time_vectorized = time.time() - start

print(f"Python循环: {time_loop:.4f}秒")
print(f"NumPy向量化: {time_vectorized:.4f}秒")
print(f"加速比: {time_loop / time_vectorized:.1f}x")

# 通用函数（ufunc）
print("\n=== 通用函数 ===")
arr = np.array([1, 4, 9, 16, 25])
print(f"sqrt: {np.sqrt(arr)}")
print(f"exp:  {np.exp(arr[:3])}")
print(f"log:  {np.log(arr)}")
print(f"abs:  {np.abs(np.array([-1, -2, 3]))}")

# 聚合运算
print("\n=== 聚合运算 ===")
matrix = np.random.randn(5, 4)
print(f"矩阵:\n{matrix.round(2)}")
print(f"全局求和: {matrix.sum():.4f}")
print(f"按列求和: {matrix.sum(axis=0).round(2)}")
print(f"按行求和: {matrix.sum(axis=1).round(2)}")
print(f"累积求和(axis=0):\n{matrix.cumsum(axis=0).round(2)}")

# 布尔运算与掩码
print("\n=== 布尔运算与掩码 ===")
data = np.random.randn(10)
print(f"数据: {data.round(2)}")
mask = data > 0
print(f"正数掩码: {mask}")
print(f"正数个数: {mask.sum()}")
print(f"正数比例: {mask.mean():.2%}")
print(f"正数值: {data[mask].round(2)}")

# where条件运算
result = np.where(data > 0, "正", "负")
print(f"条件标记: {result}")
```

### 1.5 常见误区

- **误区一**：认为NumPy数组可以像Python列表一样混合类型。ndarray是同构的，所有元素类型必须相同，混合类型会自动向上转型。
- **误区二**：忽略视图与副本的区别。切片操作返回视图（共享内存），修改视图会影响原数组；需要副本时使用`.copy()`。
- **误区三**：在循环中逐元素操作。应尽量使用向量化运算，避免Python层面的循环。

---

## 二、Pandas数据处理

### 2.1 概念定义

Pandas是Python中最流行的数据分析库，核心数据结构是**Series**（一维带标签数组）和**DataFrame**（二维表格数据结构）。Pandas提供了数据读取、清洗、变换、聚合、合并等全流程数据处理能力。

### 2.2 DataFrame与Series

```python
import pandas as pd
import numpy as np

print("=== DataFrame创建 ===")

# 从字典创建
students = pd.DataFrame({
    '姓名': ['张三', '李四', '王五', '赵六', '钱七'],
    '年龄': [20, 22, 21, 23, 20],
    '数学': [85, 92, 78, 95, 88],
    '英语': [90, 85, 92, 78, 95],
    '专业': ['计算机', '数学', '物理', '计算机', '数学']
})

print(students)
print(f"\nshape: {students.shape}")
print(f"columns: {list(students.columns)}")
print(f"dtypes:\n{students.dtypes}")

# 基本信息查看
print(f"\n=== 基本信息查看 ===")
print(f"前3行:\n{students.head(3)}")
print(f"\n描述统计:\n{students.describe()}")
print(f"\n数据信息:")
students.info()

# Series操作
print(f"\n=== Series操作 ===")
ages = students['年龄']
print(f"年龄Series:\n{ages}")
print(f"值: {ages.values}")
print(f"索引: {ages.index}")
print(f"统计: 均值={ages.mean()}, 中位数={ages.median()}, 众数={ages.mode().values}")
```

### 2.3 数据选择与过滤

```python
import pandas as pd
import numpy as np

students = pd.DataFrame({
    '姓名': ['张三', '李四', '王五', '赵六', '钱七'],
    '年龄': [20, 22, 21, 23, 20],
    '数学': [85, 92, 78, 95, 88],
    '英语': [90, 85, 92, 78, 95],
    '专业': ['计算机', '数学', '物理', '计算机', '数学']
})

print("=== 数据选择 ===")

# 列选择
print(f"单列:\n{students['姓名']}")
print(f"\n多列:\n{students[['姓名', '数学']]}")

# loc与iloc
print(f"\nloc（标签索引）:\n{students.loc[0:2, '姓名':'数学']}")
print(f"\niloc（位置索引）:\n{students.iloc[0:3, 0:3]}")

# 条件过滤
print(f"\n=== 条件过滤 ===")
cs_students = students[students['专业'] == '计算机']
print(f"计算机专业:\n{cs_students}")

high_math = students[students['数学'] >= 90]
print(f"\n数学>=90:\n{high_math}")

complex_filter = students[(students['数学'] >= 85) & (students['英语'] >= 85)]
print(f"\n数学和英语都>=85:\n{complex_filter}")

# query方法
result = students.query("数学 > 85 and 专业 == '计算机'")
print(f"\nquery查询:\n{result}")
```

### 2.4 分组聚合

```python
import pandas as pd
import numpy as np

print("=== 分组聚合 ===")

# 创建销售数据
np.random.seed(42)
sales = pd.DataFrame({
    '日期': pd.date_range('2024-01-01', periods=100, freq='D'),
    '地区': np.random.choice(['华东', '华南', '华北', '西南'], 100),
    '产品': np.random.choice(['手机', '电脑', '平板'], 100),
    '销售额': np.random.uniform(1000, 10000, 100).round(2),
    '数量': np.random.randint(1, 20, 100)
})
sales['月份'] = sales['日期'].dt.month

print(f"数据预览:\n{sales.head()}")

# 基本分组
print(f"\n--- 按地区分组 ---")
region_stats = sales.groupby('地区')['销售额'].agg(['mean', 'sum', 'count', 'std'])
print(region_stats.round(2))

# 多列聚合
print(f"\n--- 多列多函数聚合 ---")
multi_agg = sales.groupby('地区').agg({
    '销售额': ['mean', 'sum', 'max'],
    '数量': ['mean', 'sum']
})
print(multi_agg.round(2))

# 自定义聚合函数
print(f"\n--- 自定义聚合 ---")
def range_val(x):
    return x.max() - x.min()

custom_agg = sales.groupby('产品')['销售额'].agg(
    均值='mean',
    总额='sum',
    极差=range_val,
    中位数='median'
)
print(custom_agg.round(2))

# 多级分组
print(f"\n--- 多级分组 ---")
multi_group = sales.groupby(['地区', '产品'])['销售额'].mean().unstack()
print(multi_group.round(2))

# transform：保持原DataFrame形状
print(f"\n--- transform ---")
sales['地区平均销售额'] = sales.groupby('地区')['销售额'].transform('mean')
sales['与地区均值差异'] = sales['销售额'] - sales['地区平均销售额']
print(sales[['地区', '销售额', '地区平均销售额', '与地区均值差异']].head(10).round(2))
```

### 2.5 合并连接

```python
import pandas as pd

print("=== 合并连接 ===")

# 学生表
students = pd.DataFrame({
    '学号': ['S001', 'S002', 'S003', 'S004'],
    '姓名': ['张三', '李四', '王五', '赵六'],
    '班级': ['A班', 'A班', 'B班', 'B班']
})

# 成绩表
scores = pd.DataFrame({
    '学号': ['S001', 'S002', 'S003', 'S005'],
    '科目': ['数学', '数学', '数学', '数学'],
    '成绩': [85, 92, 78, 88]
})

# inner join
print("Inner Join:")
print(pd.merge(students, scores, on='学号', how='inner'))

# left join
print("\nLeft Join:")
print(pd.merge(students, scores, on='学号', how='left'))

# right join
print("\nRight Join:")
print(pd.merge(students, scores, on='学号', how='right'))

# outer join
print("\nOuter Join:")
print(pd.merge(students, scores, on='学号', how='outer'))

# concat纵向拼接
df1 = pd.DataFrame({'A': [1, 2], 'B': [3, 4]})
df2 = pd.DataFrame({'A': [5, 6], 'B': [7, 8]})
print("\n纵向拼接:")
print(pd.concat([df1, df2], ignore_index=True))

# concat横向拼接
df3 = pd.DataFrame({'C': [10, 20], 'D': [30, 40]})
print("\n横向拼接:")
print(pd.concat([df1, df3], axis=1))
```

### 2.6 常见误区

- **误区一**：链式索引赋值（如`df[df['A']>0]['B'] = 1`）可能不生效。应使用`.loc`进行条件赋值：`df.loc[df['A']>0, 'B'] = 1`。
- **误区二**：混淆`merge`的`on`参数和`left_on/right_on`。当两表列名不同时，必须使用`left_on`和`right_on`。
- **误区三**：在循环中逐行处理DataFrame。应使用向量化操作或`apply`方法。

---

## 三、Matplotlib可视化

### 3.1 概念定义

Matplotlib是Python最基础的可视化库，提供了从简单折线图到复杂子图布局的全套绘图功能。它采用面向对象的设计，核心概念是**Figure**（画布）和**Axes**（坐标系）。

### 3.2 折线图与散点图

```python
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# 折线图：多系列对比
fig, ax = plt.subplots(figsize=(10, 6))

months = ['1月', '2月', '3月', '4月', '5月', '6月',
          '7月', '8月', '9月', '10月', '11月', '12月']
sales_A = [120, 135, 148, 162, 155, 170, 185, 198, 210, 195, 225, 250]
sales_B = [95, 110, 125, 130, 140, 155, 160, 175, 180, 170, 200, 220]

ax.plot(months, sales_A, 'o-', color='#2196F3', linewidth=2,
        markersize=6, label='产品A')
ax.plot(months, sales_B, 's--', color='#FF5722', linewidth=2,
        markersize=6, label='产品B')

ax.fill_between(months, sales_A, alpha=0.1, color='#2196F3')
ax.fill_between(months, sales_B, alpha=0.1, color='#FF5722')

ax.set_title('月度销售额趋势对比', fontsize=16, fontweight='bold')
ax.set_xlabel('月份', fontsize=12)
ax.set_ylabel('销售额（万元）', fontsize=12)
ax.legend(fontsize=11, loc='upper left')
ax.grid(True, alpha=0.3, linestyle='--')
ax.set_ylim(80, 270)

plt.tight_layout()
plt.savefig('line_chart.png', dpi=150, bbox_inches='tight')
plt.close()
print("折线图已保存")

# 散点图：相关性分析
fig, ax = plt.subplots(figsize=(8, 6))

np.random.seed(42)
study_hours = np.random.uniform(1, 10, 50)
scores = 30 + 6 * study_hours + np.random.normal(0, 8, 50)

scatter = ax.scatter(study_hours, scores, c=study_hours,
                     cmap='RdYlGn', s=80, alpha=0.7, edgecolors='gray')

z = np.polyfit(study_hours, scores, 1)
p = np.poly1d(z)
x_line = np.linspace(1, 10, 100)
ax.plot(x_line, p(x_line), '--', color='red', linewidth=2,
        label=f'趋势线: y={z[0]:.1f}x+{z[1]:.1f}')

ax.set_title('学习时间与考试成绩关系', fontsize=14, fontweight='bold')
ax.set_xlabel('学习时间（小时）', fontsize=12)
ax.set_ylabel('考试成绩', fontsize=12)
ax.legend(fontsize=11)
plt.colorbar(scatter, label='学习时间')

plt.tight_layout()
plt.savefig('scatter_chart.png', dpi=150, bbox_inches='tight')
plt.close()
print("散点图已保存")
```

### 3.3 热力图

```python
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# 相关性热力图
subjects = ['数学', '物理', '化学', '语文', '英语', '生物']
correlation = np.array([
    [1.00, 0.85, 0.72, 0.15, 0.20, 0.65],
    [0.85, 1.00, 0.78, 0.10, 0.18, 0.70],
    [0.72, 0.78, 1.00, 0.12, 0.15, 0.80],
    [0.15, 0.10, 0.12, 1.00, 0.88, 0.20],
    [0.20, 0.18, 0.15, 0.88, 1.00, 0.22],
    [0.65, 0.70, 0.80, 0.20, 0.22, 1.00],
])

fig, ax = plt.subplots(figsize=(8, 6))
im = ax.imshow(correlation, cmap='RdBu_r', vmin=-1, vmax=1)

ax.set_xticks(range(len(subjects)))
ax.set_yticks(range(len(subjects)))
ax.set_xticklabels(subjects, fontsize=11)
ax.set_yticklabels(subjects, fontsize=11)

for i in range(len(subjects)):
    for j in range(len(subjects)):
        color = 'white' if abs(correlation[i, j]) > 0.5 else 'black'
        ax.text(j, i, f'{correlation[i, j]:.2f}',
                ha='center', va='center', color=color, fontsize=10)

ax.set_title('学科成绩相关性热力图', fontsize=14, fontweight='bold')
plt.colorbar(im, label='相关系数')

plt.tight_layout()
plt.savefig('heatmap.png', dpi=150, bbox_inches='tight')
plt.close()
print("热力图已保存")
```

### 3.4 子图布局

```python
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# 子图1: 柱状图
categories = ['A', 'B', 'C', 'D', 'E']
values = [23, 45, 56, 78, 34]
colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
axes[0, 0].bar(categories, values, color=colors, edgecolor='gray', alpha=0.8)
axes[0, 0].set_title('柱状图', fontsize=13, fontweight='bold')
axes[0, 0].set_ylabel('数值')

# 子图2: 饼图
sizes = [35, 25, 20, 15, 5]
labels = ['华东', '华南', '华北', '西南', '其他']
axes[0, 1].pie(sizes, labels=labels, autopct='%1.1f%%',
               colors=colors, startangle=90)
axes[0, 1].set_title('饼图', fontsize=13, fontweight='bold')

# 子图3: 直方图
data = np.random.normal(100, 15, 1000)
axes[1, 0].hist(data, bins=30, color='#4ECDC4', edgecolor='white', alpha=0.7)
axes[1, 0].axvline(data.mean(), color='red', linestyle='--', label=f'均值={data.mean():.1f}')
axes[1, 0].set_title('直方图', fontsize=13, fontweight='bold')
axes[1, 0].legend()

# 子图4: 箱线图
box_data = [np.random.normal(80, 10, 100),
            np.random.normal(75, 15, 100),
            np.random.normal(85, 8, 100)]
axes[1, 1].boxplot(box_data, labels=['A班', 'B班', 'C班'],
                   patch_artist=True,
                   boxprops=dict(facecolor='#45B7D1', alpha=0.7))
axes[1, 1].set_title('箱线图', fontsize=13, fontweight='bold')
axes[1, 1].set_ylabel('成绩')

fig.suptitle('Matplotlib多子图布局', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig('subplots.png', dpi=150, bbox_inches='tight')
plt.close()
print("子图布局已保存")
```

### 3.5 常见误区

- **误区一**：混淆`plt`接口和`ax`接口。`plt.plot()`是函数式接口，`ax.plot()`是面向对象接口，推荐使用后者。
- **误区二**：忘记调用`plt.tight_layout()`。子图之间可能重叠，需要调整布局。
- **误区三**：中文字体显示为方块。需要设置`plt.rcParams['font.sans-serif']`。

---

## 四、Seaborn统计图表

### 4.1 概念定义

Seaborn是基于Matplotlib的高级可视化库，专注于统计图表的绘制。它提供了更简洁的API、更美观的默认样式和更丰富的统计图表类型。

### 4.2 分布图

```python
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

print("=== Seaborn分布图 ===")

# 生成示例数据
np.random.seed(42)
data = pd.DataFrame({
    '成绩': np.concatenate([
        np.random.normal(75, 10, 200),
        np.random.normal(85, 8, 200)
    ]),
    '班级': ['A班'] * 200 + ['B班'] * 200,
    '性别': np.random.choice(['男', '女'], 400)
})

# 直方图+KDE
fig, axes = plt.subplots(1, 3, figsize=(18, 5))

sns.histplot(data=data, x='成绩', kde=True, ax=axes[0], color='steelblue')
axes[0].set_title('成绩分布（直方图+KDE）', fontsize=13)

sns.histplot(data=data, x='成绩', hue='班级', kde=True,
             ax=axes[1], alpha=0.5)
axes[1].set_title('按班级分组的成绩分布', fontsize=13)

sns.kdeplot(data=data, x='成绩', hue='班级', fill=True,
            alpha=0.3, ax=axes[2])
axes[2].set_title('核密度估计图', fontsize=13)

plt.tight_layout()
plt.savefig('seaborn_distribution.png', dpi=150, bbox_inches='tight')
plt.close()
print("分布图已保存")
```

### 4.3 箱线图与分类图

```python
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

np.random.seed(42)
data = pd.DataFrame({
    '成绩': np.concatenate([
        np.random.normal(75, 10, 100),
        np.random.normal(85, 8, 100),
        np.random.normal(70, 12, 100)
    ]),
    '班级': ['A班'] * 100 + ['B班'] * 100 + ['C班'] * 100,
    '性别': np.random.choice(['男', '女'], 300)
})

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# 箱线图
sns.boxplot(data=data, x='班级', y='成绩', ax=axes[0, 0],
            palette='Set2')
axes[0, 0].set_title('箱线图', fontsize=13)

# 小提琴图
sns.violinplot(data=data, x='班级', y='成绩', hue='性别',
               split=True, ax=axes[0, 1], palette='muted')
axes[0, 1].set_title('小提琴图', fontsize=13)

# 条形图（带误差棒）
sns.barplot(data=data, x='班级', y='成绩', hue='性别',
            ax=axes[1, 0], palette='Set3', ci=95)
axes[1, 0].set_title('条形图（95%置信区间）', fontsize=13)

# 点图
sns.pointplot(data=data, x='班级', y='成绩', hue='性别',
              ax=axes[1, 1], palette='Set1', markers=['o', 's'])
axes[1, 1].set_title('点图', fontsize=13)

plt.tight_layout()
plt.savefig('seaborn_categorical.png', dpi=150, bbox_inches='tight')
plt.close()
print("分类图已保存")
```

### 4.4 热力图与聚类图

```python
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# 相关性热力图
np.random.seed(42)
n_features = 8
feature_names = [f'特征{i}' for i in range(1, n_features + 1)]
data = pd.DataFrame(
    np.random.randn(200, n_features),
    columns=feature_names
)
data['特征3'] = data['特征1'] * 0.8 + np.random.randn(200) * 0.3
data['特征5'] = data['特征2'] * 0.6 + np.random.randn(200) * 0.4

corr = data.corr()

fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(corr, annot=True, fmt='.2f', cmap='RdBu_r',
            center=0, square=True, linewidths=0.5,
            ax=ax, vmin=-1, vmax=1)
ax.set_title('特征相关性热力图', fontsize=14, fontweight='bold')

plt.tight_layout()
plt.savefig('seaborn_heatmap.png', dpi=150, bbox_inches='tight')
plt.close()
print("热力图已保存")

# pairplot：多变量关系
sample_data = data[['特征1', '特征2', '特征3', '特征5']].copy()
sample_data['类别'] = np.random.choice(['A', 'B'], 200)

g = sns.pairplot(sample_data, hue='类别', diag_kind='kde',
                 palette='Set1', height=2)
g.fig.suptitle('多变量关系图', y=1.02, fontsize=14)
plt.savefig('seaborn_pairplot.png', dpi=150, bbox_inches='tight')
plt.close()
print("pairplot已保存")
```

### 4.5 常见误区

- **误区一**：认为Seaborn可以完全替代Matplotlib。Seaborn是Matplotlib的高级封装，复杂自定义仍需Matplotlib。
- **误区二**：在小数据集上使用KDE。核密度估计需要足够的数据量才能准确，数据太少会产生误导。
- **误区三**：过度使用颜色。每个图表使用的颜色种类不宜超过7种，否则难以区分。

---

## 五、数据清洗与特征工程

### 5.1 概念定义

数据清洗是处理原始数据中缺失值、异常值和不一致性的过程，是数据分析的第一步。特征工程是从原始数据中构造更有信息量的特征，是机器学习模型性能的关键因素。

> 数据科学家80%的时间花在数据清洗上，20%的时间花在建模上。

### 5.2 缺失值处理

```python
import pandas as pd
import numpy as np

print("=== 缺失值处理 ===")

# 创建含缺失值的数据
df = pd.DataFrame({
    '姓名': ['张三', '李四', '王五', '赵六', '钱七', '孙八'],
    '年龄': [25, np.nan, 30, 28, np.nan, 35],
    '薪资': [8000, 12000, np.nan, 9500, 15000, np.nan],
    '部门': ['技术', '市场', np.nan, '技术', '财务', '市场'],
    '评分': [4.5, np.nan, 3.8, 4.2, np.nan, 4.0]
})

print(f"原始数据:\n{df}")
print(f"\n缺失值统计:\n{df.isnull().sum()}")
print(f"\n缺失比例:\n{(df.isnull().mean() * 100).round(2)}%")

# 方法1：删除缺失值
print(f"\n--- 删除缺失值 ---")
print(f"删除任何含缺失值的行:\n{df.dropna()}")
print(f"\n只删除全为缺失值的行:\n{df.dropna(how='all')}")
print(f"\n删除特定列有缺失的行:\n{df.dropna(subset=['年龄'])}")

# 方法2：填充缺失值
print(f"\n--- 填充缺失值 ---")
df_filled = df.copy()
df_filled['年龄'] = df_filled['年龄'].fillna(df_filled['年龄'].median())
df_filled['薪资'] = df_filled['薪资'].fillna(df_filled['薪资'].mean())
df_filled['部门'] = df_filled['部门'].fillna(df_filled['部门'].mode()[0])
df_filled['评分'] = df_filled['评分'].fillna(df_filled['评分'].interpolate())
print(f"填充后:\n{df_filled}")

# 方法3：分组填充
print(f"\n--- 分组填充 ---")
df_group_fill = df.copy()
df_group_fill['薪资'] = df_group_fill.groupby('部门')['薪资'].transform(
    lambda x: x.fillna(x.mean())
)
print(f"按部门均值填充薪资:\n{df_group_fill}")
```

### 5.3 异常值检测与处理

```python
import pandas as pd
import numpy as np

print("=== 异常值检测 ===")

np.random.seed(42)
data = pd.DataFrame({
    '收入': np.concatenate([
        np.random.normal(10000, 2000, 95),
        [50000, 55000, -5000, -3000, 45000]
    ])
})

# 方法1：IQR法
Q1 = data['收入'].quantile(0.25)
Q3 = data['收入'].quantile(0.75)
IQR = Q3 - Q1
lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR

outliers_iqr = data[(data['收入'] < lower_bound) | (data['收入'] > upper_bound)]
print(f"IQR法:")
print(f"  Q1={Q1:.0f}, Q3={Q3:.0f}, IQR={IQR:.0f}")
print(f"  正常范围: [{lower_bound:.0f}, {upper_bound:.0f}]")
print(f"  异常值数量: {len(outliers_iqr)}")
print(f"  异常值: {outliers_iqr['收入'].values.round(0)}")

# 方法2：Z-score法
from scipy import stats
z_scores = np.abs(stats.zscore(data['收入']))
outliers_zscore = data[z_scores > 3]
print(f"\nZ-score法:")
print(f"  异常值数量: {len(outliers_zscore)}")
print(f"  异常值: {outliers_zscore['收入'].values.round(0)}")

# 异常值处理
data_clean = data.copy()
data_clean.loc[data_clean['收入'] < lower_bound, '收入'] = lower_bound
data_clean.loc[data_clean['收入'] > upper_bound, '收入'] = upper_bound
print(f"\n截断处理后统计:\n{data_clean.describe().round(0)}")
```

### 5.4 标准化与编码

```python
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler, LabelEncoder, OneHotEncoder

print("=== 特征标准化 ===")

data = pd.DataFrame({
    '年龄': [25, 30, 35, 40, 45],
    '收入': [5000, 8000, 12000, 15000, 20000],
    '工龄': [1, 5, 10, 15, 20]
})

# Z-score标准化
scaler = StandardScaler()
data_standardized = pd.DataFrame(
    scaler.fit_transform(data),
    columns=data.columns
)
print(f"Z-score标准化:\n{data_standardized.round(2)}")
print(f"  均值: {data_standardized.mean().round(10).values}")
print(f"  标准差: {data_standardized.std().round(10).values}")

# Min-Max归一化
minmax = MinMaxScaler()
data_normalized = pd.DataFrame(
    minmax.fit_transform(data),
    columns=data.columns
)
print(f"\nMin-Max归一化:\n{data_normalized.round(2)}")
print(f"  最小值: {data_normalized.min().values}")
print(f"  最大值: {data_normalized.max().values}")

print("\n=== 特征编码 ===")

df = pd.DataFrame({
    '颜色': ['红', '蓝', '绿', '红', '蓝'],
    '尺寸': ['S', 'M', 'L', 'M', 'S'],
    '评分': ['低', '中', '高', '高', '低']
})

# Label Encoding（适用于有序类别）
le = LabelEncoder()
df['评分_编码'] = le.fit_transform(df['评分'])
print(f"Label编码:\n{df[['评分', '评分_编码']]}")

# One-Hot Encoding（适用于无序类别）
df_onehot = pd.get_dummies(df['颜色'], prefix='颜色')
print(f"\nOne-Hot编码:\n{df_onehot.astype(int)}")

# 有序编码
size_order = {'S': 1, 'M': 2, 'L': 3}
df['尺寸_编码'] = df['尺寸'].map(size_order)
print(f"\n有序编码:\n{df[['尺寸', '尺寸_编码']]}")
```

### 5.5 特征构造

```python
import pandas as pd
import numpy as np

print("=== 特征构造 ===")

# 时间特征提取
df = pd.DataFrame({
    '日期时间': pd.date_range('2024-01-01 08:30:00', periods=5, freq='6H'),
    '金额': [100, 250, 180, 320, 90]
})

df['年'] = df['日期时间'].dt.year
df['月'] = df['日期时间'].dt.month
df['日'] = df['日期时间'].dt.day
df['小时'] = df['日期时间'].dt.hour
df['星期几'] = df['日期时间'].dt.dayofweek
df['是否周末'] = df['星期几'].isin([5, 6]).astype(int)
df['时间段'] = pd.cut(df['小时'], bins=[0, 6, 12, 18, 24],
                     labels=['凌晨', '上午', '下午', '晚上'])

print(f"时间特征:\n{df}")

# 数值特征变换
df['金额_log'] = np.log1p(df['金额'])
df['金额_sqrt'] = np.sqrt(df['金额'])
df['金额_二进制位'] = df['金额'].apply(lambda x: bin(int(x)).count('1'))

print(f"\n数值变换:\n{df[['金额', '金额_log', '金额_sqrt', '金额_二进制位']].round(2)}")

# 交互特征
np.random.seed(42)
df2 = pd.DataFrame({
    '长': np.random.randint(5, 20, 10),
    '宽': np.random.randint(3, 15, 10),
})
df2['面积'] = df2['长'] * df2['宽']
df2['周长'] = 2 * (df2['长'] + df2['宽'])
df2['长宽比'] = df2['长'] / df2['宽']

print(f"\n交互特征:\n{df2.head()}")
```

### 5.6 常见误区

- **误区一**：直接删除所有缺失值。缺失值本身可能包含信息（如用户不愿填写某些字段），应分析缺失原因后再决定处理方式。
- **误区二**：在标准化前不划分训练/测试集。应该在训练集上fit scaler，然后transform测试集，避免数据泄露。
- **误区三**：对无序类别使用Label Encoding。Label Encoding会引入虚假的序关系，无序类别应使用One-Hot Encoding。

---

## 重点难点分析

### 核心难点

1. **广播机制的理解**：不同形状数组间的运算规则需要深入理解，错误的广播会导致隐蔽的Bug
2. **Pandas的链式操作**：多步数据处理流程需要正确理解每步的输入输出类型
3. **可视化设计原则**：选择合适的图表类型、颜色方案和布局需要审美与经验的结合
4. **特征工程的艺术性**：好的特征需要领域知识和创造力，没有万能公式

---

## 知识拓展

### 数据分析工具生态

| 工具 | 用途 | 特点 |
|------|------|------|
| Jupyter Notebook | 交互式分析 | 代码+文档+可视化一体 |
| Plotly | 交互式可视化 | 支持Web交互 |
| Dask | 大规模并行计算 | 兼容Pandas API |
| Polars | 高性能DataFrame | Rust实现，比Pandas快数倍 |
| PyArrow | 列式存储 | 支持零拷贝读取 |

### 大数据场景下的Pandas替代方案

当数据量超过内存时，可以考虑：
- **Dask**：并行计算框架，API兼容Pandas
- **Vaex**：零内存读取，支持十亿级数据
- **Spark DataFrame**：分布式计算，适合集群环境

---

## 学习建议

1. **从真实数据开始**：使用Kaggle数据集，完整经历数据读取→清洗→分析→可视化全流程
2. **掌握向量化思维**：遇到循环时先想能否用NumPy/Pandas向量化操作替代
3. **可视化练习**：每天用Matplotlib/Seaborn画一张图，逐步提升审美和技巧
4. **学习统计基础**：数据分析需要统计学支撑，建议同步学习描述统计和推断统计
5. **关注性能**：大数据场景下注意内存使用和计算效率，学会使用profiling工具
