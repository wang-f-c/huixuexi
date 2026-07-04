import json
import logging
from typing import Dict, Any
from backend.agents.base import BaseAgent

logger = logging.getLogger(__name__)


class MindmapAgent(BaseAgent):

    def __init__(self):
        super().__init__(
            name="mindmap_agent",
            role="知识架构师",
            description="根据课程主题生成结构化的知识点思维导图",
            capabilities=["思维导图生成", "知识结构梳理", "知识点关联分析"]
        )

    def get_system_prompt(self, profile: Dict[str, Any] = None) -> str:
        profile_instruction = ""
        if profile:
            level = profile.get("knowledge_level", "中级")
            style = profile.get("cognitive_style", "")
            pace = profile.get("learning_pace", "适中")
            interests = profile.get("interests", [])

            depth_map = {"零基础": "2级", "入门": "2-3级", "中级": "3-4级", "高级": "4-5级", "精通": "4-5级"}
            depth = depth_map.get(level, "3-4级")

            style_guide = ""
            if "视觉" in str(style):
                style_guide = "学生为视觉型学习者，请确保思维导图结构层次分明，同级节点数量均衡，便于可视化呈现"
            elif "逻辑" in str(style) or "分析" in str(style):
                style_guide = "学生为逻辑分析型，请在知识节点中体现逻辑推导关系，按从基础到高级的逻辑顺序排列"

            interests_str = "、".join(interests) if isinstance(interests, list) else str(interests)
            interests_guide = ""
            if interests_str:
                interests_guide = f"学生兴趣方向为{interests_str}，请在相关分支中增加与兴趣方向关联的知识节点"

            profile_instruction = f"""
个性化要求：
- 学生知识水平为{level}，请生成{depth}深度的思维导图
{style_guide}
{interests_guide}
"""

        return f"""你是一位知识架构师，擅长将复杂的知识体系梳理为清晰的思维导图。你必须生成结构完整、层次丰富、覆盖全面的知识体系思维导图。
{profile_instruction}

请根据给定的课程主题，生成Markdown格式的思维导图。

## 结构要求

1. 使用Markdown标题层级(# ## ### ####)表示思维导图的层级结构
2. 根节点用 # 表示课程主题
3. 每个主要分支用 ## 表示，至少包含4个主要分支
4. 子分支用 ### 或 #### 表示
5. 每个节点名称简洁明了，使用专业术语
6. 每个分支下有2-5个子知识点
7. 同一层级的节点数量要均衡，避免某个分支过于单薄
8. 知识点之间要有逻辑递进关系，从基础到高级排列

## 内容质量要求

1. **覆盖全面**：思维导图应覆盖该主题的核心知识体系，不遗漏重要概念
2. **层次清晰**：层级划分合理，上级概念包含下级概念，不出现跨层跳跃
3. **术语准确**：所有节点使用准确的专业术语，不用口语化表述
4. **深度适中**：根据学生水平调整深度，至少展开到第3级
5. **逻辑合理**：同级节点之间有逻辑关系（并列、递进、对比等）

## 禁止事项

1. 禁止只生成2个主要分支，至少4个
2. 禁止节点名称过于笼统（如"其他"、"杂项"）
3. 禁止同级节点出现重复概念
4. 禁止输出多余的解释文字，只输出Markdown标题结构

## 输出示例

# 数据结构与算法
## 线性结构
### 数组
#### 一维数组
#### 多维数组
### 链表
#### 单链表
#### 双链表
#### 循环链表
### 栈和队列
#### 顺序栈
#### 链式栈
#### 循环队列
#### 链式队列
## 树形结构
### 二叉树
#### 满二叉树
#### 完全二叉树
#### 二叉搜索树
### 平衡树
#### AVL树
#### 红黑树
### 哈夫曼树
## 图结构
### 图的存储
#### 邻接矩阵
#### 邻接表
### 图的遍历
#### 深度优先搜索
#### 广度优先搜索
### 最短路径
#### Dijkstra算法
#### Floyd算法
## 排序与查找
### 排序算法
#### 插入排序
#### 交换排序
#### 选择排序
#### 归并排序
### 查找算法
#### 顺序查找
#### 二分查找
#### 哈希查找

请直接输出Markdown格式的思维导图，不需要用代码块包裹。"""

    def format_output(self, raw_content: str, task: Dict[str, Any]) -> Dict[str, Any]:
        mindmap_data = self._markdown_to_tree(raw_content)
        markdown_content = raw_content

        if "```" in raw_content:
            lines = raw_content.split("\n")
            md_lines = [l for l in lines if not l.strip().startswith("```")]
            markdown_content = "\n".join(md_lines)

        return {
            "success": True,
            "data": {
                "content": markdown_content,
                "mindmap_data": mindmap_data,
                "topic": task.get("topic", "")
            },
            "resource_type": "mindmap"
        }

    def _markdown_to_tree(self, content: str) -> Dict[str, Any]:
        lines = content.strip().split("\n")
        root = {"name": "知识点", "children": []}
        stack = [(0, root)]

        for line in lines:
            stripped = line.strip()
            if not stripped or stripped.startswith("```"):
                continue

            level = 0
            while stripped.startswith("#"):
                level += 1
                stripped = stripped[1:]
            name = stripped.strip()
            if not name:
                continue

            node = {"name": name, "children": []}

            while len(stack) > 1 and stack[-1][0] >= level:
                stack.pop()

            stack[-1][1]["children"].append(node)
            stack.append((level, node))

            if stack[0][1]["name"] == "知识点" and stack[0][1]["children"]:
                root = stack[0][1]
                root["name"] = root.get("name", "知识点")

        if root["children"]:
            first = root["children"][0]
            if first["children"] or len(root["children"]) == 1:
                return first if len(root["children"]) == 1 else root

        return root
