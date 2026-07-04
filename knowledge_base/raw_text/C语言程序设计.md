# C语言程序设计

## 概述

C语言是由Dennis Ritchie于1972年在贝尔实验室开发的通用编程语言，最初用于编写UNIX操作系统。C语言以其高效、灵活和接近硬件的特点著称，是操作系统、嵌入式系统、编译器和高性能计算等领域的首选语言。C语言被称为"中级语言"，既具有高级语言的结构化特性，又能进行底层的硬件操作。掌握C语言对于理解计算机底层运行机制、学习其他编程语言都有着不可替代的作用。

## 核心知识点

### 基础语法

C语言的语法简洁而强大，是许多现代编程语言的基础。

**数据类型与变量**

```c
#include <stdio.h>

int main() {
    // 基本数据类型
    char ch = 'A';           // 1字节
    short s = 32767;         // 2字节
    int i = 2147483647;      // 4字节
    long l = 123456789L;     // 4/8字节
    float f = 3.14f;         // 4字节
    double d = 3.141592653;  // 8字节

    // 无符号类型
    unsigned int ui = 4294967295U;

    // 类型大小
    printf("int大小: %zu字节\n", sizeof(int));
    printf("double大小: %zu字节\n", sizeof(double));

    // 常量定义
    const double PI = 3.14159265;
    #define MAX_SIZE 100

    return 0;
}
```

**运算符与表达式**

```c
// 算术运算符: + - * / % ++ --
// 关系运算符: == != < > <= >=
// 逻辑运算符: && || !
// 位运算符: & | ^ ~ << >>
// 赋值运算符: = += -= *= /= %=

int a = 10, b = 3;
int quotient = a / b;     // 3（整数除法）
int remainder = a % b;    // 1
double precise = (double)a / b;  // 3.333...

// 位运算应用
int flags = 0x0F;
int mask = 0x08;
if (flags & mask) {
    printf("第4位被设置\n");
}

int shifted = 1 << 5;  // 32，左移5位
```

**控制结构**

```c
// 条件语句
if (score >= 90) {
    printf("优秀\n");
} else if (score >= 60) {
    printf("及格\n");
} else {
    printf("不及格\n");
}

// switch语句
switch (grade) {
    case 'A': printf("优秀\n"); break;
    case 'B': printf("良好\n"); break;
    case 'C': printf("及格\n"); break;
    default:  printf("不及格\n"); break;
}

// 循环结构
for (int i = 0; i < 10; i++) {
    printf("%d ", i);
}

while (condition) {
    // 循环体
}

do {
    // 至少执行一次
} while (condition);
```

### 指针

指针是C语言最核心也是最难理解的概念，它直接操作内存地址，是C语言强大灵活性的根源。

**指针基础**

```c
int num = 42;
int *ptr = &num;  // ptr存储num的地址

printf("num的值: %d\n", num);          // 42
printf("num的地址: %p\n", &num);       // 0x7ffd...
printf("ptr的值(地址): %p\n", ptr);    // 0x7ffd...
printf("ptr指向的值: %d\n", *ptr);     // 42

*ptr = 100;  // 通过指针修改值
printf("num现在为: %d\n", num);  // 100
```

**指针与数组**

```c
int arr[] = {10, 20, 30, 40, 50};
int *p = arr;  // 数组名即首元素地址

// 以下四种访问等价
printf("%d\n", arr[2]);    // 30
printf("%d\n", *(arr+2));  // 30
printf("%d\n", p[2]);      // 30
printf("%d\n", *(p+2));    // 30

// 指针遍历数组
for (int *q = arr; q < arr + 5; q++) {
    printf("%d ", *q);
}
```

**多级指针与指针数组**

```c
// 二级指针
int x = 10;
int *p1 = &x;
int **p2 = &p1;
printf("x = %d\n", **p2);  // 10

// 指针数组 vs 数组指针
int *arr_ptr[5];     // 指针数组：5个指针的数组
int (*ptr_arr)[5];   // 数组指针：指向含5个int的数组的指针

// 函数指针
int add(int a, int b) { return a + b; }
int (*func_ptr)(int, int) = add;
printf("结果: %d\n", func_ptr(3, 5));  // 8
```

### 内存管理

C语言提供手动内存管理能力，程序员需要自行分配和释放堆内存。

**动态内存分配**

```c
#include <stdlib.h>
#include <string.h>

// malloc: 分配内存，不初始化
int *arr = (int *)malloc(10 * sizeof(int));
if (arr == NULL) {
    fprintf(stderr, "内存分配失败\n");
    exit(1);
}

// calloc: 分配内存并初始化为零
int *zeros = (int *)calloc(10, sizeof(int));

// realloc: 调整已分配内存大小
arr = (int *)realloc(arr, 20 * sizeof(int));

// 使用完毕必须释放
free(arr);
arr = NULL;  // 避免悬空指针

// 动态分配二维数组
int **matrix = (int **)malloc(rows * sizeof(int *));
for (int i = 0; i < rows; i++) {
    matrix[i] = (int *)malloc(cols * sizeof(int));
}

// 释放二维数组
for (int i = 0; i < rows; i++) {
    free(matrix[i]);
}
free(matrix);
```

