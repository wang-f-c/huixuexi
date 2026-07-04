"""
Java课程知识库生成脚本
生成高质量的Java课程知识库文本文件，用于RAG知识库检索
"""

import os
import sys

# 目标目录
OUTPUT_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "knowledge_base", "raw_text"
)

# 知识库内容定义
KNOWLEDGE_FILES = {
    "Java_01_基础语法.txt": """# Java 基础语法

## 一、Java语言概述

Java是一种面向对象的编程语言，由Sun Microsystems公司于1995年推出。Java具有简单性、面向对象、分布式、解释型、健壮性、安全性、跨平台性、可移植性、高性能、多线程和动态性等特点。Java程序经过编译后生成字节码（.class文件），由Java虚拟机（JVM）解释执行，实现了"一次编写，到处运行"的跨平台特性。

## 二、基本数据类型

Java提供了8种基本数据类型（Primitive Types），分为四大类：

### 2.1 整数类型
- byte：1字节，取值范围 -128 到 127，适用于节省内存的大数组
- short：2字节，取值范围 -32768 到 32767
- int：4字节，取值范围约 -21亿 到 21亿，是最常用的整数类型
- long：8字节，取值范围非常大，使用时需在数字后加L后缀，如：long num = 10000000000L;

### 2.2 浮点类型
- float：4字节，单精度浮点数，使用时需加F后缀，如：float price = 3.14F;
- double：8字节，双精度浮点数，是默认的浮点类型，如：double pi = 3.141592653589793;

### 2.3 字符类型
- char：2字节，存储Unicode字符，用单引号括起，如：char letter = 'A'; 也可以使用Unicode编码：char ch = '\\u0041';

### 2.4 布尔类型
- boolean：只有true和false两个值，用于逻辑判断，如：boolean isJavaFun = true; 注意：Java中boolean不能与整数类型互相转换。

## 三、变量

变量是程序中最基本的存储单元，由变量名、变量类型和作用域组成。

### 3.1 变量声明与初始化
```java
// 先声明后初始化
int age;
age = 20;

// 声明时初始化
String name = "张三";
double salary = 8000.50;
```

### 3.2 变量类型
- 局部变量：在方法或语句块中定义，必须初始化后才能使用，生命周期限于方法或语句块内
- 实例变量：在类中定义但在方法外，属于对象实例，有默认值（int为0，boolean为false，对象引用为null）
- 类变量（静态变量）：用static修饰，属于类本身，所有实例共享同一份

### 3.3 变量命名规则
- 必须以字母、下划线_或美元符号$开头
- 后续字符可以是字母、数字、下划线或美元符号
- 不能使用Java关键字（如class、public、static等）
- 区分大小写，建议使用驼峰命名法（camelCase）

## 四、运算符

### 4.1 算术运算符
- +（加法）、-（减法）、*（乘法）、/（除法）、%（取模）
- ++（自增）、--（自减），分前置和后置两种用法
- 注意：整数除法会截断小数部分，如 7/2 结果为3

### 4.2 关系运算符
- ==（等于）、!=（不等于）、>（大于）、<（小于）、>=（大于等于）、<=（小于等于）
- 返回boolean值，常用于条件判断

### 4.3 逻辑运算符
- &&（短路与）：第一个为false则不计算第二个
- ||（短路或）：第一个为true则不计算第二个
- !（逻辑非）：取反操作

### 4.4 位运算符
- &（按位与）、|（按位或）、^（按位异或）、~（按位取反）
- <<（左移）、>>（右移）、>>>（无符号右移）
- 位运算在底层开发和性能优化中常用

### 4.5 赋值运算符
- =（赋值）、+=、-=、*=、/=、%= 等复合赋值运算符
- 如：a += b 等价于 a = a + b

### 4.6 三元运算符
- 语法：条件表达式 ? 表达式1 : 表达式2
- 如：int max = (a > b) ? a : b;

## 五、类型转换

### 5.1 自动类型转换（隐式）
小类型到大类型自动转换：byte → short → int → long → float → double

### 5.2 强制类型转换（显式）
大类型到小类型需要强制转换，可能丢失精度：
```java
double d = 3.14159;
int i = (int) d;  // i的值为3，小数部分被截断
```

## 六、注释

Java支持三种注释方式：
- 单行注释：// 注释内容
- 多行注释：/* 注释内容 */
- 文档注释：/** 注释内容 */，可由javadoc工具生成API文档
""",

    "Java_02_面向对象.txt": """# Java 面向对象编程

## 一、面向对象概述

面向对象编程（OOP）是Java的核心编程范式，其基本思想是将现实世界中的事物抽象为对象，通过对象之间的交互来构建程序。面向对象的三大特征是：封装、继承和多态。

## 二、类与对象

### 2.1 类的定义
类是对象的模板，定义了对象的属性（字段）和行为（方法）。

```java
public class Student {
    // 属性（实例变量）
    private String name;
    private int age;
    private String major;

    // 构造方法
    public Student(String name, int age, String major) {
        this.name = name;
        this.age = age;
        this.major = major;
    }

    // 方法
    public void study(String course) {
        System.out.println(name + "正在学习" + course);
    }

    // Getter和Setter方法
    public String getName() { return name; }
    public void setName(String name) { this.name = name; }
}
```

### 2.2 对象的创建与使用
```java
Student student = new Student("张三", 20, "计算机科学");
student.study("Java编程");
String name = student.getName();
```

### 2.3 构造方法
- 构造方法与类同名，没有返回值类型
- 如果不显式定义，编译器提供默认无参构造方法
- 一旦定义了有参构造方法，默认构造方法不再自动提供
- 构造方法可以重载（多个构造方法，参数不同）
- 构造方法可以用this()调用另一个构造方法，必须放在第一行

## 三、封装

封装是将数据（属性）和操作数据的方法绑定在一起，并隐藏内部实现细节的机制。

### 3.1 访问修饰符
- private：仅本类可访问
- default（默认）：本包内可访问
- protected：本包及子类可访问
- public：所有类可访问

### 3.2 封装实现
将属性设为private，通过public的getter和setter方法控制访问：
```java
public class BankAccount {
    private double balance;  // 私有属性

    public double getBalance() {  // 只读访问
        return balance;
    }

    public void deposit(double amount) {  // 受控修改
        if (amount > 0) {
            balance += amount;
        }
    }
}
```

## 四、继承

继承是子类获得父类属性和方法的机制，实现代码复用和层次化设计。

### 4.1 继承语法
```java
public class Animal {
    protected String name;

    public void eat() {
        System.out.println(name + "在吃东西");
    }
}

public class Dog extends Animal {
    private String breed;

    public void bark() {
        System.out.println(name + "在汪汪叫");
    }
}
```

### 4.2 继承要点
- Java只支持单继承（一个类只能有一个直接父类）
- 子类继承父类非private的成员
- 子类可以扩展新的属性和方法
- 子类可以重写（Override）父类的方法
- Object类是所有类的根父类
- 使用super关键字引用父类成员，super()调用父类构造方法

### 4.3 方法重写（Override）
- 方法签名必须与父类相同
- 返回类型可以相同或是父类方法返回类型的子类型（协变返回）
- 访问权限不能比父类更严格
- 使用@Override注解标识，编译器会检查是否正确重写

## 五、多态

多态是同一操作作用于不同对象，产生不同执行结果的能力。

### 5.1 多态的实现条件
1. 有继承关系
2. 有方法重写
3. 父类引用指向子类对象（向上转型）

### 5.2 多态示例
```java
Animal animal = new Dog();  // 向上转型
animal.eat();  // 调用Dog重写的eat方法

Animal animal2 = new Cat();
animal2.eat();  // 调用Cat重写的eat方法
```

### 5.3 类型转换
- 向上转型（自动）：子类引用赋给父类变量，安全但可能丢失子类特有方法
- 向下转型（强制）：父类引用转回子类类型，需用instanceof检查
```java
if (animal instanceof Dog) {
    Dog dog = (Dog) animal;
    dog.bark();
}
```

## 六、抽象类与接口

### 6.1 抽象类
- 用abstract修饰的类，可以包含抽象方法（无实现）和具体方法
- 不能实例化，子类必须实现所有抽象方法（否则子类也是抽象类）
```java
public abstract class Shape {
    public abstract double getArea();  // 抽象方法

    public void display() {  // 具体方法
        System.out.println("面积：" + getArea());
    }
}
```

### 6.2 接口
- 用interface定义，Java 8之前只能包含抽象方法和常量
- Java 8+可以包含default方法和static方法
- Java 9+可以包含private方法
- 一个类可以实现多个接口（实现多重继承的效果）
```java
public interface Flyable {
    void fly();
    default void land() { System.out.println("着陆"); }
}

public interface Swimmable {
    void swim();
}

public class Duck implements Flyable, Swimmable {
    @Override
    public void fly() { System.out.println("鸭子飞行"); }
    @Override
    public void swim() { System.out.println("鸭子游泳"); }
}
```
""",

    "Java_03_集合框架.txt": """# Java 集合框架

## 一、集合框架概述

Java集合框架（Java Collections Framework）是Java提供的一套统一的数据结构和算法体系，位于java.util包中。集合框架主要用于存储和操作一组对象，弥补了数组长度固定、功能单一的不足。

### 1.1 体系结构
- Collection接口：单列集合的根接口
  - List接口：有序、可重复
  - Set接口：无序、不可重复
- Map接口：双列集合（键值对），键唯一

### 1.2 核心接口与实现类对照
| 接口 | 实现类 | 特点 |
|------|--------|------|
| List | ArrayList | 动态数组，随机访问快，增删慢 |
| List | LinkedList | 双向链表，增删快，随机访问慢 |
| List | Vector | 线程安全的动态数组（已过时） |
| Set | HashSet | 哈希表实现，无序，查找快 |
| Set | LinkedHashSet | 保持插入顺序的HashSet |
| Set | TreeSet | 红黑树实现，自然排序 |
| Map | HashMap | 哈希表实现，键值对，允许null |
| Map | LinkedHashMap | 保持插入/访问顺序的HashMap |
| Map | TreeMap | 红黑树实现，按键排序 |
| Map | Hashtable | 线程安全的哈希表（已过时） |

## 二、List集合

List是有序集合，允许重复元素，可以通过索引访问元素。

### 2.1 ArrayList
基于动态数组实现，最常用的List实现类。

```java
// 创建ArrayList
List<String> list = new ArrayList<>();

// 添加元素
list.add("Java");
list.add("Python");
list.add("C++");
list.add(1, "Go");  // 在索引1处插入

// 访问元素
String first = list.get(0);  // "Java"

// 修改元素
list.set(2, "JavaScript");  // 替换索引2的元素

// 删除元素
list.remove(0);       // 按索引删除
list.remove("C++");   // 按值删除（首次出现）

// 常用方法
int size = list.size();
boolean contains = list.contains("Java");
int index = list.indexOf("Python");
```

### 2.2 ArrayList底层原理
- 内部使用Object数组存储数据
- 默认初始容量为10
- 当容量不足时，自动扩容为原来的1.5倍（newCapacity = oldCapacity + oldCapacity >> 1）
- 随机访问时间复杂度O(1)，插入/删除平均O(n)

### 2.3 LinkedList
基于双向链表实现，同时实现了List和Deque接口。

```java
LinkedList<String> linkedList = new LinkedList<>();
linkedList.add("A");
linkedList.addFirst("B");   // 头部插入
linkedList.addLast("C");    // 尾部插入
String first = linkedList.getFirst();
String last = linkedList.getLast();
linkedList.removeFirst();   // 删除头部
```

### 2.4 List选择建议
- 频繁随机访问选ArrayList
- 频繁在头尾增删选LinkedList
- 大多数场景ArrayList性能更优

## 三、Set集合

Set不允许重复元素，常用于去重和集合运算。

### 3.1 HashSet
基于HashMap实现，元素无序。

```java
Set<String> set = new HashSet<>();
set.add("Java");
set.add("Python");
set.add("Java");  // 重复元素，不会添加
System.out.println(set.size());  // 2

// 判断元素是否存在（O(1)时间复杂度）
boolean hasJava = set.contains("Java");  // true
```

HashSet判断元素相等的条件：
1. hashCode()值相同
2. equals()返回true
因此，存入HashSet的自定义对象必须同时重写hashCode()和equals()方法。

### 3.2 TreeSet
基于TreeMap（红黑树）实现，元素自然排序或按Comparator排序。

```java
Set<Integer> treeSet = new TreeSet<>();
treeSet.add(5);
treeSet.add(1);
treeSet.add(3);
// 遍历结果：1, 3, 5（自然排序）

// 自定义排序
Set<Student> students = new TreeSet<>(Comparator.comparingInt(Student::getAge));
```

### 3.3 LinkedHashSet
在HashSet基础上维护了双向链表，保持元素的插入顺序。

## 四、Map集合

Map存储键值对（Key-Value），键唯一，值可重复。

### 4.1 HashMap
最常用的Map实现，基于哈希表（数组+链表+红黑树）。

```java
Map<String, Integer> map = new HashMap<>();

// 添加键值对
map.put("Java", 1);
map.put("Python", 2);
map.put("C++", 3);

// 获取值
Integer value = map.get("Java");  // 1
Integer defaultVal = map.getOrDefault("Go", 0);  // 0

// 判断键是否存在
boolean hasKey = map.containsKey("Java");   // true
boolean hasValue = map.containsValue(2);    // true

// 删除
map.remove("C++");

// 遍历方式
// 方式1：遍历entrySet
for (Map.Entry<String, Integer> entry : map.entrySet()) {
    System.out.println(entry.getKey() + "=" + entry.getValue());
}

// 方式2：遍历keySet
for (String key : map.keySet()) {
    System.out.println(key + "=" + map.get(key));
}

// 方式3：forEach（Java 8+）
map.forEach((key, val) -> System.out.println(key + "=" + val));
```

### 4.2 HashMap底层原理
- 默认初始容量16，负载因子0.75
- 当元素数量超过 容量×负载因子 时扩容为2倍
- Java 8中，链表长度超过8时转为红黑树（提升查找性能）
- 红黑树节点数降到6时退回链表
- 键的hashCode决定存储位置，equals判断键是否相同

### 4.3 TreeMap
基于红黑树实现，按键的自然顺序或自定义顺序排序。

```java
TreeMap<String, Integer> treeMap = new TreeMap<>();
treeMap.put("Banana", 2);
treeMap.put("Apple", 1);
treeMap.put("Cherry", 3);
// 按key排序：Apple=1, Banana=2, Cherry=3

// 范围查询
Map<String, Integer> subMap = treeMap.subMap("Apple", "Cherry");
```

### 4.4 LinkedHashMap
保持键值对的插入顺序或访问顺序（可设置accessOrder=true实现LRU缓存）。

## 五、集合工具类

### 5.1 Collections工具类
```java
List<Integer> list = Arrays.asList(3, 1, 4, 1, 5);
Collections.sort(list);           // 排序
Collections.reverse(list);       // 反转
Collections.shuffle(list);       // 随机打乱
Collections.max(list);           // 最大值
Collections.min(list);           // 最小值
Collections.frequency(list, 1);  // 元素出现次数
Collections.synchronizedList(list);  // 线程安全包装
```

### 5.2 Arrays工具类
```java
int[] arr = {3, 1, 4, 1, 5};
Arrays.sort(arr);              // 排序
Arrays.binarySearch(arr, 4);   // 二分查找
Arrays.toString(arr);          // 转字符串
Arrays.copyOf(arr, 10);        // 复制扩容
```
""",

    "Java_04_异常处理.txt": """# Java 异常处理

## 一、异常概述

异常（Exception）是程序运行过程中出现的非正常情况，如果不处理会导致程序中断。Java提供了完善的异常处理机制，使程序能够优雅地处理错误，提高程序的健壮性和可靠性。

### 1.1 异常与错误的区别
- Error：程序无法处理的严重错误，如OutOfMemoryError、StackOverflowError，通常不需要捕获
- Exception：程序可以处理的异常，是需要关注和处理的核心

### 1.2 异常体系结构
```
Throwable
├── Error（严重错误，不可恢复）
│   ├── OutOfMemoryError
│   ├── StackOverflowError
│   └── NoClassDefFoundError
└── Exception（可处理的异常）
    ├── RuntimeException（非受检异常/未检查异常）
    │   ├── NullPointerException
    │   ├── ArrayIndexOutOfBoundsException
    │   ├── ClassCastException
    │   ├── ArithmeticException
    │   ├── IllegalArgumentException
    │   └── NumberFormatException
    └── 非RuntimeException（受检异常/检查异常）
        ├── IOException
        ├── FileNotFoundException
        ├── SQLException
        ├── ClassNotFoundException
        └── InterruptedException
```

### 1.3 受检异常 vs 非受检异常
- 受检异常（Checked Exception）：编译器强制要求处理（try-catch或throws声明），如IOException、SQLException
- 非受检异常（Unchecked Exception）：编译器不强制要求处理，通常是编程逻辑错误，如NullPointerException、ArrayIndexOutOfBoundsException

## 二、异常处理机制

### 2.1 try-catch-finally
```java
try {
    // 可能抛出异常的代码
    int result = 10 / 0;
} catch (ArithmeticException e) {
    // 捕获并处理算术异常
    System.out.println("除零错误：" + e.getMessage());
} catch (Exception e) {
    // 捕获其他异常
    System.out.println("发生异常：" + e.getMessage());
} finally {
    // 无论是否发生异常都会执行
    // 常用于释放资源
    System.out.println("finally块执行");
}
```

### 2.2 多重catch
Java 7+支持多重捕获（Multi-catch）：
```java
try {
    // 代码
} catch (IOException | SQLException e) {
    // 同时捕获多种异常类型
    System.out.println("IO或SQL异常：" + e.getMessage());
}
```

### 2.3 finally块
- finally块总会执行（除非JVM退出或线程被杀死）
- 即使try中有return，finally也会在return之前执行
- 常用于关闭文件流、数据库连接等资源清理
- 如果try和finally都有return，finally的return会覆盖try的return

### 2.4 try-with-resources（Java 7+）
自动关闭实现了AutoCloseable接口的资源：
```java
try (FileReader fr = new FileReader("test.txt");
     BufferedReader br = new BufferedReader(fr)) {
    String line = br.readLine();
    System.out.println(line);
} catch (IOException e) {
    e.printStackTrace();
}
// fr和br会自动关闭，无需finally
```

## 三、抛出异常

### 3.1 throw关键字
在方法内主动抛出异常对象：
```java
public void setAge(int age) {
    if (age < 0 || age > 150) {
        throw new IllegalArgumentException("年龄不合法：" + age);
    }
    this.age = age;
}
```

### 3.2 throws关键字
在方法签名中声明可能抛出的受检异常，将异常处理责任转移给调用者：
```java
public void readFile(String path) throws IOException, FileNotFoundException {
    FileReader reader = new FileReader(path);
    // ...
}
```

### 3.3 throw与throws的区别
- throw：在方法体内使用，抛出一个异常对象
- throws：在方法签名中使用，声明方法可能抛出的异常类型
- throw只能抛出一个异常，throws可以声明多个异常类型

## 四、自定义异常

根据业务需求创建自定义异常类：

```java
// 自定义受检异常
public class BusinessException extends Exception {
    private int errorCode;

    public BusinessException(String message) {
        super(message);
    }

    public BusinessException(int errorCode, String message) {
        super(message);
        this.errorCode = errorCode;
    }

    public int getErrorCode() {
        return errorCode;
    }
}

// 自定义非受检异常
public class InvalidParameterException extends RuntimeException {
    public InvalidParameterException(String message) {
        super(message);
    }
}
```

使用自定义异常：
```java
public void withdraw(double amount) throws BusinessException {
    if (amount <= 0) {
        throw new BusinessException(1001, "取款金额必须大于0");
    }
    if (amount > balance) {
        throw new BusinessException(1002, "余额不足");
    }
    balance -= amount;
}
```

## 五、异常处理最佳实践

1. 不要捕获异常后什么都不做（空catch块），至少记录日志
2. 尽量捕获具体的异常类型，而非直接catch Exception
3. 受检异常在方法签名中用throws声明
4. 在合适的层级处理异常，底层抛出，上层处理
5. 使用try-with-resources管理资源
6. 自定义异常提供有意义的错误信息和错误码
7. 不要用异常控制程序流程，异常处理比条件判断慢得多
8. 记录异常时使用日志框架而非e.printStackTrace()
""",

    "Java_05_IO流.txt": """# Java IO流

## 一、IO流概述

Java IO（Input/Output）流是Java用于处理数据输入输出的机制。Java的IO流位于java.io包和java.nio包中，提供了一套丰富的API用于读写文件、网络通信等数据传输场景。

### 1.1 流的分类
- 按方向分：输入流（InputStream/Reader）和输出流（OutputStream/Writer）
- 按数据单位分：字节流（InputStream/OutputStream）和字符流（Reader/Writer）
- 按功能分：节点流（直接操作数据源）和处理流（包装节点流，增强功能）

### 1.2 字节流 vs 字符流
- 字节流：以字节（8位）为单位读写数据，适合处理所有类型的数据（文本、图片、视频等）
- 字符流：以字符（16位）为单位读写数据，专门处理文本数据，自动处理编码转换

## 二、字节流

### 2.1 InputStream（字节输入流）
InputStream是所有字节输入流的抽象基类。

```java
// FileInputStream - 文件字节输入流
try (FileInputStream fis = new FileInputStream("data.txt")) {
    int data;
    while ((data = fis.read()) != -1) {  // 逐字节读取
        System.out.print((char) data);
    }
} catch (IOException e) {
    e.printStackTrace();
}

// 使用缓冲区提高读取效率
try (FileInputStream fis = new FileInputStream("data.txt")) {
    byte[] buffer = new byte[1024];
    int bytesRead;
    while ((bytesRead = fis.read(buffer)) != -1) {
        System.out.println("读取了 " + bytesRead + " 字节");
    }
}
```

### 2.2 OutputStream（字节输出流）
OutputStream是所有字节输出流的抽象基类。

```java
// FileOutputStream - 文件字节输出流
try (FileOutputStream fos = new FileOutputStream("output.txt")) {
    String content = "Hello, Java IO!";
    fos.write(content.getBytes());  // 写入字节数组
    fos.flush();  // 刷新缓冲区
}

// 追加写入
try (FileOutputStream fos = new FileOutputStream("output.txt", true)) {
    fos.write("\\n追加的内容".getBytes());
}
```

### 2.3 BufferedInputStream / BufferedOutputStream
缓冲字节流，内部维护缓冲区，减少IO操作次数，大幅提升性能。

```java
try (BufferedInputStream bis = new BufferedInputStream(new FileInputStream("source.zip"));
     BufferedOutputStream bos = new BufferedOutputStream(new FileOutputStream("target.zip"))) {
    byte[] buffer = new byte[8192];
    int bytesRead;
    while ((bytesRead = bis.read(buffer)) != -1) {
        bos.write(buffer, 0, bytesRead);
    }
}
```

## 三、字符流

### 3.1 Reader（字符输入流）
Reader是所有字符输入流的抽象基类。

```java
// FileReader - 文件字符输入流
try (FileReader fr = new FileReader("text.txt")) {
    int ch;
    while ((ch = fr.read()) != -1) {
        System.out.print((char) ch);
    }
}

// BufferedReader - 缓冲字符输入流，支持按行读取
try (BufferedReader br = new BufferedReader(new FileReader("text.txt"))) {
    String line;
    while ((line = br.readLine()) != null) {
        System.out.println(line);
    }
}
```

### 3.2 Writer（字符输出流）
Writer是所有字符输出流的抽象基类。

```java
// FileWriter - 文件字符输出流
try (FileWriter fw = new FileWriter("output.txt")) {
    fw.write("Hello, 字符流！");
    fw.write("\\n换行");
}

// BufferedWriter - 缓冲字符输出流
try (BufferedWriter bw = new BufferedWriter(new FileWriter("output.txt"))) {
    bw.write("第一行");
    bw.newLine();  // 写入换行符（跨平台）
    bw.write("第二行");
}

// PrintWriter - 更方便的输出流
try (PrintWriter pw = new PrintWriter(new FileWriter("output.txt"))) {
    pw.println("第一行");
    pw.printf("格式化输出：%d, %s%n", 100, "Java");
}
```

## 四、转换流

InputStreamReader和OutputStreamWriter是字节流到字符流的桥梁，可以指定编码。

```java
// 读取UTF-8编码的文件
try (BufferedReader br = new BufferedReader(
        new InputStreamReader(new FileInputStream("utf8.txt"), "UTF-8"))) {
    String line;
    while ((line = br.readLine()) != null) {
        System.out.println(line);
    }
}

// 写入GBK编码的文件
try (BufferedWriter bw = new BufferedWriter(
        new OutputStreamWriter(new FileOutputStream("gbk.txt"), "GBK"))) {
    bw.write("中文内容");
}
```

## 五、File类

File类代表文件和目录路径名的抽象表示。

```java
// 创建File对象
File file = new File("test.txt");
File dir = new File("mydir");

// 文件操作
file.exists();       // 判断是否存在
file.isFile();       // 判断是否是文件
file.isDirectory();  // 判断是否是目录
file.createNewFile(); // 创建新文件
file.delete();       // 删除文件
file.length();       // 文件大小（字节）
file.renameTo(new File("newname.txt"));  // 重命名

// 目录操作
dir.mkdir();         // 创建目录
dir.mkdirs();        // 创建多级目录
String[] names = dir.list();          // 列出文件名
File[] files = dir.listFiles();       // 列出File对象

// 路径信息
file.getName();      // 文件名
file.getPath();      // 路径
file.getAbsolutePath();  // 绝对路径
file.getParent();    // 父目录
```

## 六、NIO简介

Java NIO（New IO）从Java 1.4引入，提供更高效的IO操作。

### 6.1 核心组件
- Channel（通道）：双向数据通道，可同时读写
- Buffer（缓冲区）：数据容器，读写数据都经过缓冲区
- Selector（选择器）：多路复用器，一个线程管理多个Channel

### 6.2 Buffer使用
```java
// 创建Buffer
ByteBuffer buffer = ByteBuffer.allocate(1024);

// 写入数据
buffer.put("Hello NIO".getBytes());

// 切换为读模式
buffer.flip();

// 读取数据
byte[] data = new byte[buffer.remaining()];
buffer.get(data);

// 清空缓冲区
buffer.clear();
```

### 6.3 NIO vs IO
- IO是面向流的，NIO是面向缓冲区的
- IO是阻塞的，NIO是非阻塞的
- NIO支持Selector多路复用，适合高并发场景
""",

    "Java_06_多线程基础.txt": """# Java 多线程基础

## 一、多线程概述

多线程是Java的重要特性之一，允许程序同时执行多个线程，提高程序的并发性能和资源利用率。线程是进程中的执行单元，一个进程可以包含多个线程，它们共享进程的内存空间和资源。

### 1.1 进程与线程
- 进程：操作系统分配资源的基本单位，每个进程有独立的内存空间
- 线程：CPU调度的基本单位，同一进程的线程共享内存空间
- 线程比进程更轻量，创建和切换开销更小

### 1.2 并行与并发
- 并行（Parallelism）：多个线程在多个CPU核心上同时执行
- 并发（Concurrency）：多个线程在同一个CPU上交替执行，宏观上看似同时运行

## 二、线程的创建方式

### 2.1 继承Thread类
```java
public class MyThread extends Thread {
    @Override
    public void run() {
        for (int i = 0; i < 5; i++) {
            System.out.println(getName() + " - 计数：" + i);
        }
    }
}

// 使用
MyThread thread = new MyThread();
thread.start();  // 调用start()启动线程，不要直接调用run()
```

注意：调用start()方法才会创建新线程并执行run()方法，直接调用run()只是在当前线程中执行方法。

### 2.2 实现Runnable接口（推荐）
```java
public class MyRunnable implements Runnable {
    @Override
    public void run() {
        for (int i = 0; i < 5; i++) {
            System.out.println(Thread.currentThread().getName() + " - 计数：" + i);
        }
    }
}

// 使用
Thread thread = new Thread(new MyRunnable(), "工作线程");
thread.start();

// 使用Lambda表达式（Java 8+）
new Thread(() -> {
    System.out.println("Lambda线程执行");
}).start();
```

推荐使用Runnable接口的原因：
1. 避免单继承限制，还可以继承其他类
2. 更符合面向对象设计，任务代码与线程机制分离
3. 方便使用线程池

### 2.3 实现Callable接口（有返回值）
```java
public class MyCallable implements Callable<Integer> {
    @Override
    public Integer call() throws Exception {
        int sum = 0;
        for (int i = 1; i <= 100; i++) {
            sum += i;
        }
        return sum;
    }
}

// 使用FutureTask包装
FutureTask<Integer> futureTask = new FutureTask<>(new MyCallable());
Thread thread = new Thread(futureTask);
thread.start();

try {
    Integer result = futureTask.get();  // 阻塞等待结果
    System.out.println("计算结果：" + result);
} catch (InterruptedException | ExecutionException e) {
    e.printStackTrace();
}
```

## 三、线程生命周期

线程有以下几种状态：
1. NEW（新建）：线程对象创建后，尚未调用start()
2. RUNNABLE（可运行）：调用start()后，等待CPU调度
3. BLOCKED（阻塞）：等待获取锁
4. WAITING（等待）：调用wait()、join()等，无限期等待
5. TIMED_WAITING（计时等待）：调用sleep(ms)、wait(ms)等，有限期等待
6. TERMINATED（终止）：run()方法执行完毕或异常退出

状态转换：
NEW → start() → RUNNABLE ↔ BLOCKED/WAITING/TIMED_WAITING → TERMINATED

## 四、线程同步

多线程访问共享数据时，可能出现数据不一致问题（线程安全问题），需要同步机制。

### 4.1 线程安全问题示例
```java
public class Counter {
    private int count = 0;

    public void increment() {
        count++;  // 非原子操作：读取→修改→写入
    }

    public int getCount() {
        return count;
    }
}
// 多线程并发调用increment()，最终count值可能小于预期
```

### 4.2 synchronized关键字
synchronized可以修饰方法或代码块，同一时刻只有一个线程可以执行同步代码。

```java
// 同步方法
public synchronized void increment() {
    count++;
}

// 同步代码块（更灵活，减小锁范围）
public void increment() {
    synchronized (this) {
        count++;
    }
}

// 静态同步方法（锁是Class对象）
public static synchronized void staticMethod() {
    // 类级别的同步
}
```

### 4.3 Lock接口（Java 5+）
ReentrantLock提供了比synchronized更灵活的锁机制。

```java
private final ReentrantLock lock = new ReentrantLock();

public void increment() {
    lock.lock();
    try {
        count++;
    } finally {
        lock.unlock();  // 必须在finally中释放锁
    }
}
```

Lock vs synchronized：
- Lock可以尝试获取锁（tryLock），避免死锁
- Lock支持公平锁（先等待先获取）
- Lock支持多个条件变量（Condition）
- Lock需要手动释放锁

### 4.4 volatile关键字
保证变量的可见性和禁止指令重排序，但不保证原子性。

```java
private volatile boolean running = true;

public void stop() {
    running = false;  // 其他线程能立即看到修改
}
```

## 五、线程间通信

### 5.1 wait/notify机制
必须在synchronized块中使用，锁对象调用。

```java
// 生产者-消费者模式
public class Buffer {
    private int data;
    private boolean empty = true;

    public synchronized void put(int data) throws InterruptedException {
        while (!empty) {
            wait();  // 缓冲区满，等待消费者消费
        }
        this.data = data;
        empty = false;
        notifyAll();  // 通知消费者
    }

    public synchronized int take() throws InterruptedException {
        while (empty) {
            wait();  // 缓冲区空，等待生产者生产
        }
        empty = true;
        notifyAll();  // 通知生产者
        return data;
    }
}
```

### 5.2 join方法
等待另一个线程执行完毕。

```java
Thread t1 = new Thread(() -> { /* 任务1 */ });
Thread t2 = new Thread(() -> { /* 任务2 */ });
t1.start();
t1.join();  // 等待t1完成
t2.start();
t2.join();  // 等待t2完成
System.out.println("所有线程执行完毕");
```

## 六、线程池

线程池管理一组线程，避免频繁创建销毁线程的开销。

### 6.1 ExecutorService
```java
// 创建固定大小的线程池
ExecutorService executor = Executors.newFixedThreadPool(5);

// 提交任务
executor.submit(() -> System.out.println("任务1"));
executor.submit(() -> System.out.println("任务2"));

// 关闭线程池
executor.shutdown();  // 温和关闭，等待已提交任务完成
executor.shutdownNow();  // 立即关闭，尝试中断正在执行的任务
```

### 6.2 常用线程池类型
- newFixedThreadPool(n)：固定大小线程池
- newCachedThreadPool()：可缓存线程池，线程数按需增长
- newSingleThreadExecutor()：单线程执行器，保证顺序执行
- newScheduledThreadPool(n)：定时/周期性任务线程池

### 6.3 ThreadPoolExecutor（推荐手动创建）
```java
ThreadPoolExecutor executor = new ThreadPoolExecutor(
    2,                      // 核心线程数
    5,                      // 最大线程数
    60L, TimeUnit.SECONDS,  // 空闲线程存活时间
    new LinkedBlockingQueue<>(100),  // 任务队列
    new ThreadPoolExecutor.CallerRunsPolicy()  // 拒绝策略
);
```

四种拒绝策略：
- AbortPolicy：抛出异常（默认）
- CallerRunsPolicy：调用者线程执行任务
- DiscardPolicy：直接丢弃
- DiscardOldestPolicy：丢弃队列最前面的任务
"""
}


