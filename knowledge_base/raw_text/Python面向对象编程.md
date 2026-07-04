# Python面向对象编程

## 概述

面向对象编程（Object-Oriented Programming，OOP）是Python最核心的编程范式之一。Python从语言设计之初就贯彻了"一切皆对象"的理念——数字、字符串、函数、模块乃至类本身，都是对象。掌握面向对象编程不仅是编写高质量Python代码的基础，更是理解Django、Flask等主流框架、参与大型项目开发的必经之路。

面向对象编程的三大核心支柱是**封装**、**继承**和**多态**。封装将数据和操作数据的方法绑定在一起，隐藏内部实现细节；继承允许子类复用父类的代码并扩展功能；多态使得不同类型的对象可以对同一消息做出不同的响应。Python还提供了丰富的魔术方法（Magic Methods）机制，让开发者能够自定义对象的各种行为，以及装饰器这一强大的语法糖，用于优雅地实现横切关注点。

> "面向对象编程的本质，不是语法层面的类和对象，而是一种用'对象'来建模世界、用'消息'来组织交互的思维方式。" —— Alan Kay，Smalltalk创始人

## 目录导航

| 章节 | 核心内容 | 难度 |
|------|----------|------|
| [一、类与对象](#一类与对象) | 类属性与实例属性、@property、@staticmethod、@classmethod | ⭐⭐ |
| [二、继承与多态](#二继承与多态) | MRO方法解析顺序、抽象基类、鸭子类型 | ⭐⭐⭐ |
| [三、魔术方法](#三魔术方法) | 运算符重载、容器协议、上下文管理、迭代器 | ⭐⭐⭐ |
| [四、装饰器](#四装饰器) | 函数装饰器、类装饰器、带参数装饰器、functools.wraps | ⭐⭐⭐ |
| [五、设计模式实战](#五设计模式实战) | 工厂方法、观察者、策略模式 | ⭐⭐⭐⭐ |
| [重点难点分析](#重点难点分析) | MRO与super()、描述符协议、元类 | ⭐⭐⭐⭐ |
| [知识拓展](#知识拓展) | dataclass、__slots__优化 | ⭐⭐⭐ |

## 学习目标

1. 理解类与对象的本质区别，能够设计合理的类结构
2. 掌握继承与多态机制，理解MRO方法解析顺序
3. 熟练运用魔术方法自定义对象行为
4. 理解装饰器的原理与实现，能编写类装饰器和函数装饰器
5. 能在实际项目中应用常见设计模式

## 核心知识点

### 一、类与对象

#### 概念定义

**类（Class）** 是对象的蓝图或模板，定义了一组对象共有的属性和方法。**对象（Object）** 是类的实例，是类在内存中的具体存在。每个对象拥有独立的数据状态，但共享类的行为定义。

#### 详细解释

Python中使用`class`关键字定义类。类的属性分为**类属性**和**实例属性**：类属性属于类本身，所有实例共享；实例属性属于各个对象，互不影响。`__init__`方法是构造器，在创建对象时自动调用，用于初始化实例属性。

Python还支持`@property`装饰器，将方法转换为属性访问，实现受控的属性读写。`@staticmethod`和`@classmethod`则分别定义静态方法和类方法，前者不接收隐式参数，后者接收类本身作为第一个参数。

```python
class Student:
    # 类属性：所有实例共享
    school_name = "清华大学"
    student_count = 0

    def __init__(self, name: str, age: int, major: str):
        # 实例属性：每个对象独有
        self.name = name
        self.age = age
        self.major = major
        self._gpa = 0.0  # 约定为私有属性（单下划线前缀）
        self.__student_id = None  # 名称改写私有属性（双下划线前缀）
        Student.student_count += 1

    @property
    def gpa(self) -> float:
        """GPA的getter方法，以属性方式访问"""
        return self._gpa

    @gpa.setter
    def gpa(self, value: float):
        """GPA的setter方法，带输入验证"""
        if not 0.0 <= value <= 4.0:
            raise ValueError(f"GPA必须在0.0到4.0之间，收到: {value}")
        self._gpa = round(value, 2)

    @staticmethod
    def is_passing(gpa: float) -> bool:
        """静态方法：判断是否及格，不依赖实例或类状态"""
        return gpa >= 2.0

    @classmethod
    def from_dict(cls, data: dict) -> "Student":
        """类方法：替代构造器，从字典创建Student对象"""
        student = cls(
            name=data.get("name", "未知"),
            age=data.get("age", 18),
            major=data.get("major", "未定")
        )
        if "gpa" in data:
            student.gpa = data["gpa"]
        return student

    def __repr__(self) -> str:
        return f"Student(name={self.name!r}, age={self.age}, major={self.major!r}, gpa={self._gpa})"


# 使用示例
s1 = Student("张三", 20, "计算机科学")
s1.gpa = 3.85
print(s1)  # Student(name='张三', age=20, major='计算机科学', gpa=3.85)

s2 = Student.from_dict({"name": "李四", "age": 21, "major": "人工智能", "gpa": 3.92})
print(f"学校: {Student.school_name}, 总人数: {Student.student_count}")
print(f"{s2.name}是否及格: {Student.is_passing(s2.gpa)}")
```

#### 常见误区

| 误区 | 正确理解 |
|------|----------|
| 认为`__init__`是类的构造方法 | 真正的构造方法是`__new__`，`__init__`是初始化方法，在`__new__`返回实例后调用 |
| 混淆类属性和实例属性 | 类属性在类体中定义，实例属性在`__init__`中通过`self`定义；修改类属性影响所有实例 |
| 以为双下划线前缀是真正的私有 | Python没有真正的私有，`__attr`会被名称改写为`_ClassName__attr`，仍可访问 |
| 在`__init__`之外直接定义实例属性 | 虽然语法允许，但违反封装原则，应统一在`__init__`中初始化所有实例属性 |

---

### 二、继承与多态

#### 概念定义

**继承（Inheritance）** 是子类获得父类属性和方法的机制，实现代码复用和层次化设计。**多态（Polymorphism）** 是同一接口在不同对象上表现出不同行为的能力，Python通过鸭子类型（Duck Typing）天然支持多态。

#### 详细解释

Python支持单继承和多继承。多继承时，方法解析顺序（MRO）采用C3线性化算法，可通过`ClassName.__mro__`查看。子类可以重写（Override）父类方法，也可以通过`super()`调用父类方法。`super()`在多继承中尤为重要，它按照MRO顺序调用下一个类的方法，而非简单地调用直接父类。

```python
from abc import ABC, abstractmethod
from typing import List


class Shape(ABC):
    """抽象基类：定义图形的通用接口"""

    @abstractmethod
    def area(self) -> float:
        """计算面积（抽象方法，子类必须实现）"""
        pass

    @abstractmethod
    def perimeter(self) -> float:
        """计算周长（抽象方法）"""
        pass

    def __str__(self) -> str:
        return f"{self.__class__.__name__}(面积={self.area():.2f}, 周长={self.perimeter():.2f})"


class Circle(Shape):
    def __init__(self, radius: float):
        self.radius = radius

    def area(self) -> float:
        import math
        return math.pi * self.radius ** 2

    def perimeter(self) -> float:
        import math
        return 2 * math.pi * self.radius


class Rectangle(Shape):
    def __init__(self, width: float, height: float):
        self.width = width
        self.height = height

    def area(self) -> float:
        return self.width * self.height

    def perimeter(self) -> float:
        return 2 * (self.width + self.height)


class Square(Rectangle):
    """正方形继承矩形，体现代码复用"""

    def __init__(self, side: float):
        super().__init__(side, side)  # 调用父类构造器


# 多态示例：同一函数处理不同类型的对象
def print_shapes(shapes: List[Shape]) -> None:
    """无需关心具体类型，只需调用统一接口"""
    total_area = 0.0
    for shape in shapes:
        print(shape)
        total_area += shape.area()
    print(f"总面积: {total_area:.2f}")


shapes = [Circle(5), Rectangle(4, 6), Square(3)]
print_shapes(shapes)
```

**多继承与MRO示例**：

```python
class A:
    def greet(self):
        return "Hello from A"


class B(A):
    def greet(self):
        return "Hello from B"


class C(A):
    def greet(self):
        return "Hello from C"


class D(B, C):
    def greet(self):
        return f"{super().greet()} (via D)"


d = D()
print(d.greet())           # Hello from B (via D)
print(D.__mro__)           # D -> B -> C -> A -> object
# super()在D中调用B.greet，B中super()调用C.greet，C中super()调用A.greet
```

#### 常见误区

| 误区 | 正确理解 |
|------|----------|
| `super()`总是调用直接父类 | `super()`按MRO顺序调用下一个类，在多继承中可能调用"兄弟"类 |
| 多继承中`super().__init__()`会重复初始化 | C3线性化确保每个类只被调用一次（菱形继承问题） |
| Python需要接口才能实现多态 | Python采用鸭子类型，只要对象有对应方法即可，无需继承特定接口 |
| 抽象基类必须用`ABC` | `ABC`只是标准库提供的便利工具，任何含`NotImplementedError`的方法都可模拟抽象 |

---

### 三、魔术方法

#### 概念定义

**魔术方法（Magic Methods / Dunder Methods）** 是Python中以双下划线包围的特殊方法（如`__init__`、`__str__`、`__add__`），用于定义对象在特定场景下的行为，如运算、迭代、上下文管理等。

#### 详细解释

魔术方法是Python实现运算符重载、协议（Protocol）和语法糖的核心机制。常见的魔术方法分类如下：

| 分类 | 魔术方法 | 用途 |
|------|----------|------|
| 构造与析构 | `__init__`, `__new__`, `__del__` | 对象创建与销毁 |
| 字符串表示 | `__str__`, `__repr__`, `__format__` | 可读/开发者字符串 |
| 比较运算 | `__eq__`, `__lt__`, `__gt__`, `__le__`, `__ge__` | 比较操作符 |
| 算术运算 | `__add__`, `__sub__`, `__mul__`, `__truediv__` | 数学运算符 |
| 容器协议 | `__len__`, `__getitem__`, `__setitem__`, `__contains__` | 像容器一样使用 |
| 可调用 | `__call__` | 让对象像函数一样调用 |
| 上下文管理 | `__enter__`, `__exit__` | 支持`with`语句 |
| 迭代器 | `__iter__`, `__next__` | 支持`for`循环 |

```python
class Vector:
    """自定义向量类，演示运算符重载和容器协议"""

    def __init__(self, *components: float):
        self._components = list(components)

    @property
    def dimension(self) -> int:
        return len(self._components)

    def __repr__(self) -> str:
        return f"Vector({', '.join(str(c) for c in self._components)})"

    def __str__(self) -> str:
        return f"({', '.join(str(c) for c in self._components)})"

    def __len__(self) -> int:
        return self.dimension

    def __getitem__(self, index: int) -> float:
        return self._components[index]

    def __setitem__(self, index: int, value: float) -> None:
        self._components[index] = value

    def __add__(self, other: "Vector") -> "Vector":
        if self.dimension != other.dimension:
            raise ValueError(f"维度不匹配: {self.dimension} vs {other.dimension}")
        return Vector(*(a + b for a, b in zip(self._components, other._components)))

    def __mul__(self, scalar: float) -> "Vector":
        return Vector(*(c * scalar for c in self._components))

    def __rmul__(self, scalar: float) -> "Vector":
        return self.__mul__(scalar)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Vector):
            return NotImplemented
        return self._components == other._components

    def __abs__(self) -> float:
        import math
        return math.sqrt(sum(c ** 2 for c in self._components))

    def __call__(self, *scalars: float) -> "Vector":
        """缩放向量（让对象可调用）"""
        if len(scalars) != self.dimension:
            raise ValueError(f"需要{self.dimension}个缩放因子")
        return Vector(*(c * s for c, s in zip(self._components, scalars)))

    def __iter__(self):
        return iter(self._components)


# 使用示例
v1 = Vector(1, 2, 3)
v2 = Vector(4, 5, 6)

print(repr(v1))        # Vector(1, 2, 3)
print(v1 + v2)         # (5, 7, 9)
print(v1 * 3)          # (3, 6, 9)
print(3 * v1)          # (3, 6, 9)  __rmul__生效
print(abs(v1))         # 3.7416573867739413
print(v1 == Vector(1, 2, 3))  # True
print(len(v1))         # 3
print(v1[0])           # 1

for component in v1:
    print(component, end=" ")  # 1 2 3
```

#### 常见误区

| 误区 | 正确理解 |
|------|----------|
| 只实现`__eq__`就能用`!=` | Python 3默认`__ne__`是`__eq__`的取反，但显式实现更清晰 |
| 实现`__getitem__`就能用`in` | `__contains__`优先级更高，未实现时Python会遍历`__getitem__`，但效率低 |
| `__del__`等同于析构函数 | `__del__`不保证调用时机（GC不确定），应用上下文管理器代替 |
| `__str__`和`__repr__`功能相同 | `__str__`面向用户可读，`__repr__`面向开发者，应能`eval(repr(obj)) == obj` |

---

### 四、装饰器

#### 概念定义

**装饰器（Decorator）** 是一种高级语法特性，用于在不修改原函数代码的前提下，动态地给函数或类增加功能。装饰器的本质是一个接收函数（或类）作为参数并返回新函数（或类）的高阶函数。

#### 详细解释

装饰器是Python实现AOP（面向切面编程）的核心工具。常见应用场景包括：日志记录、权限校验、性能计时、缓存、重试机制等。Python通过`@decorator`语法糖，将`func = decorator(func)`的调用简化为声明式注解。

```python
import time
import functools
from typing import Callable, TypeVar, ParamSpec

P = ParamSpec("P")
R = TypeVar("R")


def timer(func: Callable[P, R]) -> Callable[P, R]:
    """计时装饰器：测量函数执行时间"""
    @functools.wraps(func)  # 保留原函数的元信息
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"[{func.__name__}] 执行耗时: {elapsed:.4f}秒")
        return result
    return wrapper


def retry(max_attempts: int = 3, delay: float = 1.0):
    """带参数的重试装饰器工厂"""
    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            last_exception = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    print(f"[{func.__name__}] 第{attempt}次尝试失败: {e}")
                    if attempt < max_attempts:
                        time.sleep(delay)
            raise last_exception
        return wrapper
    return decorator


class Singleton:
    """类装饰器：实现单例模式"""
    def __init__(self, cls):
        self._cls = cls
        self._instance = None

    def __call__(self, *args, **kwargs):
        if self._instance is None:
            self._instance = self._cls(*args, **kwargs)
        return self._instance


@timer
@retry(max_attempts=3, delay=0.5)
def fetch_data(url: str) -> dict:
    """模拟网络请求（带计时和重试）"""
    import random
    if random.random() < 0.7:
        raise ConnectionError(f"连接失败: {url}")
    return {"url": url, "data": "success"}


@Singleton
class DatabaseConnection:
    """单例数据库连接"""
    def __init__(self, host: str = "localhost", port: int = 3306):
        self.host = host
        self.port = port
        print(f"创建数据库连接: {host}:{port}")

    def query(self, sql: str) -> str:
        return f"执行SQL: {sql}"


# 使用示例
try:
    result = fetch_data("https://api.example.com/data")
    print(result)
except ConnectionError as e:
    print(f"所有重试均失败: {e}")

# 单例验证
db1 = DatabaseConnection("192.168.1.1", 3306)
db2 = DatabaseConnection("10.0.0.1", 5432)  # 不会创建新实例
print(f"是否同一实例: {db1 is db2}")  # True
print(f"db1.host = {db1.host}")  # 192.168.1.1（第一次的参数）
```

#### 常见误区

| 误区 | 正确理解 |
|------|----------|
| 装饰器必须用`@`语法 | `@decorator`只是`func = decorator(func)`的语法糖，两者等价 |
| 不用`functools.wraps`也没关系 | 不用`wraps`会导致原函数的`__name__`、`__doc__`等元信息丢失，调试困难 |
| 装饰器只能装饰函数 | 装饰器也可以装饰类，接收类并返回修改后的类 |
| 带参数的装饰器直接写`@retry(3)` | 带参数的装饰器是三层嵌套：工厂函数→装饰器→包装器 |

---

### 五、设计模式实战

#### 概念定义

**设计模式（Design Pattern）** 是在软件设计中反复出现的问题的通用解决方案。Python由于其动态特性，许多在Java/C++中需要复杂实现的设计模式，在Python中可以用更简洁的方式实现。

#### 详细解释

以下是三种在Python项目中最常用的设计模式及其实现：

**1. 工厂方法模式**：定义创建对象的接口，让子类决定实例化哪个类。

```python
from abc import ABC, abstractmethod


class Notification(ABC):
    """通知抽象基类"""
    @abstractmethod
    def send(self, message: str) -> bool:
        pass


class EmailNotification(Notification):
    def send(self, message: str) -> bool:
        print(f"[邮件] 发送: {message}")
        return True


class SMSNotification(Notification):
    def send(self, message: str) -> bool:
        print(f"[短信] 发送: {message}")
        return True


class PushNotification(Notification):
    def send(self, message: str) -> bool:
        print(f"[推送] 发送: {message}")
        return True


class NotificationFactory:
    """通知工厂"""
    _registry: dict[str, type[Notification]] = {}

    @classmethod
    def register(cls, name: str, notification_class: type[Notification]):
        cls._registry[name] = notification_class

    @classmethod
    def create(cls, name: str, **kwargs) -> Notification:
        if name not in cls._registry:
            raise ValueError(f"未知的通知类型: {name}")
        return cls._registry[name](**kwargs)


# 注册通知类型
NotificationFactory.register("email", EmailNotification)
NotificationFactory.register("sms", SMSNotification)
NotificationFactory.register("push", PushNotification)

# 使用工厂创建通知
for ntype in ["email", "sms", "push"]:
    notifier = NotificationFactory.create(ntype)
    notifier.send("系统维护通知")
```

**2. 观察者模式**：定义对象间一对多的依赖关系，当一个对象状态改变时，所有依赖者自动收到通知。

```python
from typing import Callable, List


class EventBus:
    """事件总线：观察者模式的Pythonic实现"""

    def __init__(self):
        self._subscribers: dict[str, List[Callable]] = {}

    def subscribe(self, event_type: str, callback: Callable) -> None:
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(callback)

    def unsubscribe(self, event_type: str, callback: Callable) -> None:
        if event_type in self._subscribers:
            self._subscribers[event_type].remove(callback)

    def publish(self, event_type: str, **data) -> None:
        for callback in self._subscribers.get(event_type, []):
            callback(**data)


# 使用示例
bus = EventBus()

bus.subscribe("user_login", lambda username: print(f"[日志] 用户{username}登录"))
bus.subscribe("user_login", lambda username: print(f"[统计] 登录计数+1: {username}"))
bus.subscribe("order_created", lambda order_id, amount: print(f"[通知] 新订单: {order_id}, 金额: {amount}"))

bus.publish("user_login", username="张三")
bus.publish("order_created", order_id="ORD-001", amount=299.99)
```

**3. 策略模式**：定义一系列算法，将每个算法封装起来，使它们可以互相替换。

```python
from typing import Protocol


class SortStrategy(Protocol):
    """排序策略协议"""
    def sort(self, data: list) -> list: ...


class BubbleSort:
    def sort(self, data: list) -> list:
        arr = data.copy()
        n = len(arr)
        for i in range(n):
            for j in range(0, n - i - 1):
                if arr[j] > arr[j + 1]:
                    arr[j], arr[j + 1] = arr[j + 1], arr[j]
        return arr


class QuickSort:
    def sort(self, data: list) -> list:
        if len(data) <= 1:
            return data.copy()
        pivot = data[len(data) // 2]
        left = [x for x in data if x < pivot]
        middle = [x for x in data if x == pivot]
        right = [x for x in data if x > pivot]
        return self.sort(left) + middle + self.sort(right)


class Sorter:
    def __init__(self, strategy: SortStrategy):
        self._strategy = strategy

    def set_strategy(self, strategy: SortStrategy) -> None:
        self._strategy = strategy

    def sort(self, data: list) -> list:
        return self._strategy.sort(data)


data = [64, 34, 25, 12, 22, 11, 90]
sorter = Sorter(BubbleSort())
print(f"冒泡排序: {sorter.sort(data)}")
sorter.set_strategy(QuickSort())
print(f"快速排序: {sorter.sort(data)}")
```

#### 常见误区

| 误区 | 正确理解 |
|------|----------|
| 设计模式必须严格照搬GoF定义 | Python有更简洁的实现方式，如用Protocol替代抽象基类、用函数替代策略类 |
| 单例模式用模块即可 | 模块天然单例，但类装饰器单例更灵活，支持延迟初始化和参数传递 |
| 过度使用设计模式 | 设计模式是工具而非目标，简单问题不要过度设计，遵循KISS原则 |

## 重点难点分析

### 1. MRO与super()的工作原理

Python的C3线性化算法确保多继承中方法解析的一致性。理解MRO对于调试多继承问题至关重要：

- **MRO规则**：子类优先于父类、父类按声明顺序排列、单调性（不改变局部顺序）
- **`super()`的本质**：不是调用"父类方法"，而是调用MRO中的"下一个类"的方法
- **菱形继承**：A→B→D, A→C→D，MRO为D→B→C→A→object，`super()`确保A只初始化一次

### 2. 描述符协议

描述符是Python属性访问的底层机制，`property`本身就是描述符的实现：

```python
class ValidatedAttribute:
    """自定义描述符：带类型验证的属性"""

    def __init__(self, name: str, expected_type: type):
        self.name = name
        self.expected_type = expected_type

    def __set_name__(self, owner, name):
        self.private_name = f"_{name}"

    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        return getattr(obj, self.private_name, None)

    def __set__(self, obj, value):
        if not isinstance(value, self.expected_type):
            raise TypeError(f"{self.name}期望{self.expected_type.__name__}类型，收到{type(value).__name__}")
        setattr(obj, self.private_name, value)


class Person:
    name = ValidatedAttribute("name", str)
    age = ValidatedAttribute("age", int)


p = Person()
p.name = "张三"
p.age = 25
# p.age = "二十五"  # TypeError: age期望int类型，收到str
```

### 3. 元类（Metaclass）

元类是"类的类"，控制类的创建过程。Django的Model就是通过元类实现的：

```python
class ModelMeta(type):
    """简化版Django Model元类"""
    def __new__(mcs, name, bases, namespace):
        fields = {}
        for key, value in list(namespace.items()):
            if isinstance(value, Field):
                fields[key] = value
        namespace["_fields"] = fields
        return super().__new__(mcs, name, bases, namespace)


class Field:
    def __init__(self, field_type: str, required: bool = True):
        self.field_type = field_type
        self.required = required


class User(metaclass=ModelMeta):
    username = Field("VARCHAR(50)")
    email = Field("VARCHAR(100)")
    age = Field("INT", required=False)


print(User._fields)  # {'username': Field(...), 'email': Field(...), 'age': Field(...)}
```

## 知识拓展

### 数据类（dataclass）

Python 3.7引入的`@dataclass`装饰器，自动生成`__init__`、`__repr__`、`__eq__`等方法，大幅减少样板代码：

```python
from dataclasses import dataclass, field
from typing import List


@dataclass
class Course:
    name: str
    credits: int
    instructor: str = "待定"
    students: List[str] = field(default_factory=list)

    def add_student(self, name: str) -> None:
        self.students.append(name)


course = Course("Python编程", 4, "王教授")
course.add_student("张三")
print(course)  # Course(name='Python编程', credits=4, instructor='王教授', students=['张三'])
```

### `__slots__`优化

当需要创建大量对象时，`__slots__`可以显著减少内存占用（禁用`__dict__`动态属性）：

```python
import sys


class PointWithoutSlots:
    def __init__(self, x, y):
        self.x = x
        self.y = y


class PointWithSlots:
    __slots__ = ('x', 'y')

    def __init__(self, x, y):
        self.x = x
        self.y = y


p1 = PointWithoutSlots(1, 2)
p2 = PointWithSlots(1, 2)
print(f"无slots: {sys.getsizeof(p1)} 字节")  # 约56字节
print(f"有slots: {sys.getsizeof(p2)} 字节")  # 约48字节
# 当创建百万级对象时，差异显著
```

## 实用技巧与最佳实践

### 日常开发技巧

| 技巧 | 说明 | 示例 |
|------|------|------|
| 优先使用`@dataclass` | 数据类自动生成`__init__`、`__repr__`、`__eq__`，减少样板代码 | `@dataclass class Point: x: float; y: float` |
| 用`@property`替代getter/setter | Pythonic的属性访问方式，避免Java风格的`get_x()`/`set_x()` | `@property def width(self): return self._width` |
| 使用`__slots__`优化内存 | 创建大量对象时，禁用`__dict__`可节省30%-50%内存 | `__slots__ = ('x', 'y', 'z')` |
| 善用`classmethod`替代构造器 | 提供多种创建对象的方式，比`__init__`参数重载更清晰 | `@classmethod def from_json(cls, data): ...` |
| 使用`Protocol`代替抽象基类 | Python 3.8+的鸭子类型协议，无需继承即可实现接口约束 | `class Drawable(Protocol): def draw(self): ...` |

### 常见陷阱速查

| 陷阱 | 后果 | 正确做法 |
|------|------|----------|
| 可变对象作为类属性默认值 | 所有实例共享同一个可变对象 | 使用`None`作默认值，在`__init__`中创建新对象 |
| 忘记调用`super().__init__()` | 父类初始化逻辑被跳过 | 始终在子类`__init__`中调用`super().__init__()` |
| 在`__eq__`中返回`NotImplemented`以外值 | 比较运算可能产生意外结果 | 类型不匹配时返回`NotImplemented`，而非`False` |
| 装饰器不用`functools.wraps` | 原函数元信息丢失，调试困难 | 始终在wrapper上添加`@functools.wraps(func)` |
| 滥用`__getattr__`和`__setattr__` | 属性访问逻辑混乱，难以调试 | 仅在需要动态属性时使用，保持逻辑简单 |

## 要点总结

| 核心概念 | 关键要点 |
|----------|----------|
| 类与对象 | 类属性共享、实例属性独立；`@property`实现受控访问；`@classmethod`提供替代构造器 |
| 继承与多态 | MRO采用C3线性化；`super()`按MRO调用下一个类；鸭子类型天然支持多态 |
| 魔术方法 | `__repr__`面向开发者、`__str__`面向用户；`__eq__`返回`NotImplemented`；`__del__`不可靠 |
| 装饰器 | 本质是高阶函数；带参数装饰器是三层嵌套；必须使用`functools.wraps`保留元信息 |
| 设计模式 | Python可用`Protocol`替代ABC；模块天然单例；遵循KISS原则避免过度设计 |
| 描述符 | `property`是描述符的实现；`__set_name__`自动获取属性名；数据描述符优先级高于实例属性 |
| 元类 | 控制类的创建过程；Django Model使用元类收集字段定义；日常开发中很少需要自定义元类 |

## 学习建议

1. **循序渐进**：先掌握类与对象的基础，再学习继承与多态，最后深入魔术方法和装饰器
2. **阅读源码**：阅读Python标准库（如`collections`、`contextlib`）的源码，学习大师级的OOP设计
3. **实践驱动**：尝试用OOP重构之前的面向过程代码，如将函数库改写为类库
4. **理解协议**：Python的OOP核心是"协议"而非"继承"，理解鸭子类型和协议比记住类层次更重要
5. **避免过度设计**：不是所有代码都需要OOP，简单函数能解决的问题不要强行设计类
6. **善用类型注解**：结合`typing`模块的类型注解，让OOP代码更清晰、更易维护
