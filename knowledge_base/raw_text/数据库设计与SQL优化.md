# 数据库设计与SQL优化

## 概述

数据库是现代软件系统的核心基础设施，几乎所有的业务应用都离不开数据的持久化存储与高效查询。数据库设计决定了系统的数据质量、扩展能力和维护成本，而SQL优化则直接影响系统的响应速度和并发承载能力。一个设计糟糕的数据库，即使投入再多的硬件资源也难以获得良好的性能；反之，优秀的设计配合精准的优化策略，能让普通硬件发挥出惊人的性能。

本课程将从数据库设计的理论基础（范式理论、ER建模）出发，深入到存储引擎层面的索引原理，再到实战层面的查询优化和事务管理，构建完整的数据库知识体系。

> "数据库设计的核心不是技术，而是对业务的理解。最好的数据库设计是让数据自然地反映业务本质。" —— Joe Celko

## 目录导航

| 章节 | 核心内容 | 难度 |
|------|----------|------|
| [一、范式理论与反范式设计](#一范式理论与反范式设计) | 1NF/2NF/3NF、反范式决策框架 | ⭐⭐ |
| [二、ER建模与数据库设计流程](#二er建模与数据库设计流程) | 实体-关系模型、基数约束、中间表 | ⭐⭐ |
| [三、索引原理与设计策略](#三索引原理与设计策略) | B+树、聚簇索引、最左前缀、覆盖索引、EXPLAIN | ⭐⭐⭐ |
| [四、SQL查询优化](#四sql查询优化) | 深分页、子查询改写、批量操作、窗口函数 | ⭐⭐⭐ |
| [五、事务与隔离级别](#五事务与隔离级别) | ACID、MVCC、乐观锁、分布式事务 | ⭐⭐⭐⭐ |
| [重点难点分析](#重点难点分析) | MVCC原理、锁机制、死锁处理 | ⭐⭐⭐⭐ |
| [知识拓展](#知识拓展) | 分库分表、读写分离 | ⭐⭐⭐ |

## 学习目标

1. 掌握数据库范式理论，能进行合理的反范式设计
2. 熟练使用ER建模方法设计数据库结构
3. 深入理解B+树索引原理，能设计高效的索引策略
4. 掌握SQL查询优化技巧，能分析和优化慢查询
5. 理解事务ACID特性和隔离级别，处理并发问题

## 核心知识点

### 一、范式理论与反范式设计

#### 概念定义

**数据库范式（Normal Form）** 是一组规则，用于减少数据冗余和消除异常（插入异常、更新异常、删除异常）。最常用的范式包括第一范式（1NF）、第二范式（2NF）和第三范式（3NF）。**反范式设计** 则是在特定场景下有意违反范式规则，通过增加冗余来提升查询性能。

#### 详细解释

**三大范式详解**：

| 范式 | 核心要求 | 解决的问题 |
|------|----------|------------|
| 1NF | 属性不可再分（原子性） | 消除重复组，每个字段只存一个值 |
| 2NF | 消除非主属性对候选键的部分依赖 | 消除部分函数依赖，要求非主属性完全依赖于主键 |
| 3NF | 消除非主属性对候选键的传递依赖 | 消除传递函数依赖，非主属性不依赖于其他非主属性 |

```sql
-- ============ 反范式示例：电商订单系统 ============

-- 严格3NF设计（5张表，查询需要多表JOIN）
CREATE TABLE customers (
    customer_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE products (
    product_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(200) NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    stock INT DEFAULT 0,
    category_id INT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE orders (
    order_id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id INT NOT NULL,
    order_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    total_amount DECIMAL(10, 2),
    status ENUM('pending', 'paid', 'shipped', 'completed', 'cancelled') DEFAULT 'pending',
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE order_items (
    item_id INT PRIMARY KEY AUTO_INCREMENT,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- 反范式设计：在order_items中冗余product_name
-- 优点：查询订单详情无需JOIN products表
-- 缺点：产品改名需要同步更新所有历史记录
ALTER TABLE order_items ADD COLUMN product_name VARCHAR(200) NOT NULL AFTER product_id;

-- 反范式设计：在orders中冗余customer_name
ALTER TABLE orders ADD COLUMN customer_name VARCHAR(100) NOT NULL AFTER customer_id;

-- 查询对比：3NF需要3表JOIN
SELECT o.order_id, c.name AS customer_name, p.name AS product_name,
       oi.quantity, oi.unit_price
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE o.order_id = 1001;

-- 反范式只需1表查询
SELECT order_id, customer_name, product_name, quantity, unit_price
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
WHERE o.order_id = 1001;
```

**反范式设计决策框架**：

| 场景 | 建议 | 原因 |
|------|------|------|
| 读多写少（如报表） | 适当反范式 | 减少JOIN，提升查询速度 |
| 写多读少（如日志） | 严格范式 | 避免更新异常，保证数据一致性 |
| 历史数据不变（如订单快照） | 冗余快照 | 产品价格变动不影响历史订单 |
| 高频查询字段 | 冗余到查询表 | 用空间换时间 |

#### 常见误区

| 误区 | 正确理解 |
|------|----------|
| 范式越高越好 | 3NF通常是最佳平衡点，BCNF/4NF/5NF在实际项目中很少使用 |
| 反范式就是不好的设计 | 反范式是性能优化的正当手段，关键是有意为之而非无意违反 |
| 所有表都必须满足3NF | 根据业务场景灵活选择，数据仓库甚至故意使用星型模型（反范式） |
| 冗余字段一定导致数据不一致 | 通过应用层事务或触发器可以保证冗余数据的一致性 |

---

### 二、ER建模与数据库设计流程

#### 概念定义

**ER建模（Entity-Relationship Modeling）** 是一种概念数据建模方法，通过实体（Entity）、属性（Attribute）和关系（Relationship）三个核心概念来描述现实世界的数据结构。ER图是数据库设计的核心交付物。

#### 详细解释

**ER建模三要素**：

1. **实体（Entity）**：现实世界中可区分的对象，如"学生"、"课程"
2. **属性（Attribute）**：实体的特征，如学生的"姓名"、"学号"
3. **关系（Relationship）**：实体之间的联系，如"选课"关系连接学生和课程

**关系类型的基数约束**：

| 关系类型 | 表示法 | 示例 |
|----------|--------|------|
| 一对一（1:1） | 一个实体A对应一个实体B | 用户↔身份证 |
| 一对多（1:N） | 一个实体A对应多个实体B | 班级↔学生 |
| 多对多（M:N） | 实体A和实体B互相多对应 | 学生↔课程 |

```sql
-- ============ 完整的大学选课系统ER模型转SQL ============

-- 实体：院系
CREATE TABLE departments (
    dept_id INT PRIMARY KEY AUTO_INCREMENT,
    dept_name VARCHAR(100) NOT NULL UNIQUE,
    dean_name VARCHAR(50),
    established_year INT,
    INDEX idx_dept_name (dept_name)
);

-- 实体：教师（与院系 1:N 关系）
CREATE TABLE teachers (
    teacher_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    title ENUM('助教', '讲师', '副教授', '教授') DEFAULT '讲师',
    dept_id INT NOT NULL,
    hire_date DATE NOT NULL,
    salary DECIMAL(10, 2),
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id),
    INDEX idx_dept (dept_id),
    INDEX idx_name (name)
);

-- 实体：学生（与院系 1:N 关系）
CREATE TABLE students (
    student_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    gender ENUM('男', '女'),
    birth_date DATE,
    dept_id INT NOT NULL,
    enrollment_year INT NOT NULL,
    email VARCHAR(100) UNIQUE,
    phone VARCHAR(20),
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id),
    INDEX idx_dept (dept_id),
    INDEX idx_name (name),
    INDEX idx_enrollment (enrollment_year)
);

-- 实体：课程
CREATE TABLE courses (
    course_id INT PRIMARY KEY AUTO_INCREMENT,
    course_name VARCHAR(100) NOT NULL,
    credits DECIMAL(2, 1) NOT NULL CHECK (credits > 0 AND credits <= 10),
    dept_id INT NOT NULL,
    prerequisite_id INT,
    description TEXT,
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id),
    FOREIGN KEY (prerequisite_id) REFERENCES courses(course_id),
    INDEX idx_dept (dept_id),
    INDEX idx_name (course_name)
);

-- 关系：开课（教师 1:N 课程）
CREATE TABLE course_offerings (
    offering_id INT PRIMARY KEY AUTO_INCREMENT,
    course_id INT NOT NULL,
    teacher_id INT NOT NULL,
    semester VARCHAR(20) NOT NULL,
    classroom VARCHAR(50),
    max_students INT DEFAULT 50,
    current_students INT DEFAULT 0,
    FOREIGN KEY (course_id) REFERENCES courses(course_id),
    FOREIGN KEY (teacher_id) REFERENCES teachers(teacher_id),
    UNIQUE KEY uk_course_semester (course_id, semester, teacher_id),
    INDEX idx_semester (semester),
    INDEX idx_teacher (teacher_id)
);

-- 关系：选课（学生 M:N 开课）
CREATE TABLE enrollments (
    enrollment_id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT NOT NULL,
    offering_id INT NOT NULL,
    enrollment_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    grade DECIMAL(4, 1) CHECK (grade >= 0 AND grade <= 100),
    status ENUM('enrolled', 'dropped', 'completed') DEFAULT 'enrolled',
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (offering_id) REFERENCES course_offerings(offering_id),
    UNIQUE KEY uk_student_offering (student_id, offering_id),
    INDEX idx_student (student_id),
    INDEX idx_offering (offering_id),
    INDEX idx_grade (grade)
);
```

#### 常见误区

| 误区 | 正确理解 |
|------|----------|
| M:N关系直接建两个外键 | M:N关系必须通过中间表实现，中间表可携带关系属性（如选课时间、成绩） |
| ER图建完就结束 | ER图是概念设计，还需要逻辑设计（范式化）和物理设计（索引、分区） |
| 所有属性都放在实体表 | 某些属性可能是关系属性，如"选课时间"属于选课关系而非学生或课程 |
| 外键一定需要 | 高并发场景下可考虑应用层保证一致性，去掉外键减少锁争用 |

---

### 三、索引原理与设计策略

#### 概念定义

**索引（Index）** 是数据库中用于加速数据检索的数据结构。MySQL InnoDB引擎默认使用B+树作为索引结构。理解索引的底层原理是进行SQL优化的基础。

#### 详细解释

**B+树索引结构**：

B+树是B树的变体，所有数据都存储在叶子节点，非叶子节点只存储索引键值。InnoDB的B+树索引有以下关键特性：

1. **叶子节点形成双向链表**：支持高效的范围查询
2. **非叶子节点只存键值**：单个页能容纳更多键值，树更矮，IO更少
3. **页大小默认16KB**：InnoDB的IO基本单位
4. **三层B+树可存储约2000万行**：假设主键BIGINT(8字节)+指针(6字节)，一个页约存1170个键值，叶子节点存约16条记录（1KB/条），1170×1170×16≈2190万

**聚簇索引 vs 二级索引**：

| 特性 | 聚簇索引（主键索引） | 二级索引（非主键索引） |
|------|----------------------|------------------------|
| 叶子节点存储 | 完整行数据 | 主键值 + 索引列值 |
| 每张表数量 | 只能有一个 | 可以有多个 |
| 查询方式 | 直接获取数据 | 需回表查询（通过主键再查聚簇索引） |
| 插入顺序 | 按主键顺序存储 | 无序 |
| 范围查询 | 高效（物理连续） | 需逐条回表 |

```sql
-- ============ 索引设计实战 ============

-- 准备测试数据
CREATE TABLE user_actions (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    action_type TINYINT NOT NULL COMMENT '1-浏览 2-点击 3-购买 4-评价',
    product_id INT NOT NULL,
    action_time DATETIME NOT NULL,
    ip_address VARCHAR(45),
    device_type TINYINT COMMENT '1-PC 2-移动 3-平板',
    amount DECIMAL(10, 2) COMMENT '购买金额',
    INDEX idx_user_time (user_id, action_time),
    INDEX idx_product (product_id),
    INDEX idx_action_time (action_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 场景1：等值查询 —— 使用索引
EXPLAIN SELECT * FROM user_actions WHERE user_id = 10086;
-- type: ref, key: idx_user_time

-- 场景2：联合索引最左前缀原则
-- idx_user_time(user_id, action_time) 可以覆盖以下查询：
EXPLAIN SELECT * FROM user_actions WHERE user_id = 10086 AND action_time > '2025-01-01';
-- type: range, key: idx_user_time ✓

-- 但不能覆盖以下查询（跳过了user_id）：
EXPLAIN SELECT * FROM user_actions WHERE action_time > '2025-01-01';
-- type: ALL, key: NULL ✗ 全表扫描！

-- 场景3：覆盖索引（避免回表）
-- 查询只需要索引中包含的列，无需回表
EXPLAIN SELECT user_id, action_time FROM user_actions WHERE user_id = 10086;
-- Extra: Using index ✓ 覆盖索引，无需回表

-- 场景4：索引失效的常见情况

-- 4.1 对索引列使用函数
SELECT * FROM user_actions WHERE DATE(action_time) = '2025-01-15';  -- ✗ 索引失效
SELECT * FROM user_actions WHERE action_time >= '2025-01-15' AND action_time < '2025-01-16';  -- ✓ 索引有效

-- 4.2 隐式类型转换
SELECT * FROM user_actions WHERE user_id = '10086';  -- ✗ 字符串转数字，索引可能失效
SELECT * FROM user_actions WHERE user_id = 10086;    -- ✓ 类型匹配

-- 4.3 LIKE以通配符开头
SELECT * FROM user_actions WHERE ip_address LIKE '192.168%';  -- ✓ 可以用索引
SELECT * FROM user_actions WHERE ip_address LIKE '%168.1%';   -- ✗ 索引失效

-- 4.4 OR条件包含非索引列
SELECT * FROM user_actions WHERE user_id = 10086 OR amount > 1000;  -- ✗ amount无索引，全表扫描

-- 场景5：优化 —— 为高频查询创建合适的索引
ALTER TABLE user_actions ADD INDEX idx_user_type_time (user_id, action_type, action_time);

-- 场景6：使用EXPLAIN分析查询计划
EXPLAIN FORMAT=JSON
SELECT ua.user_id, COUNT(*) AS action_count
FROM user_actions ua
WHERE ua.action_time BETWEEN '2025-01-01' AND '2025-12-31'
  AND ua.action_type = 3
GROUP BY ua.user_id
HAVING action_count > 10
ORDER BY action_count DESC
LIMIT 20;
```

**EXPLAIN输出关键字段解读**：

| 字段 | 含义 | 优化关注点 |
|------|------|------------|
| type | 访问类型 | 从好到差：system > const > eq_ref > ref > range > index > ALL |
| key | 实际使用的索引 | NULL表示未使用索引 |
| rows | 预估扫描行数 | 越小越好 |
| Extra | 额外信息 | Using index(覆盖索引)、Using filesort(需优化)、Using temporary(需优化) |

#### 常见误区

| 误区 | 正确理解 |
|------|----------|
| 索引越多越好 | 索引占用磁盘空间，增删改需要维护索引，过多索引反而降低写入性能 |
| 联合索引的列顺序无所谓 | 最左前缀原则决定索引可用性，区分度高的列放前面 |
| 主键用UUID性能好 | UUID无序导致B+树频繁页分裂，自增主键追加写入更高效 |
| 建了索引就一定走索引 | 优化器基于成本选择执行计划，数据量小时全表扫描可能更快 |

---

### 四、SQL查询优化

#### 概念定义

**SQL查询优化** 是通过改写SQL语句、调整索引策略、优化数据库配置等手段，降低查询的资源消耗和响应时间。优化的核心是减少磁盘IO和CPU计算量。

#### 详细解释

```sql
-- ============ 查询优化实战案例 ============

-- 案例1：分页查询优化 —— 深分页问题
-- 问题：LIMIT 1000000, 10 需要扫描1000010行
SELECT * FROM user_actions ORDER BY id LIMIT 1000000, 10;  -- ✗ 极慢

-- 方案A：延迟关联（先查主键，再回表）
SELECT ua.* FROM user_actions ua
INNER JOIN (
    SELECT id FROM user_actions ORDER BY id LIMIT 1000000, 10
) AS tmp ON ua.id = tmp.id;  -- ✓ 子查询走覆盖索引

-- 方案B：游标分页（记住上次位置）
SELECT * FROM user_actions WHERE id > 1000000 ORDER BY id LIMIT 10;  -- ✓ 最优

-- 案例2：子查询优化
-- 问题：IN子查询可能导致临时表
SELECT * FROM students WHERE dept_id IN (
    SELECT dept_id FROM departments WHERE established_year > 2000
);  -- ✗ 可能低效

-- 优化：改为JOIN
SELECT s.* FROM students s
INNER JOIN departments d ON s.dept_id = d.dept_id
WHERE d.established_year > 2000;  -- ✓ 通常更快

-- 案例3：GROUP BY优化
-- 问题：临时表 + 文件排序
SELECT user_id, action_type, COUNT(*) AS cnt
FROM user_actions
GROUP BY user_id, action_type
ORDER BY cnt DESC;  -- 可能Using temporary + Using filesort

-- 优化：利用联合索引的有序性
-- 如果有索引idx_user_type_time(user_id, action_type, action_time)
-- MySQL可以利用索引的有序性避免临时表

-- 案例4：批量操作优化
-- 逐条INSERT（1000次网络往返）
-- INSERT INTO students (name, dept_id) VALUES ('张三', 1);
-- INSERT INTO students (name, dept_id) VALUES ('李四', 1);
-- ... 重复1000次

-- 批量INSERT（1次网络往返）
INSERT INTO students (name, dept_id) VALUES
    ('张三', 1), ('李四', 1), ('王五', 2), ('赵六', 1),
    ('钱七', 3), ('孙八', 2), ('周九', 1), ('吴十', 3);  -- ✓ 批量插入

-- 案例5：避免SELECT *
-- 问题：返回不需要的列，增加网络传输和回表次数
SELECT * FROM user_actions WHERE user_id = 10086;  -- ✗

-- 优化：只查需要的列（可能走覆盖索引）
SELECT user_id, action_type, action_time
FROM user_actions
WHERE user_id = 10086;  -- ✓

-- 案例6：COUNT优化
SELECT COUNT(*) FROM user_actions;  -- InnoDB需要遍历二级索引
SELECT COUNT(id) FROM user_actions;  -- 同上

-- 优化：如果只需要判断是否存在
SELECT 1 FROM user_actions WHERE user_id = 10086 LIMIT 1;  -- ✓ 找到即停

-- 案例7：使用窗口函数替代子查询（MySQL 8.0+）
-- 问题：查找每个部门薪资最高的教师（传统写法）
SELECT t.*
FROM teachers t
INNER JOIN (
    SELECT dept_id, MAX(salary) AS max_salary
    FROM teachers
    GROUP BY dept_id
) AS dept_max ON t.dept_id = dept_max.dept_id AND t.salary = dept_max.max_salary;

-- 优化：窗口函数（一次扫描完成）
SELECT * FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rn
    FROM teachers
) ranked WHERE rn = 1;  -- ✓ 更简洁高效
```

#### 常见误区

| 误区 | 正确理解 |
|------|----------|
| `COUNT(1)`比`COUNT(*)`快 | InnoDB中两者等价，都选择最小的非聚簇索引遍历 |
| JOIN一定比子查询快 | 现代优化器会自动改写，需用EXPLAIN验证 |
| 索引越多查询越快 | 写入时需维护索引，过多索引降低DML性能 |
| 存储过程比应用层SQL快 | 现代应用中存储过程难以调试和维护，通常推荐应用层处理逻辑 |

---

### 五、事务与隔离级别

#### 概念定义

**事务（Transaction）** 是数据库操作的逻辑单元，由一组SQL操作组成，具有ACID特性。**隔离级别（Isolation Level）** 定义了事务之间的可见性规则，不同级别在数据一致性和并发性能之间做出不同的权衡。

#### 详细解释

**ACID特性**：

| 特性 | 含义 | 实现机制 |
|------|------|----------|
| 原子性（Atomicity） | 事务中的操作要么全部成功，要么全部回滚 | undo log（回滚日志） |
| 一致性（Consistency） | 事务将数据库从一个一致状态转换到另一个一致状态 | 应用层约束 + 数据库约束 |
| 隔离性（Isolation） | 并发事务之间互不干扰 | 锁机制 + MVCC |
| 持久性（Durability） | 事务提交后数据永久保存 | redo log（重做日志） |

**四种隔离级别**：

| 隔离级别 | 脏读 | 不可重复读 | 幻读 | 性能 |
|----------|------|------------|------|------|
| READ UNCOMMITTED | ✓可能 | ✓可能 | ✓可能 | 最高 |
| READ COMMITTED | ✗不可能 | ✓可能 | ✓可能 | 高 |
| **REPEATABLE READ** | ✗不可能 | ✗不可能 | ✓可能(InnoDB基本避免) | 中 |
| SERIALIZABLE | ✗不可能 | ✗不可能 | ✗不可能 | 最低 |

```sql
-- ============ 事务与隔离级别实战 ============

-- 查看当前隔离级别
SELECT @@transaction_isolation;

-- 设置隔离级别
SET SESSION TRANSACTION ISOLATION LEVEL REPEATABLE READ;

-- ============ 场景1：银行转账（原子性） ============
START TRANSACTION;

-- 从账户A扣款
UPDATE accounts SET balance = balance - 1000 WHERE account_id = 'A';

-- 模拟异常：如果此处系统崩溃，事务自动回滚，A的余额不会改变

-- 向账户B加款
UPDATE accounts SET balance = balance + 1000 WHERE account_id = 'B';

-- 只有两条SQL都成功才提交
COMMIT;

-- ============ 场景2：不可重复读演示 ============
-- 会话1
SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED;
START TRANSACTION;
SELECT balance FROM accounts WHERE account_id = 'A';  -- 结果: 5000

-- 会话2（同时执行）
UPDATE accounts SET balance = 4000 WHERE account_id = 'A';
COMMIT;

-- 会话1（再次查询，同一事务中结果不同！）
SELECT balance FROM accounts WHERE account_id = 'A';  -- 结果: 4000（不可重复读）
COMMIT;

-- ============ 场景3：REPEATABLE READ避免不可重复读 ============
-- 会话1
SET SESSION TRANSACTION ISOLATION LEVEL REPEATABLE READ;
START TRANSACTION;
SELECT balance FROM accounts WHERE account_id = 'A';  -- 结果: 5000

-- 会话2
UPDATE accounts SET balance = 4000 WHERE account_id = 'A';
COMMIT;

-- 会话1（MVCC快照读，结果不变）
SELECT balance FROM accounts WHERE account_id = 'A';  -- 结果: 5000 ✓
COMMIT;

-- ============ 场景4：InnoDB MVCC原理 ============
-- 每行数据有两个隐藏列：
-- DB_TRX_ID: 最近修改该行的事务ID
-- DB_ROLL_PTR: 回滚指针，指向undo log中的前一个版本

-- READ COMMITTED: 每次SELECT生成新的Read View
-- REPEATABLE READ: 第一次SELECT生成Read View，后续复用

-- ============ 场景5：乐观锁实现并发控制 ============
CREATE TABLE products_lock (
    product_id INT PRIMARY KEY,
    name VARCHAR(100),
    stock INT NOT NULL,
    version INT NOT NULL DEFAULT 0,
    price DECIMAL(10, 2)
);

-- 乐观锁扣库存（CAS模式）
UPDATE products_lock
SET stock = stock - 1, version = version + 1
WHERE product_id = 1 AND version = 5 AND stock > 0;
-- 如果affected_rows = 0，说明版本已变或库存不足，需要重试

-- ============ 场景6：分布式事务思考 ============
-- 跨数据库事务无法使用本地事务，常见方案：
-- 1. 两阶段提交（2PC）：协调者统一决策，但存在阻塞问题
-- 2. TCC（Try-Confirm-Cancel）：业务层面实现，侵入性强
-- 3. Saga模式：长事务拆分为多个本地事务，每个事务有补偿操作
-- 4. 消息队列最终一致性：通过消息确保最终一致
```

#### 常见误区

| 误区 | 正确理解 |
|------|----------|
| REPEATABLE READ完全避免幻读 | InnoDB通过MVCC+Next-Key Lock基本避免，但特定场景下仍可能出现 |
| 事务越大越安全 | 长事务占用锁资源时间长，容易导致死锁和性能下降 |
| SERIALIZABLE最安全所以应该默认使用 | SERIALIZABLE性能极差，生产环境几乎不使用 |
| 只读操作不需要事务 | 只读事务可以设置`START TRANSACTION READ ONLY`，帮助优化器选择更好的执行计划 |

## 重点难点分析

### 1. MVCC实现原理

InnoDB的MVCC（多版本并发控制）是理解隔离级别的关键：

- **Undo Log版本链**：每次修改都保留旧版本在undo log中，通过`DB_ROLL_PTR`串联
- **Read View**：记录当前活跃事务ID列表，判断版本可见性的核心数据结构
- **可见性判断规则**：版本的事务ID < Read View中的最小活跃事务ID → 可见；版本的事务ID在活跃列表中 → 不可见，沿版本链继续查找

### 2. 锁机制

| 锁类型 | 粒度 | 用途 |
|--------|------|------|
| 共享锁（S锁） | 行级 | 读锁，允许多个事务同时读 |
| 排他锁（X锁） | 行级 | 写锁，阻塞其他读写 |
| 意向锁（IS/IX） | 表级 | 表明事务打算加行锁，快速判断表级冲突 |
| 间隙锁（Gap Lock） | 间隙 | 锁住索引间隙，防止幻读 |
| Next-Key Lock | 行+间隙 | InnoDB默认行锁算法，左开右闭区间 |

### 3. 死锁检测与处理

```sql
-- 查看最近一次死锁信息
SHOW ENGINE INNODB STATUS;

-- 死锁预防策略
-- 1. 按固定顺序访问表和行
-- 2. 保持事务简短
-- 3. 使用低隔离级别
-- 4. 为查询添加合适的索引（避免锁升级）
```

## 知识拓展

### 分库分表策略

当单表数据量超过千万级时，需要考虑分库分表：

| 策略 | 适用场景 | 优点 | 缺点 |
|------|----------|------|------|
| 垂直分表 | 字段过多，冷热数据明显 | 减少IO | 跨表查询 |
| 水平分表 | 数据量过大 | 分散压力 | 分布式事务、跨分片查询 |
| 垂直分库 | 业务耦合度高 | 独立扩展 | 跨库JOIN |
| 水平分库 | 单库性能瓶颈 | 极致扩展 | 分布式事务复杂 |

### 读写分离

通过主从复制实现读写分离，主库处理写操作，从库处理读操作：

- **异步复制**：主库写入后立即返回，从库异步同步（可能数据延迟）
- **半同步复制**：主库写入后等待至少一个从库确认接收（折中方案）
- **组复制**：基于Paxos协议的强一致性复制（MySQL Group Replication）

## 实用技巧与最佳实践

### SQL优化检查清单

| 检查项 | 优化方法 | 优先级 |
|--------|----------|--------|
| 是否使用`SELECT *` | 只查询需要的列，可能走覆盖索引 | 🔴 高 |
| WHERE条件是否走索引 | 使用EXPLAIN验证，避免索引失效 | 🔴 高 |
| 深分页是否优化 | 使用延迟关联或游标分页 | 🔴 高 |
| 批量操作是否合并 | INSERT使用批量插入，减少网络往返 | 🟡 中 |
| 子查询是否可改写为JOIN | 现代优化器会自动改写，但需EXPLAIN验证 | 🟡 中 |
| 是否有不必要的ORDER BY | 去掉不需要的排序，或利用索引有序性 | 🟡 中 |
| 大事务是否拆分 | 缩小事务范围，减少锁持有时间 | 🔴 高 |
| 连接是否使用keep-alive | 避免频繁建连的开销 | 🟢 低 |

### 索引设计速查表

| 场景 | 推荐索引类型 | 示例 |
|------|-------------|------|
| 等值查询 | 单列索引或联合索引前缀 | `WHERE user_id = 100` → `INDEX(user_id)` |
| 范围查询 | 联合索引，范围列放最后 | `WHERE user_id = 100 AND time > '2025-01-01'` → `INDEX(user_id, time)` |
| 排序+查询 | 联合索引覆盖查询和排序 | `WHERE status = 1 ORDER BY created_at` → `INDEX(status, created_at)` |
| 仅排序 | 按排序字段建索引 | `ORDER BY created_at DESC` → `INDEX(created_at)` |
| 多条件OR | 考虑拆分查询或使用UNION | `WHERE a = 1 OR b = 2` → 分别查再UNION |
| 覆盖索引 | 包含SELECT的所有列 | `SELECT user_id, name FROM t WHERE user_id = 1` → `INDEX(user_id, name)` |

### 常见陷阱速查

| 陷阱 | 后果 | 正确做法 |
|------|------|----------|
| 对索引列使用函数 | 索引失效，全表扫描 | 改写为范围查询：`WHERE time >= '2025-01-15' AND time < '2025-01-16'` |
| 隐式类型转换 | 索引可能失效 | 确保查询参数类型与列类型一致 |
| LIKE以`%`开头 | 索引失效 | 使用全文索引或Elasticsearch |
| OR连接无索引列 | 全表扫描 | 为OR两侧列都建索引，或拆分为UNION |
| 过多索引 | 写入性能下降 | 只为高频查询建索引，定期清理无用索引 |
| 长事务 | 锁争用、死锁风险 | 事务尽量短小，避免在事务中做RPC调用 |

## 要点总结

| 核心概念 | 关键要点 |
|----------|----------|
| 范式理论 | 3NF是最佳平衡点；反范式是性能优化的正当手段，需有意为之 |
| ER建模 | M:N关系必须通过中间表；区分实体属性和关系属性；外键在高并发场景可考虑去掉 |
| 索引原理 | B+树三层约存2000万行；聚簇索引存完整行、二级索引存主键；最左前缀原则决定索引可用性 |
| 查询优化 | 深分页用延迟关联或游标分页；避免SELECT *；批量INSERT替代逐条INSERT |
| 事务隔离 | InnoDB默认REPEATABLE READ；MVCC通过Read View+Undo Log实现；乐观锁适合读多写少 |
| 锁机制 | InnoDB默认行锁；Next-Key Lock = 记录锁 + 间隙锁；死锁按固定顺序访问可预防 |
| 分库分表 | 垂直分表解决字段过多；水平分表解决数据量过大；需考虑分布式事务和跨分片查询 |

## 学习建议

1. **理论结合实践**：在MySQL中实际创建表、插入数据、执行EXPLAIN，亲手验证每个优化策略
2. **建立性能意识**：每次写SQL前思考"这条查询会扫描多少行？能用上索引吗？"
3. **掌握EXPLAIN工具**：养成使用EXPLAIN分析查询计划的习惯，这是SQL优化的起点
4. **理解存储引擎**：InnoDB的Buffer Pool、Redo Log、Undo Log是理解性能的关键
5. **关注真实案例**：阅读阿里/美团等技术团队的数据库优化文章，学习生产环境经验
6. **持续学习**：数据库技术在不断发展，关注MySQL新版本特性（如8.0的窗口函数、CTE、Hash Join等）
