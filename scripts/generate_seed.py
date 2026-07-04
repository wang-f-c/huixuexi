# -*- coding: utf-8 -*-
"""
生成完整的 seed_resources.py，包含34个主题的详细内容。
使用 repr() 确保字符串转义正确。
"""

import json
import os
import sys

TOPICS = [
    "Python基础", "数据结构与算法", "机器学习", "计算机网络", "操作系统",
    "数据库", "Web前端", "深度学习", "信息安全", "软件工程",
    "Java程序设计", "C语言程序设计", "人工智能导论", "数据挖掘", "物联网技术",
    "区块链技术", "移动应用开发", "计算机图形学", "人机交互设计", "网络安全攻防",
    "自然语言处理", "大数据技术", "云计算与微服务", "计算机视觉", "Python数据分析",
    "离散数学", "编译原理", "计算机组成原理",
    "分布式系统", "设计模式", "算法竞赛", "数据可视化", "嵌入式系统", "数字信号处理",
]


def make_doc(title, emoji, goals, overview, core_table, core_explain, code_lang, code_text, notes, tips):
    parts = [
        f"# 📚 {emoji}{title}", "",
        "## 🎯 学习目标", "",
    ]
    for g in goals:
        parts.append(f"- {g}")
    parts += ["", f"## 1. 📖 {title}概述", "", overview, "",
              "## 2. 💡 核心知识", "", core_table, "", core_explain, "",
              f"## 3. 🔑 代码示例", "", f"```{code_lang}", code_text, "```", "",
              "## 4. ⚠️ 注意事项", ""]
    for n in notes:
        parts.append(f"- {n}")
    parts += ["", "## 📝 学习建议", ""]
    for i, t in enumerate(tips, 1):
        parts.append(f"{i}. {t}")
    return "\n".join(parts)


def make_mindmap(title, branches):
    parts = [f"# {title} 思维导图", ""]
    for branch in branches:
        parts.append(branch)
    return "\n".join(parts)


def make_quiz(questions):
    return json.dumps({"questions": questions}, ensure_ascii=False)


def make_code(title, sections):
    parts = [f"# {title} 代码实践", ""]
    for sec in sections:
        parts += [f"## {sec['title']}", "", f"```{sec.get('lang', 'python')}", sec['code'], "```", ""]
        if 'explain' in sec:
            parts += [sec['explain'], ""]
    return "\n".join(parts)


def make_reading(title, intro, books, resources):
    parts = [f"# {title} 拓展阅读", "", "## 1. 学习路线", "", intro, "",
             "## 2. 推荐书籍", ""]
    for i, b in enumerate(books, 1):
        parts.append(f"{i}. **{b['title']}** - {b['desc']}")
    parts += ["", "## 3. 在线资源", ""]
    for r in resources:
        parts.append(f"- {r}")
    return "\n".join(parts)


# ============================================================
# 所有34个主题的详细内容
# ============================================================
D = {}

# 1. Python基础
D["Python基础"] = {
    "doc": make_doc("Python基础", "🐍 ", [
        "掌握Python基本语法和数据类型", "理解控制流、函数和模块的使用",
        "学会面向对象编程的基本思想", "熟悉Python标准库和常用第三方库",
    ], "Python由Guido van Rossum于1991年创建，以简洁优雅的语法和强大的生态系统著称。Python广泛应用于Web开发、数据科学、人工智能、自动化运维等领域，是当今最流行的编程语言之一。Python的设计哲学强调代码可读性，其语法让程序员能用更少的代码表达想法。",
    "| 数据结构 | 有序性 | 可变性 | 重复性 | 典型用途 |\n|---------|--------|--------|--------|----------|\n| List | 有序 | 可变 | 允许 | 序列存储 |\n| Tuple | 有序 | 不可变 | 允许 | 常量序列 |\n| Dict | 有序(Python3.7+) | 可变 | 键唯一 | 键值映射 |\n| Set | 无序 | 可变 | 不允许 | 去重/集合运算 |",
    "Python的核心数据结构各具特色：列表(List)是最常用的序列类型，支持增删改查；元组(Tuple)不可变，适合存储常量数据；字典(Dict)提供高效的键值映射；集合(Set)用于去重和集合运算。选择合适的数据结构是编写高效Python代码的关键。",
    "python",
    "class Student:\n    def __init__(self, name, age):\n        self.name = name\n        self.age = age\n        self.grades = []\n\n    def add_grade(self, grade):\n        self.grades.append(grade)\n\n    def average(self):\n        return sum(self.grades) / len(self.grades) if self.grades else 0\n\ns = Student('张三', 20)\ns.add_grade(85)\ns.add_grade(92)\nprint(f'{s.name}的平均分: {s.average():.1f}')",
    ["Python使用缩进表示代码块，混用空格和Tab会导致错误", "可变默认参数是常见的陷阱，应使用None替代",
     "列表推导式比for循环更Pythonic且通常更快", "注意深拷贝和浅拷贝的区别"],
    ["每天坚持写Python代码，从简单脚本开始逐步提升", "善用Python交互式环境(REPL)快速验证想法",
     "阅读Python官方文档，它是最好的学习资源", "参与开源项目，学习优秀的Python代码风格",
     "掌握虚拟环境和包管理工具(pip/conda)"]),
    "mindmap": make_mindmap("Python基础", [
        "## 数据类型", "### 数字类型", "#### 整数int", "#### 浮点数float",
        "### 序列类型", "#### 字符串str", "#### 列表list", "#### 元组tuple",
        "### 映射类型", "#### 字典dict", "### 集合类型", "#### 集合set", "",
        "## 控制流", "### 条件语句", "#### if-elif-else",
        "### 循环语句", "#### for循环", "#### while循环",
        "### 推导式", "#### 列表推导式", "#### 字典推导式", "",
        "## 函数", "### 函数定义", "#### def关键字", "#### lambda表达式",
        "### 参数类型", "#### 位置参数", "#### 关键字参数", "#### 默认参数", "#### 可变参数", "",
        "## 面向对象", "### 类与对象", "#### __init__构造", "#### 实例方法", "#### 类方法",
        "### 继承", "#### 单继承", "#### 多继承",
        "### 特殊方法", "#### __str__", "#### __iter__"]),
    "quiz": make_quiz([
        {"type": "选择题", "question": "Python中以下哪种数据类型是不可变的？",
         "options": ["A. list", "B. dict", "C. set", "D. tuple"],
         "answer": "D", "explanation": "tuple(元组)是不可变类型，创建后不能修改其元素。"},
        {"type": "填空题", "question": "Python中用于定义函数的关键字是____。",
         "options": [], "answer": "def", "explanation": "def关键字用于定义函数。"},
        {"type": "简答题", "question": "请解释Python中列表和元组的区别。",
         "options": [], "answer": "列表是可变的(mutable)，可以增删改元素；元组是不可变的(immutable)，创建后不能修改。列表用[]定义，元组用()定义。元组由于不可变，可以作为字典的键，且性能略优于列表。", "explanation": "可变性是列表和元组的根本区别。"},
    ]),
    "code": make_code("Python基础", [
        {"title": "1. 数据类型操作", "lang": "python",
         "code": "fruits = ['苹果', '香蕉', '橙子']\nfruits.append('葡萄')\nprint(f'水果列表: {fruits}')\n\nstudent = {'name': '张三', 'age': 20, 'score': 85.5}\nstudent['grade'] = 'A'\nprint(f'学生信息: {student}')\n\nunique_nums = {1, 2, 3, 2, 1}\nprint(f'去重后: {unique_nums}')",
         "explain": "演示了列表的append操作、字典的键值添加和集合的去重特性。"},
        {"title": "2. 文件读写", "lang": "python",
         "code": "with open('data.txt', 'w', encoding='utf-8') as f:\n    f.write('Hello, Python!\\n')\n    f.write('文件操作练习\\n')\n\nwith open('data.txt', 'r', encoding='utf-8') as f:\n    content = f.read()\n    print(content)",
         "explain": "使用with语句自动管理文件资源，确保文件正确关闭。"},
    ]),
    "reading": make_reading("Python基础",
        "Python学习路线建议：基础语法 → 数据结构 → 函数与模块 → 面向对象 → 标准库 → 第三方库 → 项目实战。循序渐进，每个阶段都配合实践项目巩固知识。",
        [{"title": "《Python编程：从入门到实践》", "desc": "适合零基础入门，项目驱动学习"},
         {"title": "《流畅的Python》", "desc": "深入理解Python特性和最佳实践"},
         {"title": "《Python Cookbook》", "desc": "实用技巧合集，解决常见编程问题"}],
        ["Python官方文档：docs.python.org", "Real Python：realpython.com",
         "LeetCode Python练习：leetcode.com", "Python Weekly新闻：pythonweekly.com"]),
}

