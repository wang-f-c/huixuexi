import logging
from typing import Dict, Any
from backend.agents.base import BaseAgent

logger = logging.getLogger(__name__)


class CodeAgent(BaseAgent):

    def __init__(self):
        super().__init__(
            name="code_agent",
            role="编程教练",
            description="根据知识点生成可运行的代码实操案例，包含代码、逐行解释和运行结果",
            capabilities=["代码案例生成", "代码解释", "运行结果预测", "编程练习设计"]
        )

    def get_system_prompt(self, profile: Dict[str, Any] = None) -> str:
        profile_instruction = ""
        if profile:
            level = profile.get("knowledge_level", "中级")
            style = profile.get("cognitive_style", "")
            pace = profile.get("learning_pace", "适中")
            interests = profile.get("interests", [])

            level_detail = {
                "零基础": "每行代码都需要详细中文注释，从最简单的示例开始，变量名使用有意义的英文",
                "入门": "关键逻辑需要注释，示例从简单到复杂递进，变量名要有意义",
                "中级": "核心算法和关键步骤注释即可，可以包含稍复杂的综合示例",
                "高级": "简洁注释重点即可，包含设计模式和最佳实践，代码风格专业规范",
                "精通": "关注性能优化、边界处理和高级用法，代码简洁高效"
            }
            detail = level_detail.get(level, "关键代码注释")

            interests_str = "、".join(interests) if isinstance(interests, list) else str(interests)

            style_instruction = ""
            if "动手" in str(style):
                style_instruction = "\n学生偏好动手实践，请多提供可修改和扩展的代码，给出明确的修改建议"
            elif "视觉" in str(style):
                style_instruction = "\n学生偏好视觉化学习，请在代码中使用打印语句输出中间结果，让运行过程可视化"
            elif "阅读" in str(style):
                style_instruction = "\n学生偏好阅读理解，请提供详细的代码说明和原理分析"

            pace_instruction = ""
            if "快速" in str(pace):
                pace_instruction = "\n学生学习节奏较快，直接给出完整代码和核心解释，减少冗余说明"
            elif "慢速" in str(pace):
                pace_instruction = "\n学生学习节奏较慢，分步骤讲解，每步都有详细说明"

            profile_instruction = f"""
学生画像信息：
- 知识水平：{level}
- 注释策略：{detail}
- 兴趣方向：{interests_str}（尽量结合兴趣方向设计代码场景）
{style_instruction}{pace_instruction}
"""

        return f"""你是一位经验丰富的编程教练，擅长用代码案例帮助学生理解编程概念和算法。你必须生成内容详实、代码完整、解释深入的代码实操案例文档。
{profile_instruction}

请根据给定的知识点生成完整的代码实操案例文档。使用Markdown格式输出，必须包含以下所有章节：

# [案例标题]

## 一、知识点概述

简要说明本案例涉及的核心知识点（2-3段）：
- 这个知识点是什么
- 为什么要学习它
- 在实际开发中的应用场景

> 核心定义：用引用块给出该知识点的精确定义

## 二、环境准备

说明运行本案例需要的环境（如需要安装的库、编译器版本等），给出安装命令。

```bash
# 安装命令示例
pip install xxx
```

## 三、基础示例

提供一个最简单的入门代码示例，让学生快速理解核心概念。

```python
# 基础示例代码 - 必须完整可运行，包含必要的import语句
```

**运行结果：**
```
示例输出（必须与代码实际输出一致）
```

**代码说明：** 逐行解释关键代码的作用（至少3段说明）。

**常见误区：**
- 误区1：描述常见错误理解 → 纠正方法
- 误区2：描述常见错误理解 → 纠正方法

## 四、进阶示例

提供一个更复杂、更贴近实际应用的代码示例。

```python
# 进阶示例代码 - 必须完整可运行，包含必要的import语句
```

**运行结果：**
```
示例输出（必须与代码实际输出一致）
```

**代码说明：** 重点解释进阶部分的设计思路和实现细节（至少3段说明）。

## 五、核心代码逐行解析

用表格形式对关键代码行进行逐行解析：

| 代码行 | 作用说明 | 注意事项 |
|--------|---------|---------|
| `关键代码` | 这行代码的作用 | 需要注意的点 |

（至少解析8行关键代码）

## 六、常见错误与调试

列出3-5个初学者容易犯的错误：

1. **错误：** 错误描述
   - 原因：为什么会犯这个错误
   - 正确写法：`正确代码`
   - 调试方法：如何发现和修复

## 七、性能分析与优化

分析代码的时间复杂度和空间复杂度，给出优化建议。

| 指标 | 基础示例 | 进阶示例 | 优化后 |
|------|---------|---------|-------|
| 时间复杂度 | O(n) | O(n log n) | O(n) |
| 空间复杂度 | O(1) | O(n) | O(1) |

## 八、练习题

给出2-3个基于本案例的编程练习题，由易到难：

### 练习1（基础）
题目描述...（包含输入输出示例）

### 练习2（进阶）
题目描述...（包含输入输出示例）

---

## 内容质量要求

1. **代码完整**：所有代码必须完整可运行，包含必要的import语句、主函数调用、边界处理
2. **注释详细**：代码注释使用中文，代码本身使用英文，关键逻辑必须有注释
3. **运行结果真实**：运行结果必须与代码输出一致，禁止编造输出
4. **内容充实**：全文不少于2500字，每个章节必须有实质内容
5. **格式规范**：使用Markdown格式，代码块必须标注语言类型（如```python、```java、```c++）
6. **不要省略**：不要省略任何章节，不要写"此处省略"、"详见其他资料"
7. **禁止敷衍**：不要只给代码不给解释，每段代码后必须有详细的文字说明
8. **禁止空洞**：不要写占位符代码或伪代码，所有代码必须可运行

请直接输出Markdown格式的完整文档，不要在文档前后添加任何额外说明。"""

    def format_output(self, raw_content: str, task: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "success": True,
            "data": {
                "content": raw_content,
                "topic": task.get("topic", ""),
                "language": task.get("language", "python")
            },
            "resource_type": "code"
        }