def generate_files():
    """生成所有知识库文件"""
    # 确保输出目录存在
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    generated_files = []
    total_chars = 0

    for filename, content in KNOWLEDGE_FILES.items():
        filepath = os.path.join(OUTPUT_DIR, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content.strip())
        char_count = len(content.strip())
        total_chars += char_count
        generated_files.append((filename, char_count))
        print(f"  [OK] {filename} ({char_count} 字符)")

    return generated_files, total_chars


def verify_files(generated_files):
    """验证生成的文件"""
    print("\n--- 验证文件 ---")
    all_ok = True
    for filename, expected_chars in generated_files:
        filepath = os.path.join(OUTPUT_DIR, filename)
        if not os.path.exists(filepath):
            print(f"  [FAIL] {filename} 不存在")
            all_ok = False
            continue

        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
            actual_chars = len(content)

        if actual_chars < 500:
            print(f"  [FAIL] {filename} 内容不足500字 (实际: {actual_chars})")
            all_ok = False
        else:
            print(f"  [OK] {filename} ({actual_chars} 字符, 验证通过)")

    return all_ok


def main():
    print("=" * 60)
    print("Java课程知识库生成工具")
    print("=" * 60)
    print(f"\n输出目录: {OUTPUT_DIR}")
    print(f"待生成文件数: {len(KNOWLEDGE_FILES)}")
    print(f"\n--- 生成文件 ---")

    generated_files, total_chars = generate_files()

    print(f"\n--- 生成统计 ---")
    print(f"  文件总数: {len(generated_files)}")
    print(f"  总字符数: {total_chars}")

    all_ok = verify_files(generated_files)

    if all_ok:
        print("\n[SUCCESS] 所有文件生成并验证通过！")
    else:
        print("\n[WARNING] 部分文件验证未通过，请检查！")

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