# 2. 数据结构与算法
D["数据结构与算法"] = {
    "doc": make_doc("数据结构与算法", "🌳 ", [
        "理解时间复杂度和空间复杂度分析方法", "掌握线性结构、树形结构和图结构的特点与操作",
        "学会经典排序和查找算法的原理与实现", "能够根据问题选择合适的数据结构和算法",
    ], "数据结构是计算机存储和组织数据的方式，算法是解决问题的步骤和方法。选择合适的数据结构能让算法更高效，好的算法能充分发挥数据结构的优势。二者相辅相成，是计算机科学的核心基础。",
    "| 复杂度 | 名称 | 示例算法 |\n|--------|------|----------|\n| O(1) | 常数 | 哈希表查找 |\n| O(log n) | 对数 | 二分查找 |\n| O(n) | 线性 | 顺序查找 |\n| O(n log n) | 线性对数 | 归并排序 |\n| O(n²) | 平方 | 冒泡排序 |",
    "算法复杂度分析是评估算法效率的核心工具。时间复杂度描述算法执行时间与输入规模的关系，空间复杂度描述额外空间占用。实际开发中，需要在时间和空间之间做权衡取舍。",
    "python",
    "def quicksort(arr):\n    if len(arr) <= 1:\n        return arr\n    pivot = arr[len(arr) // 2]\n    left = [x for x in arr if x < pivot]\n    middle = [x for x in arr if x == pivot]\n    right = [x for x in arr if x > pivot]\n    return quicksort(left) + middle + quicksort(right)\n\nprint(quicksort([3, 6, 8, 10, 1, 2, 1]))",
    ["数组支持随机访问O(1)，链表插入删除O(1)", "栈是LIFO后进先出，队列是FIFO先进先出",
     "二叉搜索树查找平均O(log n)，最坏O(n)", "哈希表查找平均O(1)，但需要处理冲突"],
    ["先理解每种数据结构的特性再学算法", "手动模拟算法执行过程加深理解",
     "在LeetCode上按专题刷题巩固", "重视时间复杂度分析能力的培养",
     "学习算法设计范式：分治、贪心、动态规划"]),
    "mindmap": make_mindmap("数据结构与算法", [
        "## 线性结构", "### 数组", "#### 一维数组", "#### 多维数组",
        "### 链表", "#### 单链表", "#### 双链表",
        "### 栈和队列", "#### 栈(LIFO)", "#### 队列(FIFO)", "",
        "## 树形结构", "### 二叉树", "#### 二叉搜索树", "#### 平衡树(AVL)",
        "### 堆", "#### 最大堆", "#### 最小堆", "",
        "## 图结构", "### 有向图", "### 无向图", "### 遍历算法", "#### DFS", "#### BFS", "",
        "## 排序算法", "### 比较排序", "#### 快速排序", "#### 归并排序",
        "### 非比较排序", "#### 计数排序", "#### 基数排序"]),
    "quiz": make_quiz([
        {"type": "选择题", "question": "以下哪种排序算法的平均时间复杂度为O(n log n)？",
         "options": ["A. 冒泡排序", "B. 插入排序", "C. 快速排序", "D. 选择排序"],
         "answer": "C", "explanation": "快速排序的平均时间复杂度为O(n log n)，是最高效的比较排序之一。"},
        {"type": "填空题", "question": "栈的特点是____，队列的特点是____。",
         "options": [], "answer": "后进先出(LIFO)；先进先出(FIFO)", "explanation": "栈和队列是两种基本的线性数据结构，访问规则不同。"},
        {"type": "简答题", "question": "请解释数组和链表的区别及各自适用场景。",
         "options": [], "answer": "数组内存连续，支持随机访问O(1)，但插入删除需移动元素O(n)；链表内存不连续，插入删除O(1)，但访问需遍历O(n)。数组适合频繁查找，链表适合频繁增删。", "explanation": "理解数据结构的底层实现有助于正确选择。"},
    ]),
    "code": make_code("数据结构与算法", [
        {"title": "1. 二叉搜索树实现", "lang": "python",
         "code": "class TreeNode:\n    def __init__(self, val):\n        self.val = val\n        self.left = None\n        self.right = None\n\nclass BST:\n    def insert(self, root, val):\n        if not root:\n            return TreeNode(val)\n        if val < root.val:\n            root.left = self.insert(root.left, val)\n        else:\n            root.right = self.insert(root.right, val)\n        return root\n\n    def search(self, root, val):\n        if not root or root.val == val:\n            return root\n        if val < root.val:\n            return self.search(root.left, val)\n        return self.search(root.right, val)",
         "explain": "二叉搜索树的插入和查找操作，左子树值小于根，右子树值大于根。"},
        {"title": "2. 图的BFS遍历", "lang": "python",
         "code": "from collections import deque\n\ndef bfs(graph, start):\n    visited = set([start])\n    queue = deque([start])\n    result = []\n    while queue:\n        node = queue.popleft()\n        result.append(node)\n        for neighbor in graph[node]:\n            if neighbor not in visited:\n                visited.add(neighbor)\n                queue.append(neighbor)\n    return result",
         "explain": "广度优先搜索使用队列实现，逐层遍历图的节点。"},
    ]),
    "reading": make_reading("数据结构与算法",
        "学习路线：基本数据结构 → 排序查找算法 → 树和图 → 高级算法设计。建议边学边练，每学一个数据结构就在OJ上做相关题目巩固。",
        [{"title": "《算法导论》", "desc": "算法领域的圣经，理论严谨全面"},
         {"title": "《数据结构与算法分析》", "desc": "Mark Allen Weiss著，适合本科学习"},
         {"title": "《算法(第四版)》", "desc": "Sedgewick著，图解丰富易于理解"}],
        ["LeetCode在线刷题：leetcode.com", "VisuAlgo算法可视化：visualgo.net",
         "算法竞赛入门经典：codeforces.com", "中国大学MOOC算法课程"]),
}

# 3. 机器学习
D["机器学习"] = {
    "doc": make_doc("机器学习", "🤖 ", [
        "理解监督学习、无监督学习和强化学习的区别", "掌握线性回归、决策树等核心算法原理",
        "学会模型评估和交叉验证方法", "能够使用scikit-learn解决实际问题",
    ], "机器学习是人工智能的核心分支，让计算机从数据中自动学习规律和模式，而无需显式编程。机器学习已广泛应用于推荐系统、图像识别、自然语言处理等领域，是当今科技发展的重要驱动力。",
    "| 学习类型 | 特点 | 典型算法 | 应用场景 |\n|---------|------|---------|----------|\n| 监督学习 | 有标签数据 | 线性回归、SVM | 分类、回归 |\n| 无监督学习 | 无标签数据 | K-Means、PCA | 聚类、降维 |\n| 强化学习 | 奖励信号 | Q-Learning、PPO | 游戏、控制 |",
    "监督学习从标注数据中学习输入到输出的映射，无监督学习发现数据中的隐藏结构，强化学习通过与环境交互获得奖励来优化策略。三者各有适用场景，实际中常结合使用。",
    "python",
    "from sklearn.linear_model import LinearRegression\nfrom sklearn.model_selection import train_test_split\nimport numpy as np\n\nX = np.random.rand(100, 1) * 10\ny = 2 * X.squeeze() + 1 + np.random.randn(100) * 0.5\nX_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)\nmodel = LinearRegression()\nmodel.fit(X_train, y_train)\nprint(f'系数: {model.coef_}, 截距: {model.intercept_:.2f}')\nprint(f'R²得分: {model.score(X_test, y_test):.4f}')",
    ["过拟合是模型在训练集上表现好但泛化差", "交叉验证用于评估模型泛化能力",
     "特征工程往往比算法选择更重要", "数据质量决定模型上限"],
    ["从scikit-learn入手建立直觉", "每学一个算法都手写实现一遍",
     "参与Kaggle竞赛练习建模", "重视数据预处理和特征工程",
     "关注过拟合问题，学会正则化方法"]),
    "mindmap": make_mindmap("机器学习", [
        "## 监督学习", "### 回归算法", "#### 线性回归", "#### 岭回归",
        "### 分类算法", "#### 逻辑回归", "#### SVM", "#### 决策树", "",
        "## 无监督学习", "### 聚类", "#### K-Means", "#### 层次聚类",
        "### 降维", "#### PCA", "#### t-SNE", "",
        "## 强化学习", "### 基于价值", "#### Q-Learning", "### 基于策略", "#### PPO", "",
        "## 模型评估", "### 交叉验证", "### 性能指标", "#### 准确率", "#### F1-Score"]),
    "quiz": make_quiz([
        {"type": "选择题", "question": "以下哪个属于无监督学习算法？",
         "options": ["A. 线性回归", "B. 决策树", "C. K-Means", "D. SVM"],
         "answer": "C", "explanation": "K-Means是聚类算法，不需要标签数据，属于无监督学习。"},
        {"type": "填空题", "question": "模型在训练集上表现好但在测试集上表现差的现象称为____。",
         "options": [], "answer": "过拟合(overfitting)", "explanation": "过拟合说明模型学到了训练数据中的噪声而非真正的规律。"},
        {"type": "简答题", "question": "请解释监督学习和无监督学习的主要区别。",
         "options": [], "answer": "监督学习使用有标签的数据进行训练，目标是学习输入到输出的映射；无监督学习使用无标签数据，目标是发现数据中的内在结构和模式。", "explanation": "是否有标签数据是两种学习范式的根本区别。"},
    ]),
    "code": make_code("机器学习", [
        {"title": "1. 决策树分类", "lang": "python",
         "code": "from sklearn.datasets import load_iris\nfrom sklearn.tree import DecisionTreeClassifier\nfrom sklearn.model_selection import cross_val_score\n\niris = load_iris()\nclf = DecisionTreeClassifier(max_depth=3)\nscores = cross_val_score(clf, iris.data, iris.target, cv=5)\nprint(f'交叉验证准确率: {scores.mean():.4f} (+/- {scores.std():.4f})')",
         "explain": "使用决策树对鸢尾花数据集进行分类，5折交叉验证评估模型性能。"},
        {"title": "2. K-Means聚类", "lang": "python",
         "code": "from sklearn.cluster import KMeans\nfrom sklearn.datasets import make_blobs\n\nX, _ = make_blobs(n_samples=300, centers=4, random_state=42)\nkmeans = KMeans(n_clusters=4, random_state=42)\nlabels = kmeans.fit_predict(X)\nprint(f'聚类中心数: {len(kmeans.cluster_centers_)}')\nprint(f'惯性: {kmeans.inertia_:.2f}')",
         "explain": "K-Means将数据划分为K个簇，惯性值越小表示聚类越紧凑。"},
    ]),
    "reading": make_reading("机器学习",
        "学习路线：统计学基础 → 机器学习概论 → 监督学习算法 → 无监督学习 → 模型评估与选择 → 深度学习入门。建议理论与实践并行，每学一个算法就动手实现。",
        [{"title": "《机器学习》(周志华)", "desc": "中文领域经典教材，理论全面"},
         {"title": "《统计学习方法》(李航)", "desc": "数学推导严谨，适合深入理解"},
         {"title": "《Hands-On ML with Scikit-Learn》", "desc": "实战导向，代码丰富"}],
        ["scikit-learn官方文档：scikit-learn.org", "Kaggle竞赛平台：kaggle.com",
         "Andrew Ng机器学习课程：coursera.org", "Papers With Code：paperswithcode.com"]),
}

# 4-34: 批量生成剩余主题
# 每个主题都有独特的详细内容