**常见内存错误**

| 错误类型 | 描述 | 后果 |
|----------|------|------|
| 内存泄漏 | malloc后未free | 内存持续增长 |
| 悬空指针 | free后继续使用 | 未定义行为 |
| 重复释放 | 同一内存free两次 | 堆损坏 |
| 缓冲区溢出 | 写入超出分配范围 | 数据损坏/安全漏洞 |
| 使用未初始化内存 | 读取未赋值的内存 | 随机结果 |

### 结构体与联合体

**结构体**

```c
// 定义结构体
typedef struct {
    char name[50];
    int age;
    float score;
    struct {
        int year;
        int month;
        int day;
    } birthday;
} Student;

// 使用结构体
Student stu;
strcpy(stu.name, "张三");
stu.age = 20;
stu.score = 92.5;
stu.birthday.year = 2004;

// 结构体指针
Student *p_stu = &stu;
printf("姓名: %s\n", p_stu->name);
printf("年龄: %d\n", p_stu->age);

// 动态分配结构体
Student *new_stu = (Student *)malloc(sizeof(Student));
strcpy(new_stu->name, "李四");
new_stu->age = 21;
free(new_stu);

// 结构体数组
Student class[30];
```

**联合体与枚举**

```c
// 联合体：所有成员共享同一内存
typedef union {
    int i;
    float f;
    char str[20];
} Data;

Data d;
d.i = 10;
printf("d.i = %d\n", d.i);
d.f = 3.14;  // 此时d.i的值被覆盖
printf("d.f = %f\n", d.f);

// 枚举
typedef enum {
    RED,
    GREEN,
    BLUE,
    COLOR_COUNT
} Color;

Color c = GREEN;
```

### 文件操作

C语言通过文件指针（FILE*）进行文件操作，提供文本模式和二进制模式。

**文件读写**

```c
#include <stdio.h>

// 文本文件操作
void textFileDemo() {
    // 写入文件
    FILE *fp = fopen("data.txt", "w");
    if (fp == NULL) {
        perror("打开文件失败");
        return;
    }
    fprintf(fp, "姓名: %s\n年龄: %d\n", "张三", 20);
    fclose(fp);

    // 读取文件
    fp = fopen("data.txt", "r");
    char line[256];
    while (fgets(line, sizeof(line), fp)) {
        printf("%s", line);
    }
    fclose(fp);
}

// 二进制文件操作
void binaryFileDemo() {
    int data[] = {1, 2, 3, 4, 5};
    int n = sizeof(data) / sizeof(data[0]);

    // 写入二进制
    FILE *fp = fopen("data.bin", "wb");
    fwrite(data, sizeof(int), n, fp);
    fclose(fp);

    // 读取二进制
    int buffer[5];
    fp = fopen("data.bin", "rb");
    size_t read_count = fread(buffer, sizeof(int), n, fp);
    fclose(fp);

    for (size_t i = 0; i < read_count; i++) {
        printf("%d ", buffer[i]);
    }
}
```

**文件操作模式**

| 模式 | 描述 | 文件存在时 | 文件不存在时 |
|------|------|-----------|-------------|
| r | 只读 | 从头读取 | 失败 |
| w | 只写 | 截断为0 | 创建新文件 |
| a | 追加 | 从末尾写 | 创建新文件 |
| r+ | 读写 | 从头读写 | 失败 |
| w+ | 读写 | 截断为0 | 创建新文件 |
| rb/wb/ab | 二进制模式 | 同上 | 同上 |

## 实践应用

**1. 学生成绩管理系统**

使用结构体数组存储学生信息，实现增删改查、排序、统计等功能，数据持久化到文件中，综合运用指针、结构体、文件操作等知识。

**2. 简易链表库**

实现单向链表、双向链表和循环链表，包含插入、删除、查找、反转等操作，深入理解指针和动态内存管理。

**3. 文本文件分析器**

读取文本文件，统计字符数、单词数、行数，查找特定字符串出现的位置，支持命令行参数输入。

## 学习建议

1. **重视指针学习**：指针是C语言的灵魂，也是最大的难点。建议画内存图辅助理解，逐步从一级指针过渡到多级指针
2. **理解内存模型**：掌握栈、堆、数据段、代码段的布局，理解变量的存储类别和生命周期
3. **动手调试**：使用GDB或IDE调试器逐步跟踪程序执行，观察变量和内存的变化
4. **防范内存错误**：养成检查malloc返回值、及时free、置NULL的好习惯，使用Valgrind等工具检测内存泄漏
5. **阅读优秀源码**：阅读Linux内核、Redis等C语言开源项目的代码，学习工程级C代码的写法
6. **循序渐进**：从简单程序开始，逐步增加复杂度，不要一开始就追求底层系统编程
7. **结合计算机组成原理**：C语言与硬件关系密切，结合计算机组成原理的学习能更深入理解C语言的行为
