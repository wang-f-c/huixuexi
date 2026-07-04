# Java程序设计基础

## 概述

Java是一种面向对象的高级编程语言，由Sun Microsystems公司于1995年推出。Java以"一次编写，到处运行"（Write Once, Run Anywhere）的理念著称，凭借其跨平台性、安全性和稳定性，成为企业级应用开发、Android移动开发、大数据处理等领域的主流语言。Java运行在Java虚拟机（JVM）之上，通过字节码实现平台无关性，是目前全球使用最广泛的编程语言之一。

## 核心知识点

### Java语法基础

Java语法借鉴了C/C++的风格，但去除了指针和手动内存管理等复杂特性，使语言更加安全和易用。

**基本数据类型**

Java有8种基本数据类型，分为四大类：

| 类别 | 类型 | 大小 | 范围 |
|------|------|------|------|
| 整型 | byte | 1字节 | -128 ~ 127 |
| 整型 | short | 2字节 | -32768 ~ 32767 |
| 整型 | int | 4字节 | -2^31 ~ 2^31-1 |
| 整型 | long | 8字节 | -2^63 ~ 2^63-1 |
| 浮点 | float | 4字节 | 约±3.4E38 |
| 浮点 | double | 8字节 | 约±1.7E308 |
| 字符 | char | 2字节 | Unicode字符 |
| 布尔 | boolean | 1位 | true/false |

**变量与运算符**

```java
public class VariableDemo {
    public static void main(String[] args) {
        int age = 25;
        double salary = 8500.50;
        boolean isStudent = true;
        char grade = 'A';
        final double PI = 3.14159;

        // 算术运算符
        int a = 10, b = 3;
        System.out.println(a + b);  // 13
        System.out.println(a % b);  // 1

        // 逻辑运算符
        boolean result = (a > 5) && (b < 5);  // true

        // 三元运算符
        String status = age >= 18 ? "成年" : "未成年";
    }
}
```

**流程控制**

```java
// if-else条件判断
if (score >= 90) {
    System.out.println("优秀");
} else if (score >= 60) {
    System.out.println("及格");
} else {
    System.out.println("不及格");
}

// switch语句（Java 14+支持箭头语法）
switch (day) {
    case 1 -> System.out.println("星期一");
    case 2 -> System.out.println("星期二");
    default -> System.out.println("其他");
}

// for循环
for (int i = 0; i < 10; i++) {
    System.out.println(i);
}

// 增强for循环
int[] nums = {1, 2, 3, 4, 5};
for (int num : nums) {
    System.out.println(num);
}
```

### 面向对象编程

Java是纯粹的面向对象语言，一切皆对象。面向对象的三大特性是封装、继承和多态。

**类与对象**

```java
public class Student {
    private String name;
    private int age;
    private String major;

    public Student(String name, int age, String major) {
        this.name = name;
        this.age = age;
        this.major = major;
    }

    public String getName() { return name; }
    public void setName(String name) { this.name = name; }

    public void study(String course) {
        System.out.println(name + "正在学习" + course);
    }

    @Override
    public String toString() {
        return "Student{name='" + name + "', age=" + age + "}";
    }
}
```

**继承与多态**

```java
public class Animal {
    protected String name;

    public Animal(String name) {
        this.name = name;
    }

    public void speak() {
        System.out.println(name + "发出声音");
    }
}

public class Dog extends Animal {
    private String breed;

    public Dog(String name, String breed) {
        super(name);
        this.breed = breed;
    }

    @Override
    public void speak() {
        System.out.println(name + "汪汪叫");
    }
}

// 多态示例
Animal animal = new Dog("旺财", "金毛");
animal.speak();  // 输出：旺财汪汪叫
```

**接口与抽象类**

```java
public interface Flyable {
    void fly();
    default void land() {
        System.out.println("安全着陆");
    }
}

public interface Swimmable {
    void swim();
}

public class Duck extends Animal implements Flyable, Swimmable {
    public Duck(String name) {
        super(name);
    }

    @Override
    public void fly() {
        System.out.println(name + "在飞翔");
    }

    @Override
    public void swim() {
        System.out.println(name + "在游泳");
    }
}
```

### 集合框架

Java集合框架（Collections Framework）是处理数据集合的统一架构，位于`java.util`包中。

**集合体系结构**

```
Collection（接口）
├── List（有序可重复）
│   ├── ArrayList  — 动态数组，随机访问快
│   ├── LinkedList — 双向链表，插入删除快
│   └── Vector     — 线程安全的动态数组
├── Set（无序不可重复）
│   ├── HashSet      — 基于哈希表
│   ├── LinkedHashSet — 保持插入顺序
│   └── TreeSet      — 基于红黑树排序
└── Queue（队列）
    ├── PriorityQueue — 优先队列
    └── Deque         — 双端队列

Map（接口，键值对）
├── HashMap        — 基于哈希表，允许null键值
├── LinkedHashMap  — 保持插入/访问顺序
├── TreeMap        — 基于红黑树，按键排序
└── ConcurrentHashMap — 线程安全的哈希表
```

**常用集合操作**