# 4. 计算机网络
D["计算机网络"] = {
    "doc": make_doc("计算机网络", "🌐 ", [
        "理解OSI七层模型和TCP/IP四层模型", "掌握TCP三次握手和四次挥手过程",
        "了解HTTP/HTTPS协议的工作原理", "学会网络编程的基本方法",
    ], "计算机网络是通过通信链路将地理位置不同的计算机系统互连起来，实现资源共享和信息传递的系统。互联网是最大的计算机网络，TCP/IP协议族是其核心基础。",
    "| 协议层 | OSI模型 | TCP/IP模型 | 典型协议 |\n|--------|---------|-----------|----------|\n| 应用层 | 应用层/表示层/会话层 | 应用层 | HTTP, DNS, SMTP |\n| 传输层 | 传输层 | 传输层 | TCP, UDP |\n| 网络层 | 网络层 | 网络层 | IP, ICMP |\n| 链路层 | 数据链路层/物理层 | 网络接口层 | Ethernet, ARP |",
    "TCP提供可靠的面向连接服务，通过三次握手建立连接，保证数据有序到达；UDP提供无连接的不可靠服务，但延迟更低。选择TCP还是UDP取决于应用对可靠性和实时性的需求。",
    "python",
    "import socket\n\nserver = socket.socket(socket.AF_INET, socket.SOCK_STREAM)\nserver.bind(('127.0.0.1', 8888))\nserver.listen(5)\nprint('服务器启动，等待连接...')\n\nconn, addr = server.accept()\ndata = conn.recv(1024)\nconn.send(b'Hello from server')\nconn.close()\nserver.close()",
    ["TCP三次握手：SYN → SYN-ACK → ACK", "TCP四次挥手：FIN → ACK → FIN → ACK",
     "HTTP默认端口80，HTTPS默认端口443", "DNS将域名解析为IP地址"],
    ["从抓包分析入手理解协议细节", "用Wireshark观察实际网络数据包",
     "手写简单的TCP/UDP客户端服务端", "理解网络分层的设计思想",
     "关注HTTP/2和HTTP/3的新特性"]),
    "mindmap": make_mindmap("计算机网络", [
        "## 网络体系结构", "### OSI七层模型", "#### 应用层", "#### 传输层", "#### 网络层",
        "### TCP/IP模型", "#### 应用层", "#### 传输层", "#### 网际层", "#### 网络接口层", "",
        "## 传输层协议", "### TCP", "#### 三次握手", "#### 四次挥手", "#### 流量控制",
        "### UDP", "#### 无连接", "#### 低延迟", "",
        "## 应用层协议", "### HTTP/HTTPS", "### DNS", "### FTP"]),
    "quiz": make_quiz([
        {"type": "选择题", "question": "TCP建立连接需要几次握手？",
         "options": ["A. 1次", "B. 2次", "C. 3次", "D. 4次"],
         "answer": "C", "explanation": "TCP通过三次握手(SYN→SYN-ACK→ACK)建立可靠连接。"},
        {"type": "填空题", "question": "HTTP默认端口号是____，HTTPS默认端口号是____。",
         "options": [], "answer": "80；443", "explanation": "HTTP使用80端口，HTTPS使用443端口。"},
        {"type": "简答题", "question": "请简述TCP和UDP的主要区别。",
         "options": [], "answer": "TCP是面向连接的可靠传输协议，保证数据有序到达，有流量控制和拥塞控制；UDP是无连接的不可靠传输协议，不保证数据到达，但延迟低、开销小。", "explanation": "可靠性与效率的权衡是TCP和UDP的核心区别。"},
    ]),
    "code": make_code("计算机网络", [
        {"title": "1. TCP客户端", "lang": "python",
         "code": "import socket\n\nclient = socket.socket(socket.AF_INET, socket.SOCK_STREAM)\nclient.connect(('127.0.0.1', 8888))\nclient.send(b'Hello from client')\ndata = client.recv(1024)\nprint(f'收到: {data.decode()}')\nclient.close()",
         "explain": "TCP客户端连接服务器并发送接收数据，使用SOCK_STREAM指定TCP协议。"},
        {"title": "2. UDP通信", "lang": "python",
         "code": "import socket\n\nsock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)\nsock.sendto(b'UDP message', ('127.0.0.1', 9999))\ndata, addr = sock.recvfrom(1024)\nprint(f'收到: {data.decode()} from {addr}')\nsock.close()",
         "explain": "UDP通信无需建立连接，直接发送数据报，使用SOCK_DGRAM。"},
    ]),
    "reading": make_reading("计算机网络",
        "学习路线：网络基础概念 → OSI/TCP/IP模型 → 传输层协议 → 网络层协议 → 应用层协议 → 网络编程。建议结合抓包工具观察实际数据包。",
        [{"title": "《计算机网络》(谢希仁)", "desc": "国内经典教材，体系完整"},
         {"title": "《TCP/IP详解》", "desc": "协议分析的经典著作"},
         {"title": "《计算机网络：自顶向下方法》", "desc": "从应用层开始讲解，更易理解"}],
        ["Wireshark抓包工具：wireshark.org", "RFC文档：ietf.org",
         "计算机网络MOOC课程", "Cloudflare网络学习：cloudflare.com/learning"]),
}

# 5. 操作系统
D["操作系统"] = {
    "doc": make_doc("操作系统", "💻 ", [
        "理解进程和线程的概念及区别", "掌握进程调度算法和死锁处理",
        "了解内存管理和虚拟内存机制", "熟悉文件系统和I/O管理",
    ], "操作系统是管理计算机硬件与软件资源的系统软件，为用户和应用程序提供服务接口。操作系统负责进程管理、内存管理、文件系统和设备管理，是计算机系统的核心。",
    "| 调度算法 | 特点 | 适用场景 |\n|---------|------|----------|\n| FCFS | 先来先服务 | 简单公平 |\n| SJF | 短作业优先 | 平均等待时间最短 |\n| RR | 时间片轮转 | 交互式系统 |\n| 优先级 | 按优先级调度 | 实时系统 |",
    "进程是资源分配的基本单位，线程是CPU调度的基本单位。一个进程可包含多个线程，线程共享进程资源。进程间通信(IPC)包括管道、消息队列、共享内存等方式。",
    "python",
    "import threading\nimport time\n\ndef worker(name, count):\n    for i in range(count):\n        print(f'{name}: 第{i+1}次执行')\n        time.sleep(0.1)\n\nt1 = threading.Thread(target=worker, args=('线程A', 5))\nt2 = threading.Thread(target=worker, args=('线程B', 5))\nt1.start()\nt2.start()\nt1.join()\nt2.join()\nprint('所有线程执行完毕')",
    ["死锁的四个必要条件：互斥、占有等待、非抢占、循环等待", "虚拟内存让程序使用超过物理内存的地址空间",
     "页面置换算法：FIFO、LRU、OPT", "进程同步机制：信号量、互斥锁、条件变量"],
    ["用生活中的例子类比理解进程和线程", "手动模拟页面置换算法的执行过程",
     "用Python多线程/多进程编程实践", "阅读Linux内核相关资料加深理解",
     "关注并发编程中的常见问题"]),
    "mindmap": make_mindmap("操作系统", [
        "## 进程管理", "### 进程状态", "#### 就绪态", "#### 运行态", "#### 阻塞态",
        "### 进程调度", "#### FCFS", "#### SJF", "#### RR",
        "### 进程同步", "#### 信号量", "#### 管程", "",
        "## 内存管理", "### 连续分配", "#### 固定分区", "#### 动态分区",
        "### 虚拟内存", "#### 分页", "#### 分段",
        "### 页面置换", "#### FIFO", "#### LRU", "",
        "## 文件系统", "### 文件组织", "### 目录结构", "### 磁盘调度"]),
    "quiz": make_quiz([
        {"type": "选择题", "question": "以下哪个不是死锁的必要条件？",
         "options": ["A. 互斥", "B. 占有等待", "C. 可抢占", "D. 循环等待"],
         "answer": "C", "explanation": "死锁的四个必要条件是互斥、占有等待、非抢占、循环等待。可抢占不是死锁条件。"},
        {"type": "填空题", "question": "进程是____的基本单位，线程是____的基本单位。",
         "options": [], "answer": "资源分配；CPU调度", "explanation": "进程拥有独立地址空间，线程共享进程资源。"},
        {"type": "简答题", "question": "请解释虚拟内存的工作原理。",
         "options": [], "answer": "虚拟内存将程序使用的地址空间与物理内存分离，通过页表映射实现。当访问的页面不在物理内存中时，产生缺页中断，操作系统从磁盘调入所需页面。", "explanation": "虚拟内存让程序可以使用超过物理内存大小的地址空间。"},
    ]),
    "code": make_code("操作系统", [
        {"title": "1. 多进程编程", "lang": "python",
         "code": "from multiprocessing import Process, Queue\n\ndef producer(q):\n    for i in range(5):\n        q.put(f'消息{i}')\n\ndef consumer(q):\n    while True:\n        item = q.get()\n        if item is None:\n            break\n        print(f'消费: {item}')\n\nq = Queue()\np1 = Process(target=producer, args=(q,))\np2 = Process(target=consumer, args=(q,))\np1.start()\np2.start()\np1.join()\nq.put(None)\np2.join()",
         "explain": "使用Queue实现进程间通信，生产者放入消息，消费者取出处理。"},
        {"title": "2. 线程同步", "lang": "python",
         "code": "import threading\n\nclass Counter:\n    def __init__(self):\n        self.value = 0\n        self.lock = threading.Lock()\n\n    def increment(self):\n        with self.lock:\n            self.value += 1\n\nc = Counter()\nthreads = [threading.Thread(target=c.increment) for _ in range(1000)]\nfor t in threads:\n    t.start()\nfor t in threads:\n    t.join()\nprint(f'最终值: {c.value}')",
         "explain": "使用Lock确保线程安全，避免竞态条件导致数据不一致。"},
    ]),
    "reading": make_reading("操作系统",
        "学习路线：操作系统概述 → 进程管理 → 内存管理 → 文件系统 → I/O管理 → 操作系统安全。建议结合Linux系统实践操作。",
        [{"title": "《操作系统概念》(恐龙书)", "desc": "操作系统领域经典教材"},
         {"title": "《现代操作系统》(Tanenbaum)", "desc": "内容全面，案例丰富"},
         {"title": "《深入理解计算机系统》", "desc": "从程序员视角理解系统"}],
        ["Linux内核文档：kernel.org", "OSTEP在线教材：pages.cs.wisc.edu/~remzi/OSTEP",
         "MIT 6.S081课程", "操作系统导论(中文版)"]),
}

# 6-28: 继续定义剩余原有主题（6-28）
# 6. 数据库
D["数据库"] = {
    "doc": make_doc("数据库", "🗄️ ", [
        "理解关系型数据库的基本概念和设计方法", "掌握SQL语言的数据查询和操作",
        "了解数据库范式和ER模型", "学会数据库索引优化和事务管理",
    ], "数据库是按照数据结构来组织、存储和管理数据的仓库。关系型数据库使用表格形式存储数据，通过SQL语言进行操作，是现代信息系统的核心基础设施。",
    "| 范式 | 要求 | 解决问题 |\n|------|------|----------|\n| 1NF | 属性原子性 | 消除重复组 |\n| 2NF | 消除部分依赖 | 消除非主属性对码的部分依赖 |\n| 3NF | 消除传递依赖 | 消除非主属性对码的传递依赖 |\n| BCNF | 消除主属性依赖 | 消除所有非平凡函数依赖 |",
    "数据库范式是关系模式规范化的标准，目的是减少数据冗余和更新异常。实际设计中常在3NF和性能之间做权衡，有时会适度反范式化以提高查询效率。",
    "sql",
    "CREATE TABLE students (\n    id INT PRIMARY KEY AUTO_INCREMENT,\n    name VARCHAR(50) NOT NULL,\n    age INT,\n    major VARCHAR(100)\n);\n\nCREATE INDEX idx_major ON students(major);\n\nINSERT INTO students (name, age, major) VALUES\n('张三', 20, '计算机科学'),\n('李四', 21, '软件工程');\n\nSELECT major, COUNT(*) as cnt, AVG(age) as avg_age\nFROM students\nGROUP BY major\nHAVING cnt > 1;",
    ["索引加速查询但降低写入性能", "事务ACID：原子性、一致性、隔离性、持久性",
     "连接查询包括内连接、左外连接、右外连接", "避免SELECT *，明确指定需要的列"],
    ["从SQL基本语法入手，逐步掌握复杂查询", "动手设计数据库模型，画ER图",
     "学习使用EXPLAIN分析查询执行计划", "了解NoSQL数据库的特点和适用场景",
     "关注数据库性能优化和调优技术"]),
    "mindmap": make_mindmap("数据库", [
        "## 关系模型", "### 基本概念", "#### 关系(表)", "#### 元组(行)", "#### 属性(列)",
        "### 完整性约束", "#### 实体完整性", "#### 参照完整性", "",
        "## SQL语言", "### DDL", "#### CREATE", "#### ALTER",
        "### DML", "#### SELECT", "#### INSERT", "#### UPDATE",
        "### DCL", "#### GRANT", "#### REVOKE", "",
        "## 数据库设计", "### ER模型", "### 范式理论", "### 索引优化"]),
    "quiz": make_quiz([
        {"type": "选择题", "question": "以下哪个不是事务的ACID特性？",
         "options": ["A. 原子性", "B. 一致性", "C. 可用性", "D. 持久性"],
         "answer": "C", "explanation": "ACID是原子性、一致性、隔离性、持久性。可用性是CAP定理的概念。"},
        {"type": "填空题", "question": "SQL中用于分组统计的子句是____。",
         "options": [], "answer": "GROUP BY", "explanation": "GROUP BY将数据按指定列分组，配合聚合函数使用。"},
        {"type": "简答题", "question": "请解释数据库索引的作用和代价。",
         "options": [], "answer": "索引通过建立额外数据结构加速查询，但会增加存储空间、降低写入性能(INSERT/UPDATE/DELETE需维护索引)。应在频繁查询的列上建索引，避免过度索引。", "explanation": "索引是空间换时间的典型策略。"},
    ]),
    "code": make_code("数据库", [
        {"title": "1. Python操作SQLite", "lang": "python",
         "code": "import sqlite3\n\nconn = sqlite3.connect(':memory:')\ncursor = conn.cursor()\ncursor.execute('''\n    CREATE TABLE users (\n        id INTEGER PRIMARY KEY,\n        name TEXT NOT NULL,\n        email TEXT UNIQUE\n    )\n''')\ncursor.executemany(\n    'INSERT INTO users (name, email) VALUES (?, ?)',\n    [('张三', 'zhang@example.com'), ('李四', 'li@example.com')]\n)\nconn.commit()\nfor row in cursor.execute('SELECT * FROM users'):\n    print(row)\nconn.close()",
         "explain": "使用Python的sqlite3模块创建内存数据库，执行建表、插入和查询操作。"},
        {"title": "2. 连接查询", "lang": "sql",
         "code": "SELECT s.name, c.course_name, sc.score\nFROM students s\nJOIN scores sc ON s.id = sc.student_id\nJOIN courses c ON sc.course_id = c.id\nWHERE sc.score >= 60\nORDER BY sc.score DESC;",
         "explain": "多表连接查询，关联学生、成绩和课程三张表，筛选及格成绩。"},
    ]),
    "reading": make_reading("数据库",
        "学习路线：数据库概论 → SQL语言 → 数据库设计 → 事务与并发控制 → 数据库优化 → 分布式数据库。建议边学边练，用真实数据设计数据库。",
        [{"title": "《数据库系统概论》(王珊)", "desc": "国内经典教材，内容全面"},
         {"title": "《SQL必知必会》", "desc": "SQL入门必读，简洁实用"},
         {"title": "《高性能MySQL》", "desc": "MySQL优化权威指南"}],
        ["SQLZoo在线练习：sqlzoo.net", "MySQL官方文档：dev.mysql.com",
         "SQLite教程：sqlite.org", "LeetCode数据库题目"]),
}

# 7. Web前端
D["Web前端"] = {
    "doc": make_doc("Web前端", "🎨 ", [
        "掌握HTML5语义化标签和页面结构", "熟练使用CSS3进行页面布局和样式设计",
        "理解JavaScript核心语法和DOM操作", "了解主流前端框架(React/Vue)的基本使用",
    ], "Web前端开发是构建用户界面的技术领域，涵盖HTML结构、CSS样式和JavaScript交互。现代前端工程化程度越来越高，框架生态丰富，是互联网产品开发的重要环节。",
    "| 技术 | 作用 | 核心特性 |\n|------|------|----------|\n| HTML | 页面结构 | 语义化标签、表单、多媒体 |\n| CSS | 页面样式 | Flexbox、Grid、动画 |\n| JavaScript | 页面交互 | DOM操作、事件处理、异步编程 |\n| Vue/React | 前端框架 | 组件化、响应式、虚拟DOM |",
    "HTML定义页面结构，CSS控制视觉表现，JavaScript实现交互逻辑。现代前端框架通过组件化和虚拟DOM大幅提升开发效率和性能。",
    "html",
    '<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n    <meta charset="UTF-8">\n    <title>学习卡片</title>\n    <style>\n        .card {\n            border: 1px solid #ddd;\n            border-radius: 8px;\n            padding: 16px;\n            max-width: 300px;\n        }\n        .card h2 { color: #333; margin: 0 0 8px; }\n        .card p { color: #666; }\n    </style>\n</head>\n<body>\n    <div class="card">\n        <h2>Web前端</h2>\n        <p>构建用户界面的核心技术</p>\n    </div>\n</body>\n</html>',
    ["响应式设计使用媒体查询适配不同屏幕", "Flexbox适合一维布局，Grid适合二维布局",
     "ES6+新特性：箭头函数、解构、Promise", "前端性能优化：懒加载、代码分割、CDN"],
    ["从HTML/CSS基础开始，逐步加入JavaScript", "多模仿优秀网站的设计和交互效果",
     "学会使用浏览器开发者工具调试", "关注Web标准和浏览器兼容性",
     "实践项目驱动学习，做完整的页面项目"]),
    "mindmap": make_mindmap("Web前端", [
        "## HTML5", "### 语义化标签", "#### header/nav", "#### main/section", "#### article/aside",
        "### 表单元素", "#### input类型", "#### 表单验证", "",
        "## CSS3", "### 布局方式", "#### Flexbox", "#### Grid",
        "### 视觉效果", "#### 动画transition", "#### 变换transform", "",
        "## JavaScript", "### 核心语法", "#### 变量与类型", "#### 函数与闭包",
        "### DOM操作", "#### 选择器", "#### 事件处理",
        "### 异步编程", "#### Promise", "#### async/await"]),
    "quiz": make_quiz([
        {"type": "选择题", "question": "以下哪个CSS属性用于实现弹性布局？",
         "options": ["A. position", "B. display: flex", "C. float", "D. display: block"],
         "answer": "B", "explanation": "display: flex启用Flexbox弹性布局，是最常用的现代布局方式。"},
        {"type": "填空题", "question": "JavaScript中用于声明不可重新赋值的变量的关键字是____。",
         "options": [], "answer": "const", "explanation": "const声明常量，赋值后不可修改。"},
        {"type": "简答题", "question": "请解释Flexbox和Grid布局的区别。",
         "options": [], "answer": "Flexbox是一维布局模型，处理行或列方向的布局；Grid是二维布局模型，同时处理行和列。Flexbox适合组件内部布局，Grid适合页面整体布局。", "explanation": "一维与二维是两种布局模型的核心区别。"},
    ]),
    "code": make_code("Web前端", [
        {"title": "1. 响应式导航栏", "lang": "html",
         "code": '<nav style="display:flex; justify-content:space-between; padding:10px; background:#333; color:#fff;">\n    <span>Logo</span>\n    <div style="display:flex; gap:20px;">\n        <a href="#" style="color:#fff; text-decoration:none;">首页</a>\n        <a href="#" style="color:#fff; text-decoration:none;">关于</a>\n        <a href="#" style="color:#fff; text-decoration:none;">联系</a>\n    </div>\n</nav>',
         "explain": "使用Flexbox实现水平导航栏，justify-content控制对齐方式。"},
        {"title": "2. JavaScript事件处理", "lang": "javascript",
         "code": "const btn = document.querySelector('#myBtn');\nconst output = document.querySelector('#output');\n\nclass Counter {\n    constructor() { this.count = 0; }\n    increment() { this.count++; return this.count; }\n}\n\nconst counter = new Counter();\nbtn.addEventListener('click', () => {\n    output.textContent = `点击次数: ${counter.increment()}`;\n});",
         "explain": "使用addEventListener绑定点击事件，结合类实现计数器功能。"},
    ]),
    "reading": make_reading("Web前端",
        "学习路线：HTML基础 → CSS布局 → JavaScript核心 → DOM操作 → 前端框架 → 工程化工具。建议边学边做项目，从静态页面逐步过渡到动态应用。",
        [{"title": "《JavaScript高级程序设计》", "desc": "前端开发红宝书，全面深入"},
         {"title": "《CSS权威指南》", "desc": "CSS领域经典参考书"},
         {"title": "《深入浅出React和Redux》", "desc": "React生态实战指南"}],
        ["MDN Web文档：developer.mozilla.org", "FreeCodeCamp：freecodecamp.org",
         "CSS-Tricks：css-tricks.com", "Can I Use：caniuse.com"]),
}