```java
import java.util.*;

public class CollectionDemo {
    public static void main(String[] args) {
        // ArrayList
        List<String> list = new ArrayList<>();
        list.add("Java");
        list.add("Python");
        list.add("C++");
        list.sort(Comparator.naturalOrder());

        // HashMap
        Map<String, Integer> scores = new HashMap<>();
        scores.put("张三", 95);
        scores.put("李四", 88);
        scores.forEach((name, score) ->
            System.out.println(name + ": " + score));

        // Stream API（Java 8+）
        List<Integer> numbers = Arrays.asList(1, 2, 3, 4, 5, 6, 7, 8);
        List<Integer> evenSquares = numbers.stream()
            .filter(n -> n % 2 == 0)
            .map(n -> n * n)
            .collect(Collectors.toList());
        // 结果：[4, 16, 36, 64]
    }
}
```

### 异常处理

Java使用try-catch-finally机制处理异常，异常分为受检异常（Checked Exception）和非受检异常（Unchecked Exception）。

**异常体系**

```
Throwable
├── Error（严重错误，不应捕获）
│   ├── OutOfMemoryError
│   └── StackOverflowError
└── Exception
    ├── 受检异常（必须处理）
    │   ├── IOException
    │   ├── SQLException
    │   └── ClassNotFoundException
    └── 非受检异常（RuntimeException及其子类）
        ├── NullPointerException
        ├── ArrayIndexOutOfBoundsException
        └── ClassCastException
```

**异常处理示例**

```java
public class ExceptionDemo {
    public static double divide(int a, int b) {
        if (b == 0) {
            throw new IllegalArgumentException("除数不能为零");
        }
        return (double) a / b;
    }

    public static void readFile(String path) {
        try (BufferedReader reader = new BufferedReader(new FileReader(path))) {
            String line;
            while ((line = reader.readLine()) != null) {
                System.out.println(line);
            }
        } catch (FileNotFoundException e) {
            System.err.println("文件未找到: " + e.getMessage());
        } catch (IOException e) {
            System.err.println("读取错误: " + e.getMessage());
        }
    }

    public static void main(String[] args) {
        try {
            double result = divide(10, 0);
        } catch (IllegalArgumentException e) {
            System.err.println("捕获异常: " + e.getMessage());
        } finally {
            System.out.println("无论是否异常都会执行");
        }
    }
}
```

### IO流与文件操作

Java IO体系分为字节流和字符流两大类，Java 7引入的NIO提供了更高效的IO操作。

**IO流分类**

| 分类 | 字节流 | 字符流 |
|------|--------|--------|
| 输入 | InputStream | Reader |
| 输出 | OutputStream | Writer |
| 缓冲 | BufferedInputStream/OutputStream | BufferedReader/Writer |

**文件操作示例**

```java
import java.io.*;
import java.nio.file.*;

public class IODemo {
    // 传统IO方式复制文件
    public static void copyFile(String src, String dest) throws IOException {
        try (InputStream in = new FileInputStream(src);
             OutputStream out = new FileOutputStream(dest)) {
            byte[] buffer = new byte[4096];
            int bytesRead;
            while ((bytesRead = in.read(buffer)) != -1) {
                out.write(buffer, 0, bytesRead);
            }
        }
    }

    // NIO方式复制文件
    public static void copyFileNIO(String src, String dest) throws IOException {
        Files.copy(Paths.get(src), Paths.get(dest),
                   StandardCopyOption.REPLACE_EXISTING);
    }

    // 读取文件所有行
    public static void readAllLines(String path) throws IOException {
        List<String> lines = Files.readAllLines(Paths.get(path));
        lines.forEach(System.out::println);
    }
}
```

**Java序列化**

```java
import java.io.*;

public class SerializationDemo implements Serializable {
    private static final long serialVersionUID = 1L;
    private String name;
    private transient String password; // 不参与序列化

    public static void serialize(Object obj, String path) throws IOException {
        try (ObjectOutputStream oos = new ObjectOutputStream(
                new FileOutputStream(path))) {
            oos.writeObject(obj);
        }
    }

    public static Object deserialize(String path)
            throws IOException, ClassNotFoundException {
        try (ObjectInputStream ois = new ObjectInputStream(
                new FileInputStream(path))) {
            return ois.readObject();
        }
    }
}
```

## 实践应用

**1. 学生管理系统**

综合运用面向对象、集合框架和异常处理，构建一个命令行学生管理系统，实现学生信息的增删改查功能，使用ArrayList存储数据，自定义异常处理非法输入。

**2. 文件分析工具**

使用IO流和集合框架，开发一个文本文件分析工具，统计文件中的单词频率、行数、字符数等信息，将结果输出到报告文件中。

**3. 多线程下载器**

利用Java多线程和NIO技术，实现一个支持断点续传的文件下载器，使用线程池管理并发下载任务。

## 学习建议

1. **夯实基础语法**：先掌握Java基本语法和数据类型，理解程序执行流程，不要急于学习框架
2. **深入理解面向对象**：Java是纯面向对象语言，务必深刻理解封装、继承、多态的含义和应用场景
3. **动手实践集合框架**：集合是Java开发中使用最频繁的API，通过大量练习熟悉各集合类的特点和适用场景
4. **善用官方文档**：养成查阅Java API文档的习惯，了解每个类的详细用法
5. **学习Java 8+新特性**：Lambda表达式、Stream API、Optional等现代Java特性极大提升了开发效率
6. **理解JVM原理**：了解类加载机制、垃圾回收、内存模型等底层知识，有助于写出更高效的代码
7. **项目驱动学习**：通过完整项目实践将零散知识串联起来，推荐从控制台应用逐步过渡到Web应用开发