# 8. 深度学习
D["深度学习"] = {
    "doc": make_doc("深度学习", "🧠 ", [
        "理解神经网络的基本结构和前向传播过程", "掌握反向传播算法和梯度下降优化方法",
        "了解CNN、RNN等经典网络架构", "学会使用PyTorch或TensorFlow构建深度学习模型",
    ], "深度学习是机器学习的分支，通过多层神经网络自动学习数据的层次化表示。深度学习在图像识别、语音识别、自然语言处理等领域取得了突破性成果，是当前AI发展的核心驱动力。",
    "| 网络类型 | 核心思想 | 典型应用 |\n|---------|---------|----------|\n| CNN | 卷积提取局部特征 | 图像分类、目标检测 |\n| RNN/LSTM | 循环处理序列数据 | 文本生成、语音识别 |\n| Transformer | 自注意力机制 | NLP、多模态 |\n| GAN | 生成对抗训练 | 图像生成、风格迁移 |",
    "CNN通过卷积核提取局部特征，适合处理网格状数据；RNN通过隐藏状态传递序列信息，适合处理时序数据；Transformer通过自注意力机制捕获长距离依赖，已成为NLP的主流架构。",
    "python",
    "import torch\nimport torch.nn as nn\n\nclass SimpleNet(nn.Module):\n    def __init__(self):\n        super().__init__()\n        self.fc1 = nn.Linear(784, 256)\n        self.fc2 = nn.Linear(256, 128)\n        self.fc3 = nn.Linear(128, 10)\n        self.relu = nn.ReLU()\n\n    def forward(self, x):\n        x = x.view(-1, 784)\n        x = self.relu(self.fc1(x))\n        x = self.relu(self.fc2(x))\n        x = self.fc3(x)\n        return x\n\nmodel = SimpleNet()\nprint(f'参数量: {sum(p.numel() for p in model.parameters())}')",
    ["梯度消失/爆炸是深层网络训练的常见问题", "Batch Normalization加速训练并提高稳定性",
     "Dropout是防止过拟合的有效正则化方法", "学习率是影响训练效果的关键超参数"],
    ["从简单的全连接网络开始理解基本概念", "使用PyTorch官方教程入门",
     "在GPU上训练以加速实验迭代", "关注模型的可复现性，固定随机种子",
     "阅读经典论文理解网络设计思想"]),
    "mindmap": make_mindmap("深度学习", [
        "## 基础概念", "### 神经元模型", "#### 激活函数", "#### 前向传播",
        "### 训练方法", "#### 反向传播", "#### 梯度下降", "#### 学习率调度", "",
        "## 经典架构", "### CNN", "#### 卷积层", "#### 池化层", "#### ResNet",
        "### RNN", "#### LSTM", "#### GRU",
        "### Transformer", "#### 自注意力", "#### 位置编码", "",
        "## 训练技巧", "### 正则化", "#### Dropout", "#### BatchNorm",
        "### 优化器", "#### Adam", "#### SGD"]),
    "quiz": make_quiz([
        {"type": "选择题", "question": "以下哪个激活函数能缓解梯度消失问题？",
         "options": ["A. Sigmoid", "B. Tanh", "C. ReLU", "D. Softmax"],
         "answer": "C", "explanation": "ReLU在正区间梯度恒为1，有效缓解梯度消失问题。"},
        {"type": "填空题", "question": "CNN中用于降低特征图空间尺寸的操作是____。",
         "options": [], "answer": "池化(Pooling)", "explanation": "池化操作(如最大池化)减小特征图尺寸，增强平移不变性。"},
        {"type": "简答题", "question": "请解释反向传播算法的原理。",
         "options": [], "answer": "反向传播利用链式法则，从输出层向输入层逐层计算损失函数对各参数的梯度，然后使用梯度下降更新参数以最小化损失。", "explanation": "反向传播是训练神经网络的核心算法。"},
    ]),
    "code": make_code("深度学习", [
        {"title": "1. CNN图像分类", "lang": "python",
         "code": "import torch.nn as nn\n\nclass SimpleCNN(nn.Module):\n    def __init__(self):\n        super().__init__()\n        self.features = nn.Sequential(\n            nn.Conv2d(1, 32, 3, padding=1),\n            nn.ReLU(),\n            nn.MaxPool2d(2),\n            nn.Conv2d(32, 64, 3, padding=1),\n            nn.ReLU(),\n            nn.MaxPool2d(2),\n        )\n        self.classifier = nn.Sequential(\n            nn.Linear(64 * 7 * 7, 128),\n            nn.ReLU(),\n            nn.Linear(128, 10),\n        )\n\n    def forward(self, x):\n        x = self.features(x)\n        x = x.view(x.size(0), -1)\n        x = self.classifier(x)\n        return x",
         "explain": "简单的CNN结构：卷积提取特征，池化降维，全连接分类。"},
        {"title": "2. 训练循环", "lang": "python",
         "code": "import torch\nimport torch.nn as nn\nimport torch.optim as optim\n\nmodel = SimpleCNN()\ncriterion = nn.CrossEntropyLoss()\noptimizer = optim.Adam(model.parameters(), lr=0.001)\n\nfor epoch in range(10):\n    for batch_x, batch_y in train_loader:\n        optimizer.zero_grad()\n        outputs = model(batch_x)\n        loss = criterion(outputs, batch_y)\n        loss.backward()\n        optimizer.step()",
         "explain": "标准训练循环：清零梯度→前向传播→计算损失→反向传播→更新参数。"},
    ]),
    "reading": make_reading("深度学习",
        "学习路线：神经网络基础 → 反向传播 → CNN → RNN/LSTM → Transformer → 前沿论文。建议使用PyTorch框架，配合论文阅读理解架构设计思想。",
        [{"title": "《深度学习》(花书)", "desc": "深度学习领域经典教材"},
         {"title": "《动手学深度学习》", "desc": "李沐著，代码驱动学习"},
         {"title": "《Dive into Deep Learning》", "desc": "交互式深度学习教材"}],
        ["PyTorch官方教程：pytorch.org", "Papers With Code：paperswithcode.com",
         "arXiv论文预印本：arxiv.org", "李沐B站深度学习课程"]),
}

# 9. 信息安全
D["信息安全"] = {
    "doc": make_doc("信息安全", "🔒 ", [
        "理解信息安全的基本属性：机密性、完整性、可用性", "掌握常见加密算法和数字签名原理",
        "了解常见网络攻击方式和防御措施", "学会基本的安全编程实践",
    ], "信息安全是保护信息系统不受未经授权的访问、使用、泄露、破坏的学科。在数字化时代，信息安全已成为国家安全和企业发展的重要保障。",
    "| 加密类型 | 特点 | 典型算法 | 应用场景 |\n|---------|------|---------|----------|\n| 对称加密 | 加解密同一密钥 | AES, DES | 数据加密存储 |\n| 非对称加密 | 公钥加密私钥解密 | RSA, ECC | 密钥交换、数字签名 |\n| 哈希算法 | 单向不可逆 | SHA-256, MD5 | 数据完整性校验 |",
    "对称加密速度快但密钥管理困难，非对称加密解决了密钥分发问题但速度慢。实际中常结合使用：非对称加密传输对称密钥，对称加密传输数据。",
    "python",
    "import hashlib\nimport hmac\n\ndef verify_integrity(data, key, expected_mac):\n    computed = hmac.new(key.encode(), data.encode(), hashlib.sha256).hexdigest()\n    return hmac.compare_digest(computed, expected_mac)\n\nmessage = '重要数据'\nsecret_key = 'my_secret'\nmac = hmac.new(secret_key.encode(), message.encode(), hashlib.sha256).hexdigest()\nprint(f'HMAC: {mac}')\nprint(f'验证: {verify_integrity(message, secret_key, mac)}')",
    ["永远不要自己实现加密算法，使用成熟的库", "密码存储必须使用加盐哈希(bcrypt/scrypt)",
     "SQL注入是最常见的Web安全漏洞之一", "HTTPS通过TLS加密保护传输数据安全"],
    ["学习CTF竞赛入门信息安全", "关注OWASP Top 10安全风险",
     "养成安全编码的习惯和意识", "了解合规要求(GDPR、等保2.0)",
     "定期更新依赖库修复已知漏洞"]),
    "mindmap": make_mindmap("信息安全", [
        "## 安全基础", "### CIA三要素", "#### 机密性", "#### 完整性", "#### 可用性",
        "### 安全威胁", "#### 恶意软件", "#### 社会工程", "",
        "## 密码学", "### 对称加密", "#### AES", "#### DES",
        "### 非对称加密", "#### RSA", "#### ECC",
        "### 哈希与签名", "#### SHA-256", "#### 数字签名", "",
        "## 网络安全", "### 防火墙", "### 入侵检测", "### VPN"]),
    "quiz": make_quiz([
        {"type": "选择题", "question": "以下哪个属于非对称加密算法？",
         "options": ["A. AES", "B. DES", "C. RSA", "D. 3DES"],
         "answer": "C", "explanation": "RSA是非对称加密算法，使用公钥加密、私钥解密。"},
        {"type": "填空题", "question": "信息安全的三个基本属性是机密性、____和可用性。",
         "options": [], "answer": "完整性", "explanation": "CIA三要素：机密性、完整性、可用性。"},
        {"type": "简答题", "question": "请解释对称加密和非对称加密的区别。",
         "options": [], "answer": "对称加密使用同一密钥加解密，速度快但密钥分发困难；非对称加密使用公钥加密私钥解密，解决了密钥分发问题但速度慢。实际中常混合使用。", "explanation": "密钥管理方式是两种加密体制的核心区别。"},
    ]),
    "code": make_code("信息安全", [
        {"title": "1. 密码哈希", "lang": "python",
         "code": "import hashlib\n\ndef hash_password(password, salt=None):\n    if salt is None:\n        salt = hashlib.sha256().hexdigest()[:16]\n    hashed = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)\n    return f'{salt}${hashed.hex()}'\n\ndef verify_password(password, stored):\n    salt, hashed = stored.split('$')\n    return hash_password(password, salt) == stored\n\nstored = hash_password('mypassword123')\nprint(f'验证: {verify_password(\"mypassword123\", stored)}')",
         "explain": "使用PBKDF2加盐哈希存储密码，防止彩虹表攻击。"},
        {"title": "2. AES加密", "lang": "python",
         "code": "from Crypto.Cipher import AES\nfrom Crypto.Util.Padding import pad, unpad\nimport os\n\nkey = os.urandom(16)\ncipher = AES.new(key, AES.MODE_CBC)\nplaintext = b'Hello, AES Encryption!'\nciphertext = cipher.encrypt(pad(plaintext, AES.block_size))\n\ndecipher = AES.new(key, AES.MODE_CBC, iv=cipher.iv)\ndecrypted = unpad(decipher.decrypt(ciphertext), AES.block_size)\nprint(f'解密: {decrypted.decode()}')",
         "explain": "AES-CBC模式加密，使用随机IV和PKCS7填充。"},
    ]),
    "reading": make_reading("信息安全",
        "学习路线：安全基础概念 → 密码学原理 → 网络安全 → Web安全 → 系统安全 → 安全运维。建议参加CTF竞赛实践安全技能。",
        [{"title": "《密码学原理与实践》", "desc": "密码学经典教材"},
         {"title": "《Web安全攻防》", "desc": "Web安全实战指南"},
         {"title": "《白帽子讲Web安全》", "desc": "吴翰清著，国内Web安全经典"}],
        ["OWASP：owasp.org", "CTFtime竞赛平台：ctftime.org",
         "CVE漏洞数据库：cve.mitre.org", "安全客：anquanke.com"]),
}

# 10. 软件工程
D["软件工程"] = {
    "doc": make_doc("软件工程", "🏗️ ", [
        "理解软件生命周期和开发模型", "掌握需求分析和系统设计方法",
        "了解软件测试的层次和方法", "学会使用版本控制和项目管理工具",
    ], "软件工程是将系统化、规范化、可度量的方法应用于软件的开发、运行和维护的学科。它关注如何以工程化的方式管理软件开发过程，确保软件质量和项目进度。",
    "| 开发模型 | 特点 | 适用场景 |\n|---------|------|----------|\n| 瀑布模型 | 线性顺序执行 | 需求明确的小型项目 |\n| 迭代模型 | 分批次递增开发 | 需求逐步明确的项目 |\n| 敏捷开发 | 短周期快速迭代 | 需求变化快的项目 |\n| DevOps | 开发运维一体化 | 持续交付的互联网项目 |",
    "瀑布模型强调文档和流程，适合需求稳定的项目；敏捷开发强调快速响应变化，通过短周期迭代持续交付价值。现代开发多采用敏捷与DevOps结合的方式。",
    "python",
    "class TestCase:\n    def __init__(self, name, input_data, expected):\n        self.name = name\n        self.input_data = input_data\n        self.expected = expected\n\n    def run(self, func):\n        result = func(*self.input_data)\n        status = 'PASS' if result == self.expected else 'FAIL'\n        print(f'[{status}] {self.name}')\n        return status == 'PASS'\n\ndef add(a, b):\n    return a + b\n\ntest = TestCase('加法测试', (2, 3), 5)\ntest.run(add)",
    ["代码审查是提高代码质量的重要手段", "单元测试应覆盖核心业务逻辑",
     "Git分支策略影响团队协作效率", "持续集成/持续部署(CI/CD)提升交付效率"],
    ["参与团队项目体验软件工程实践", "学习Git版本控制的基本操作",
     "养成写单元测试的习惯", "了解敏捷开发中的Scrum和看板方法",
     "关注代码质量和重构技术"]),
    "mindmap": make_mindmap("软件工程", [
        "## 软件过程", "### 开发模型", "#### 瀑布模型", "#### 敏捷开发", "#### DevOps",
        "### 需求工程", "#### 需求获取", "#### 需求分析", "",
        "## 系统设计", "### 架构设计", "#### 分层架构", "#### 微服务",
        "### 详细设计", "#### 类图", "#### 时序图", "",
        "## 软件测试", "### 测试层次", "#### 单元测试", "#### 集成测试", "#### 系统测试",
        "### 测试方法", "#### 黑盒测试", "#### 白盒测试"]),
    "quiz": make_quiz([
        {"type": "选择题", "question": "以下哪个是敏捷开发的核心价值观？",
         "options": ["A. 完善的文档", "B. 遵循计划", "C. 响应变化", "D. 详尽的流程"],
         "answer": "C", "explanation": "敏捷宣言强调响应变化高于遵循计划，是敏捷开发的核心。"},
        {"type": "填空题", "question": "软件测试中，____测试验证单个模块的功能，____测试验证模块间的接口。",
         "options": [], "answer": "单元；集成", "explanation": "单元测试关注单个模块，集成测试关注模块间协作。"},
        {"type": "简答题", "question": "请比较瀑布模型和敏捷开发的优缺点。",
         "options": [], "answer": "瀑布模型流程清晰、文档完善，但难以应对需求变化；敏捷开发灵活响应变化、快速交付，但文档可能不足、对团队自律性要求高。", "explanation": "两种模型各有适用场景，需根据项目特点选择。"},
    ]),
    "code": make_code("软件工程", [
        {"title": "1. 单元测试框架", "lang": "python",
         "code": "import unittest\n\nclass Calculator:\n    def add(self, a, b): return a + b\n    def divide(self, a, b):\n        if b == 0: raise ValueError('除数不能为零')\n        return a / b\n\nclass TestCalculator(unittest.TestCase):\n    def setUp(self):\n        self.calc = Calculator()\n    def test_add(self):\n        self.assertEqual(self.calc.add(2, 3), 5)\n    def test_divide_by_zero(self):\n        with self.assertRaises(ValueError):\n            self.calc.divide(10, 0)\n\nif __name__ == '__main__':\n    unittest.main()",
         "explain": "使用unittest框架编写单元测试，包含正常和异常测试用例。"},
        {"title": "2. Git工作流", "lang": "bash",
         "code": "git checkout -b feature/login\ngit add src/login.py\ngit commit -m 'feat: 添加登录功能'\ngit push origin feature/login\ngit checkout main\ngit merge feature/login\ngit branch -d feature/login",
         "explain": "Git特性分支工作流：创建分支→开发→提交→合并→删除分支。"},
    ]),
    "reading": make_reading("软件工程",
        "学习路线：软件工程概论 → 需求工程 → 系统设计 → 编码规范 → 软件测试 → 项目管理。建议参与实际项目体验完整开发流程。",
        [{"title": "《软件工程：实践者的研究方法》", "desc": "软件工程经典教材"},
         {"title": "《代码整洁之道》", "desc": "Robert Martin著，提升代码质量"},
         {"title": "《人月神话》", "desc": "软件工程管理经典"}],
        ["GitHub项目协作：github.com", "Atlassian敏捷指南：atlassian.com/agile",
         "Google工程实践文档", "Scrum指南：scrumguides.org"]),
}

# 11-28: 其余主题用紧凑格式定义
# 11. Java程序设计
D["Java程序设计"] = {
    "doc": make_doc("Java程序设计", "☕ ", [
        "掌握Java基本语法和面向对象编程", "理解Java集合框架和泛型",
        "学会Java异常处理和I/O操作", "了解Java多线程编程和JVM基础",
    ], "Java是一种面向对象的编程语言，以\"一次编写，到处运行\"著称。Java广泛应用于企业级开发、Android应用、大数据处理等领域，拥有庞大的生态系统和开发者社区。",
    "| 特性 | 说明 | 优势 |\n|------|------|------|\n| 面向对象 | 封装、继承、多态 | 代码复用性强 |\n| 跨平台 | JVM虚拟机 | 一次编写到处运行 |\n| 自动GC | 垃圾回收机制 | 减少内存管理负担 |\n| 强类型 | 编译时类型检查 | 减少运行时错误 |",
    "Java的跨平台特性通过JVM实现，Java源码编译为字节码，由JVM在不同平台上解释执行。JVM的垃圾回收机制自动管理内存，开发者无需手动释放对象。",
    "java",
    "public class Student {\n    private String name;\n    private int age;\n\n    public Student(String name, int age) {\n        this.name = name;\n        this.age = age;\n    }\n\n    public String getInfo() {\n        return String.format(\"姓名: %s, 年龄: %d\", name, age);\n    }\n\n    public static void main(String[] args) {\n        Student s = new Student(\"张三\", 20);\n        System.out.println(s.getInfo());\n    }\n}",
    ["Java是值传递，对象引用传递的是引用的副本", "String不可变，StringBuilder适合频繁字符串操作",
     "接口支持default方法(Java 8+)", "注意HashMap和ConcurrentHashMap的线程安全性"],
    ["理解JVM内存模型和垃圾回收机制", "多阅读JDK源码学习优秀设计",
     "掌握Maven/Gradle构建工具", "学习Spring框架理解企业级开发",
     "关注Java新版本特性(Lambda、Stream等)"]),
    "mindmap": make_mindmap("Java程序设计", [
        "## 基础语法", "### 数据类型", "#### 基本类型", "#### 引用类型",
        "### 面向对象", "#### 类与对象", "#### 继承与多态", "#### 接口与抽象类", "",
        "## 集合框架", "### List", "#### ArrayList", "#### LinkedList",
        "### Map", "#### HashMap", "#### TreeMap",
        "### Set", "#### HashSet", "#### TreeSet", "",
        "## 高级特性", "### 多线程", "### 泛型", "### Lambda", "### Stream API"]),
    "quiz": make_quiz([
        {"type": "选择题", "question": "Java中以下哪个集合是线程安全的？",
         "options": ["A. HashMap", "B. ArrayList", "C. ConcurrentHashMap", "D. HashSet"],
         "answer": "C", "explanation": "ConcurrentHashMap使用分段锁保证线程安全。"},
        {"type": "填空题", "question": "Java中所有类的根父类是____。",
         "options": [], "answer": "Object", "explanation": "Object类是Java类层次结构的根。"},
        {"type": "简答题", "question": "请解释Java中重载(Overload)和重写(Override)的区别。",
         "options": [], "answer": "重载是同一个类中方法名相同但参数列表不同，编译时多态；重写是子类重新定义父类的方法，运行时多态。重载改变参数，重写不改变方法签名。", "explanation": "重载和重写是多态的两种不同实现方式。"},
    ]),
    "code": make_code("Java程序设计", [
        {"title": "1. 集合操作", "lang": "java",
         "code": "import java.util.*;\nimport java.util.stream.*;\n\npublic class CollectionDemo {\n    public static void main(String[] args) {\n        List<String> names = Arrays.asList(\"张三\", \"李四\", \"王五\", \"赵六\");\n        List<String> filtered = names.stream()\n            .filter(n -> n.length() == 2)\n            .collect(Collectors.toList());\n        System.out.println(filtered);\n    }\n}",
         "explain": "使用Stream API对集合进行函数式操作，代码简洁高效。"},
        {"title": "2. 多线程", "lang": "java",
         "code": "class Counter {\n    private int count = 0;\n    public synchronized void increment() { count++; }\n    public int getCount() { return count; }\n}\n\npublic class ThreadDemo {\n    public static void main(String[] args) throws Exception {\n        Counter counter = new Counter();\n        Thread t1 = new Thread(() -> {\n            for (int i = 0; i < 1000; i++) counter.increment();\n        });\n        t1.start(); t1.join();\n        System.out.println(\"结果: \" + counter.getCount());\n    }\n}",
         "explain": "使用synchronized保证线程安全，避免竞态条件。"},
    ]),
    "reading": make_reading("Java程序设计",
        "学习路线：Java语法基础 → 面向对象 → 集合框架 → I/O与异常 → 多线程 → JVM → 框架(Spring)。建议配合项目实践，从控制台程序过渡到Web应用。",
        [{"title": "《Java核心技术》", "desc": "Java学习权威参考书"},
         {"title": "《Effective Java》", "desc": "Java编程最佳实践"},
         {"title": "《深入理解Java虚拟机》", "desc": "JVM原理深入剖析"}],
        ["Oracle Java文档：docs.oracle.com", "Baeldung教程：baeldung.com",
         "LeetCode Java题解", "Spring官方指南：spring.io"]),
}

# 12. C语言程序设计
D["C语言程序设计"] = {
    "doc": make_doc("C语言程序设计", "⚙️ ", [
        "掌握C语言基本语法和数据类型", "理解指针和内存管理的核心概念",
        "学会结构体和文件操作", "了解C语言的底层特性和编译过程",
    ], "C语言是1972年Dennis Ritchie在贝尔实验室开发的通用编程语言，以高效、灵活、底层控制能力强著称。C语言是操作系统、嵌入式系统和许多其他语言的基础，被誉为编程语言之母。",
    "| 存储类 | 生命周期 | 作用域 | 存储位置 |\n|--------|---------|--------|----------|\n| auto | 函数调用 | 块内 | 栈 |\n| static | 程序运行 | 块内/文件 | 数据段 |\n| extern | 程序运行 | 全局 | 数据段 |\n| register | 函数调用 | 块内 | 寄存器 |",
    "C语言的指针是其最强大也最危险的特性。指针直接操作内存地址，可以实现高效的数据操作，但也容易导致内存泄漏、越界访问等严重问题。理解内存模型是掌握C语言的关键。",
    "c",
    "#include <stdio.h>\n#include <stdlib.h>\n\ntypedef struct Node {\n    int data;\n    struct Node *next;\n} Node;\n\nNode* create_node(int data) {\n    Node *node = (Node*)malloc(sizeof(Node));\n    node->data = data;\n    node->next = NULL;\n    return node;\n}\n\nint main() {\n    Node *head = create_node(1);\n    head->next = create_node(2);\n    Node *p = head;\n    while (p) {\n        printf(\"%d \", p->data);\n        p = p->next;\n    }\n    return 0;\n}",
    ["malloc分配的内存必须用free释放，避免内存泄漏", "数组名在大多数情况下退化为指向首元素的指针",
     "指针加减运算以所指类型大小为单位", "使用valgrind工具检测内存问题"],
    ["先理解内存模型再学指针", "手动画内存图辅助理解指针操作",
     "使用gdb调试器排查程序错误", "多写底层代码理解计算机工作原理",
     "阅读优秀C项目源码(如Linux内核)"]),
    "mindmap": make_mindmap("C语言程序设计", [
        "## 基础语法", "### 数据类型", "#### 基本类型", "#### 派生类型",
        "### 控制结构", "#### 分支语句", "#### 循环语句", "",
        "## 指针与内存", "### 指针基础", "#### 指针运算", "#### 指针与数组",
        "### 动态内存", "#### malloc/free", "#### 内存泄漏", "",
        "## 高级特性", "### 结构体", "### 文件操作", "### 预处理器"]),
    "quiz": make_quiz([
        {"type": "选择题", "question": "C语言中，以下哪个运算符用于获取变量地址？",
         "options": ["A. *", "B. &", "C. ->", "D. ."],
         "answer": "B", "explanation": "&运算符获取变量的内存地址，*运算符解引用指针。"},
        {"type": "填空题", "question": "C语言中动态内存分配函数是____，释放函数是____。",
         "options": [], "answer": "malloc；free", "explanation": "malloc在堆上分配内存，free释放已分配的内存。"},
        {"type": "简答题", "question": "请解释C语言中指针和数组的区别。",
         "options": [], "answer": "数组在内存中连续存储，数组名是首元素地址常量；指针是存储地址的变量，可以修改指向。数组大小在定义时确定，指针可以动态指向不同内存。", "explanation": "数组名是常量指针，指针是变量。"},
    ]),
    "code": make_code("C语言程序设计", [
        {"title": "1. 指针操作", "lang": "c",
         "code": "#include <stdio.h>\n\nvoid swap(int *a, int *b) {\n    int temp = *a;\n    *a = *b;\n    *b = temp;\n}\n\nint main() {\n    int x = 10, y = 20;\n    printf(\"交换前: x=%d, y=%d\\n\", x, y);\n    swap(&x, &y);\n    printf(\"交换后: x=%d, y=%d\\n\", x, y);\n    return 0;\n}",
         "explain": "通过指针传递变量地址，实现函数内修改外部变量。"},
        {"title": "2. 文件读写", "lang": "c",
         "code": "#include <stdio.h>\n\nint main() {\n    FILE *fp = fopen(\"data.txt\", \"w\");\n    fprintf(fp, \"Hello, C!\\n\");\n    fclose(fp);\n\n    fp = fopen(\"data.txt\", \"r\");\n    char buf[100];\n    fgets(buf, sizeof(buf), fp);\n    printf(\"读取: %s\", buf);\n    fclose(fp);\n    return 0;\n}",
         "explain": "使用fopen/fclose管理文件，fprintf/fgets进行读写。"},
    ]),
    "reading": make_reading("C语言程序设计",
        "学习路线：基本语法 → 函数与数组 → 指针与内存 → 结构体 → 文件操作 → 项目实战。建议在Linux环境下使用gcc编译调试。",
        [{"title": "《C程序设计语言》(K&R)", "desc": "C语言圣经，简洁精炼"},
         {"title": "《C Primer Plus》", "desc": "入门友好，讲解详细"},
         {"title": "《C和指针》", "desc": "深入理解指针和内存"}],
        ["cppreference：en.cppreference.com", "GCC文档：gcc.gnu.org",
         "C语言在线编译器：onlinegdb.com", "gdb调试教程"]),
}

# 13-28: 继续定义（使用更紧凑的格式）
# 定义所有剩余主题的详细数据
_remaining_topics = {
    "人工智能导论": ("🤖 ", ["理解人工智能的定义和发展历程", "掌握搜索算法和知识表示方法", "了解机器学习和深度学习的基本概念", "认识AI的伦理和社会影响"],
     "人工智能是研究如何使计算机模拟人类智能的学科，涵盖感知、推理、学习和决策等能力。从1956年达特茅斯会议正式提出AI概念至今，人工智能经历了多次发展浪潮，当前正处于深度学习驱动的繁荣期。",
     "| AI分支 | 核心方法 | 典型应用 |\n|--------|---------|----------|\n| 搜索与推理 | A*搜索、逻辑推理 | 游戏AI、专家系统 |\n| 机器学习 | 统计学习、神经网络 | 推荐系统、图像识别 |\n| 自然语言处理 | Transformer、预训练 | 机器翻译、对话系统 |\n| 计算机视觉 | CNN、目标检测 | 自动驾驶、医学影像 |",
     "现代AI以数据驱动的方法为主，深度学习通过大规模数据和计算资源训练神经网络模型，在感知类任务上取得了超越人类的表现。大语言模型(LLM)的出现标志着AI进入新阶段。",
     "python", "from collections import deque\n\ndef bfs_search(graph, start, goal):\n    queue = deque([(start, [start])])\n    visited = {start}\n    while queue:\n        node, path = queue.popleft()\n        if node == goal:\n            return path\n        for neighbor in graph[node]:\n            if neighbor not in visited:\n                visited.add(neighbor)\n                queue.append((neighbor, path + [neighbor]))\n    return None\n\ngraph = {'A': ['B', 'C'], 'B': ['D'], 'C': ['D'], 'D': []}\nprint(bfs_search(graph, 'A', 'D'))",
     ["图灵测试是判断机器智能的经典标准", "强AI与弱AI的区别在于是否具有真正的理解能力",
      "AI伦理问题包括偏见、隐私、就业影响等", "大语言模型正在改变AI的应用格局"],
     ["从AI历史入手理解学科发展脉络", "动手实现经典搜索算法", "关注AI前沿论文和技术动态", "思考AI的伦理和社会影响", "结合具体应用场景学习AI技术"]),

    "数据挖掘": ("⛏️ ", ["理解数据挖掘的基本流程和方法", "掌握分类、聚类、关联规则等核心算法", "学会数据预处理和特征工程", "能够使用Python进行数据挖掘实践"],
     "数据挖掘是从大量数据中发现有价值模式和知识的过程，融合了统计学、机器学习和数据库技术。数据挖掘广泛应用于商业智能、金融风控、医疗诊断等领域。",
     "| 任务类型 | 目标 | 典型算法 |\n|---------|------|----------|\n| 分类 | 预测离散标签 | 决策树、SVM、随机森林 |\n| 回归 | 预测连续值 | 线性回归、岭回归 |\n| 聚类 | 发现数据分组 | K-Means、DBSCAN |\n| 关联规则 | 发现项集关系 | Apriori、FP-Growth |",
     "数据挖掘的核心流程包括：数据收集→数据预处理→特征选择→模型训练→模型评估→知识应用。数据质量直接影响挖掘效果，预处理往往占80%的工作量。",
     "python", "from sklearn.ensemble import RandomForestClassifier\nfrom sklearn.model_selection import train_test_split\nfrom sklearn.metrics import classification_report\n\nX_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3)\nclf = RandomForestClassifier(n_estimators=100, random_state=42)\nclf.fit(X_train, y_train)\ny_pred = clf.predict(X_test)\nprint(classification_report(y_test, y_pred))",
     ["数据预处理包括缺失值处理、异常值检测、数据标准化", "特征选择可以降低维度、提高模型性能",
      "关联规则的支撑度和置信度是关键指标", "注意数据挖掘中的隐私保护问题"],
     ["重视数据质量，垃圾进垃圾出", "先做探索性数据分析(EDA)再建模", "尝试多种算法对比效果", "关注模型的可解释性", "学习数据可视化辅助分析"]),

    "物联网技术": ("📡 ", ["理解物联网的体系架构和关键技术", "掌握传感器和嵌入式系统基础", "了解物联网通信协议和数据传输", "学会物联网应用系统的设计方法"],
     "物联网(IoT)是通过传感器、通信网络和计算平台实现物物互联的技术体系。物联网将物理世界与数字世界融合，广泛应用于智能家居、工业4.0、智慧城市等场景。",
     "| 通信技术 | 传输距离 | 功耗 | 典型应用 |\n|---------|---------|------|----------|\n| WiFi | 中 | 高 | 智能家居 |\n| Bluetooth | 短 | 低 | 可穿戴设备 |\n| ZigBee | 短 | 极低 | 传感器网络 |\n| LoRa | 长 | 极低 | 智慧农业 |\n| 5G | 长 | 中 | 车联网 |",
     "物联网架构分为感知层、网络层和应用层。感知层采集数据，网络层传输数据，应用层处理和展示数据。选择通信技术需综合考虑距离、功耗、带宽和成本。",
     "python", "import json\n\nclass IoTDevice:\n    def __init__(self, device_id, device_type):\n        self.device_id = device_id\n        self.device_type = device_type\n        self.status = 'offline'\n        self.data = {}\n\n    def update_sensor(self, sensor_data):\n        self.data.update(sensor_data)\n        self.status = 'online'\n\n    def to_json(self):\n        return json.dumps({'id': self.device_id, 'type': self.device_type, 'status': self.status, 'data': self.data})\n\ndevice = IoTDevice('sensor_001', 'temperature')\ndevice.update_sensor({'temp': 25.5, 'humidity': 60})\nprint(device.to_json())",
     ["物联网安全是重要挑战，设备容易受到攻击", "边缘计算减少数据传输延迟和带宽消耗",
      "MQTT是物联网最常用的轻量级消息协议", "设备管理是大规模物联网部署的关键"],
     ["从Arduino/树莓派入手实践物联网开发", "学习MQTT协议和消息中间件", "关注物联网安全防护技术", "了解边缘计算与云计算的协同", "参与物联网开源项目积累经验"]),

    "区块链技术": ("⛓️ ", ["理解区块链的基本原理和核心机制", "掌握共识算法和智能合约概念", "了解区块链的类型和应用场景", "认识区块链技术的挑战和前沿发展"],
     "区块链是一种去中心化的分布式账本技术，通过密码学和共识机制保证数据的不可篡改和透明可追溯。区块链技术最初应用于比特币，现已扩展到金融、供应链、数字身份等多个领域。",
     "| 共识算法 | 特点 | 典型应用 |\n|---------|------|----------|\n| PoW | 计算密集、安全 | 比特币 |\n| PoS | 权益质押、节能 | 以太坊2.0 |\n| DPoS | 代理投票、高效 | EOS |\n| PBFT | 容错性强、快速 | 联盟链 |",
     "共识算法解决分布式系统中节点如何达成一致的问题。PoW通过算力竞争保证安全但能耗大，PoS通过权益质押降低能耗，PBFT适合联盟链的许可环境。",
     "python", "import hashlib\nimport time\n\nclass Block:\n    def __init__(self, index, data, previous_hash):\n        self.index = index\n        self.timestamp = time.time()\n        self.data = data\n        self.previous_hash = previous_hash\n        self.nonce = 0\n        self.hash = self.compute_hash()\n\n    def compute_hash(self):\n        block_string = f'{self.index}{self.timestamp}{self.data}{self.previous_hash}{self.nonce}'\n        return hashlib.sha256(block_string.encode()).hexdigest()\n\nprint(Block(0, 'Genesis', '0').hash)",
     ["区块链不可篡改但不意味着数据一定正确", "智能合约漏洞可能导致严重资金损失",
      "公链、联盟链和私有链各有适用场景", "区块链性能(TPS)仍是主要技术挑战"],
     ["从比特币白皮书入手理解区块链原理", "学习Solidity语言编写智能合约", "关注DeFi和NFT等新兴应用", "了解区块链监管政策", "实践部署简单的区块链网络"]),

    "移动应用开发": ("📱 ", ["理解移动应用开发的基本架构和模式", "掌握Android或iOS开发基础", "了解跨平台开发框架(React Native/Flutter)", "学会移动端UI设计和用户体验优化"],
     "移动应用开发是为智能手机和平板电脑创建应用程序的技术领域。随着移动互联网的普及，移动应用已成为人们日常生活的重要组成部分，涵盖社交、购物、娱乐、办公等方方面面。",
     "| 开发方式 | 语言 | 优势 | 劣势 |\n|---------|------|------|------|\n| 原生Android | Kotlin/Java | 性能最优 | 仅Android |\n| 原生iOS | Swift | 体验最佳 | 仅iOS |\n| React Native | JavaScript | 跨平台 | 性能略低 |\n| Flutter | Dart | 跨平台+高性能 | 生态较新 |",
     "原生开发能充分利用平台特性，性能和体验最优；跨平台框架一套代码多端运行，开发效率高但可能牺牲部分性能。选择取决于项目需求、团队技能和时间预算。",
     "dart", "import 'package:flutter/material.dart';\n\nvoid main() => runApp(MyApp());\n\nclass MyApp extends StatelessWidget {\n  @override\n  Widget build(BuildContext context) {\n    return MaterialApp(\n      home: Scaffold(\n        appBar: AppBar(title: Text('学习卡片')),\n        body: Center(\n          child: Card(\n            child: ListTile(\n              leading: Icon(Icons.school),\n              title: Text('移动开发'),\n              subtitle: Text('Flutter跨平台实践'),\n            ),\n          ),\n        ),\n      ),\n    );\n  }\n}",
     ["移动端需考虑屏幕适配和性能优化", "Material Design和Human Interface Guidelines是设计规范",
      "移动应用需处理生命周期和状态管理", "注意用户隐私和数据安全合规"],
     ["选择一个平台深入学习再扩展", "重视UI/UX设计，用户体验是关键", "学习状态管理方案(Provider/Bloc/Redux)", "关注移动端性能优化技巧", "实践完整项目从设计到发布"]),

    "计算机图形学": ("🎮 ", ["理解图形渲染管线的基本流程", "掌握2D/3D图形变换和投影方法", "了解光照模型和着色技术", "学会使用OpenGL/WebGL进行图形编程"],
     "计算机图形学是研究如何在计算机中表示、生成和处理图形的学科。从游戏渲染到电影特效，从CAD设计到虚拟现实，图形学技术无处不在。",
     "| 渲染阶段 | 功能 | 关键技术 |\n|---------|------|----------|\n| 顶点处理 | 坐标变换 | MVP矩阵变换 |\n| 光栅化 | 图元→像素 | 三角形遍历 |\n| 片段处理 | 着色计算 | 光照模型 |\n| 输出合并 | 深度测试 | Alpha混合 |",
     "渲染管线将3D场景数据转换为2D屏幕图像。顶点着色器进行坐标变换，光栅化将几何图元转换为片段，片段着色器计算每个像素的颜色，最后进行深度测试和混合输出。",
     "python", "import numpy as np\n\ndef perspective_matrix(fov, aspect, near, far):\n    f = 1.0 / np.tan(np.radians(fov) / 2)\n    matrix = np.zeros((4, 4))\n    matrix[0, 0] = f / aspect\n    matrix[1, 1] = f\n    matrix[2, 2] = (far + near) / (near - far)\n    matrix[2, 3] = 2 * far * near / (near - far)\n    matrix[3, 2] = -1\n    return matrix\n\nproj = perspective_matrix(60, 16/9, 0.1, 100)\nprint('透视投影矩阵:')\nprint(proj)",
     ["齐次坐标将平移统一为矩阵乘法", "Z-buffer算法解决隐藏面消除问题",
      "Phong光照模型包含环境光、漫反射、镜面反射", "纹理映射增加表面细节而不增加几何复杂度"],
     ["从2D图形变换入手理解矩阵运算", "使用WebGL/OpenGL实践渲染管线", "学习Shader编程理解GPU渲染流程", "关注实时光线追踪等前沿技术", "结合游戏引擎(Unity/Unreal)学习"]),

    "人机交互设计": ("👆 ", ["理解人机交互的基本原理和设计原则", "掌握用户研究和可用性评估方法", "学会交互设计原型制作", "了解多模态交互和前沿交互技术"],
     "人机交互设计关注人与计算机系统之间的交互过程，目标是创造易用、高效、令人愉悦的用户体验。好的交互设计能让技术更好地服务于人。",
     "| 设计原则 | 含义 | 示例 |\n|---------|------|------|\n| 可见性 | 功能对用户可见 | 明显的操作按钮 |\n| 反馈 | 操作有即时响应 | 加载进度条 |\n| 一致性 | 界面风格统一 | 相同的图标含义 |\n| 容错性 | 防止和恢复错误 | 撤销操作 |",
     "交互设计的核心是以用户为中心。通过用户研究了解需求，通过原型迭代验证设计，通过可用性测试评估效果。设计过程应持续收集用户反馈并优化。",
     "html", '<form id="login" style="max-width:300px;margin:20px auto;">\n  <div style="margin-bottom:12px;">\n    <label>用户名</label>\n    <input type="text" required placeholder="请输入用户名"\n      style="width:100%;padding:8px;border:1px solid #ccc;border-radius:4px;">\n  </div>\n  <div style="margin-bottom:12px;">\n    <label>密码</label>\n    <input type="password" required placeholder="请输入密码"\n      style="width:100%;padding:8px;border:1px solid #ccc;border-radius:4px;">\n  </div>\n  <button type="submit"\n    style="width:100%;padding:10px;background:#4CAF50;color:#fff;border:none;border-radius:4px;">\n    登录\n  </button>\n</form>',
     ["尼尔森十大可用性原则是设计的黄金准则", "用户测试5人即可发现80%的可用性问题",
      "信息架构决定用户导航的效率", "无障碍设计让更多用户受益"],
     ["培养同理心，站在用户角度思考", "学习Figma/Sketch等设计工具", "多做可用性测试，用数据驱动设计", "关注设计系统(Design System)的构建", "了解心理学基础提升设计洞察力"]),

    "网络安全攻防": ("🛡️ ", ["理解网络安全攻防的基本概念和流程", "掌握常见漏洞类型的原理和利用方式", "学会基本的渗透测试方法和工具", "了解安全防御体系和应急响应"],
     "网络安全攻防是研究网络攻击技术与防御策略的领域。攻防对抗中，攻击者寻找系统漏洞获取未授权访问，防御者构建安全体系保护系统。理解攻击才能更好地防御。",
     "| 攻击类型 | 原理 | 防御措施 |\n|---------|------|----------|\n| SQL注入 | 恶意SQL语句 | 参数化查询 |\n| XSS | 注入恶意脚本 | 输入过滤+输出编码 |\n| CSRF | 伪造用户请求 | CSRF Token |\n| 命令注入 | 执行系统命令 | 输入白名单 |",
     "Web安全漏洞多源于不安全的输入处理。防御的核心原则是：永远不信任用户输入，所有输入必须验证和过滤。纵深防御策略通过多层安全措施降低风险。",
     "python", "import re\n\ndef sanitize_input(user_input):\n    dangerous_patterns = [r'<script.*?>.*?</script>', r'javascript:', r'on\\w+\\s*=']\n    cleaned = user_input\n    for pattern in dangerous_patterns:\n        cleaned = re.sub(pattern, '', cleaned, flags=re.IGNORECASE)\n    return cleaned\n\ntest_input = '<script>alert(1)</script>Hello'\nprint(f'原始: {test_input}')\nprint(f'过滤: {sanitize_input(test_input)}')",
     ["渗透测试需获得授权，未授权攻击违法", "OWASP Top 10是Web安全风险的标准参考",
      "零信任架构是现代安全防御的趋势", "安全是一个持续的过程，不是一次性工作"],
     ["在合法环境中练习攻防技术(CTF/靶场)", "学习使用Burp Suite等安全工具", "关注CVE漏洞信息和安全公告", "理解攻击链才能构建有效防御", "遵守法律法规和职业道德"]),

    "自然语言处理": ("💬 ", ["理解自然语言处理的基本任务和方法", "掌握文本预处理和特征表示技术", "了解预训练语言模型(BERT/GPT)的原理", "学会使用NLP工具解决实际问题"],
     "自然语言处理(NLP)是让计算机理解和生成人类语言的技术。从机器翻译到智能对话，从文本分类到情感分析，NLP技术正深刻改变人机交互方式。",
     "| 技术阶段 | 代表方法 | 特点 |\n|---------|---------|------|\n| 规则方法 | 正则表达式、语法树 | 精确但覆盖面窄 |\n| 统计方法 | HMM、CRF | 数据驱动、泛化性好 |\n| 深度学习 | RNN、CNN | 自动特征学习 |\n| 预训练模型 | BERT、GPT | 大规模预训练+微调 |",
     "预训练语言模型通过在大规模文本上自监督学习语言知识，再通过微调适配下游任务。BERT采用掩码语言模型，GPT采用自回归生成，两者代表了NLP的两大范式。",
     "python", "from collections import Counter\nimport re\n\ndef tokenize(text):\n    text = text.lower()\n    tokens = re.findall(r'\\w+', text)\n    return tokens\n\ndef compute_tf(tokens):\n    counter = Counter(tokens)\n    total = len(tokens)\n    return {word: count / total for word, count in counter.items()}\n\ntext = '自然语言处理是人工智能的重要分支'\ntokens = tokenize(text)\nprint(f'词频: {compute_tf(tokens)}')",
     ["中文分词是NLP的基础任务，jieba是常用工具", "词向量(Word2Vec/GloVe)将词语映射为稠密向量",
      "Transformer架构是现代NLP的基石", "大语言模型(LLM)正在重塑NLP应用范式"],
     ["从文本分类任务入手学习NLP", "使用HuggingFace Transformers库快速上手", "理解注意力机制是掌握现代NLP的关键", "关注中文NLP的特殊挑战(分词、语义)", "实践端到端的NLP项目"]),

    "大数据技术": ("📊 ", ["理解大数据的基本概念和技术体系", "掌握Hadoop和Spark等核心框架", "了解分布式存储和计算原理", "学会大数据处理流程和分析方法"],
     "大数据技术是处理海量、高速、多样化数据的技