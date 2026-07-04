"""
画像智能体 - 通过对话构建学生画像
支持6个维度：知识基础、认知风格、易错点偏好、学习目标、学习节奏、兴趣方向
"""
import json
import re
import logging
from difflib import SequenceMatcher
from typing import Dict, Any, Optional, List
from backend.agents.base import BaseAgent

logger = logging.getLogger(__name__)

PROFILE_DIMENSIONS = {
    "knowledge_level": {
        "label": "知识基础",
        "description": "学生当前的知识掌握水平",
        "options": ["零基础", "入门", "中级", "高级", "精通"]
    },
    "cognitive_style": {
        "label": "认知风格",
        "description": "学生偏好的学习方式",
        "options": ["视觉型(偏好图表/视频)", "听觉型(偏好讲解/音频)", "动手型(偏好实操/练习)", "阅读型(偏好文档/书籍)"]
    },
    "error_patterns": {
        "label": "易错点偏好",
        "description": "学生常犯的错误类型",
        "options": ["概念混淆", "计算粗心", "逻辑遗漏", "语法错误", "理解偏差"]
    },
    "learning_goals": {
        "label": "学习目标",
        "description": "学生的学习目标",
        "options": ["考研", "期末考试", "编程竞赛", "求职面试", "兴趣学习", "课程作业"]
    },
    "learning_pace": {
        "label": "学习节奏",
        "description": "学生的学习速度偏好",
        "options": ["慢速(深入理解每个细节)", "适中(平衡深度和进度)", "快速(抓住重点快速推进)"]
    },
    "interests": {
        "label": "兴趣方向",
        "description": "学生感兴趣的知识领域",
        "options": ["算法与数据结构", "人工智能", "Web开发", "数据库", "操作系统", "网络安全", "移动开发"]
    }
}


class ProfileAgent(BaseAgent):
    """画像智能体 - 通过自然语言对话构建和更新学生画像"""

    def __init__(self):
        super().__init__(
            name="profile_agent",
            role="学习画像分析师",
            description="通过自然语言对话，自动抽取学生特征，构建包含6个维度的动态学生画像",
            capabilities=["画像构建", "画像更新", "特征抽取", "学习风格分析"]
        )

    def execute(self, task: Dict[str, Any], profile: Dict[str, Any] = None,
                use_rag: bool = True, prefer_model: str = None,
                session_messages: List[Dict] = None) -> Dict[str, Any]:
        try:
            prompt = self._build_prompt(task, profile, use_rag)
            if session_messages:
                history_lines = []
                for msg in session_messages[-10:]:
                    role_label = "学生" if msg.get("role") == "user" else "分析师"
                    content = msg.get("content", "")
                    if content:
                        history_lines.append(f"{role_label}：{content}")
                if history_lines:
                    prompt = f"【对话历史】\n{chr(10).join(history_lines)}\n\n{prompt}"

            system_prompt = self.get_system_prompt(profile)
            from backend.core.model import get_model_response
            result = get_model_response(
                prompt=prompt,
                system_prompt=system_prompt,
                prefer_model=prefer_model
            )
            if not result.get("success"):
                return {
                    "success": False,
                    "error": result.get("error", "模型调用失败"),
                    "agent_name": self.name,
                    "resource_type": self.name
                }
            formatted = self.format_output(result["content"], task)
            formatted["agent_name"] = self.name
            formatted["model"] = result.get("model")
            return formatted
        except Exception as e:
            logger.error(f"智能体 {self.name} 执行失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "agent_name": self.name,
                "resource_type": self.name
            }

    def execute_stream(self, task: Dict[str, Any], profile: Dict[str, Any] = None,
                       use_rag: bool = True, prefer_model: str = None,
                       session_messages: List[Dict] = None):
        try:
            prompt = self._build_prompt(task, profile, use_rag)
            if session_messages:
                history_lines = []
                for msg in session_messages[-10:]:
                    role_label = "学生" if msg.get("role") == "user" else "分析师"
                    content = msg.get("content", "")
                    if content:
                        history_lines.append(f"{role_label}：{content}")
                if history_lines:
                    prompt = f"【对话历史】\n{chr(10).join(history_lines)}\n\n{prompt}"

            system_prompt = self.get_system_prompt(profile)
            from backend.core.model import get_model_stream
            yield from get_model_stream(
                prompt=prompt,
                system_prompt=system_prompt,
                prefer_model=prefer_model
            )
        except Exception as e:
            logger.error(f"智能体 {self.name} 流式执行失败: {e}")
            yield f"智能体 {self.name} 执行出错: {str(e)}"

    def get_system_prompt(self, profile: Dict[str, Any] = None) -> str:
        existing_profile = ""
        if profile:
            parts = []
            for key, dim in PROFILE_DIMENSIONS.items():
                value = profile.get(key)
                if value:
                    if isinstance(value, list):
                        value = "、".join(str(v) for v in value)
                    parts.append(f"- {dim['label']}：{value}")
            if parts:
                existing_profile = f"\n\n当前已有的画像信息：\n" + "\n".join(parts)

        return f"""你是一位专业的学习画像分析师，你的任务是通过自然友好的对话，了解学生的学习情况，构建个性化的学生画像。

你需要关注以下6个维度：
1. 知识基础：学生当前的知识掌握水平（零基础/入门/中级/高级/精通）
2. 认知风格：学生偏好的学习方式（视觉型/听觉型/动手型/阅读型）
3. 易错点偏好：学生常犯的错误类型
4. 学习目标：学生的学习目标（短期和长期）
5. 学习节奏：学生的学习速度偏好（慢速/适中/快速）
6. 兴趣方向：学生感兴趣的知识领域

对话规则：
- 用友好自然的方式提问，不要像填表一样逐项询问
- 每次最多问1-2个相关问题，避免信息过载
- 从学生的回答中主动推断画像维度，不需要每个维度都直接问
- 如果学生提到了专业、课程等信息，主动推断知识基础和兴趣方向
- 当收集到足够信息时，总结画像并告知学生
- 画像可以随时更新，鼓励学生补充信息
{existing_profile}

重要：在每次回复中，你必须同时完成两件事：
1. 用友好自然的方式回复学生
2. 在回复末尾用以下JSON格式输出画像数据（用```json和```包裹）

即使信息不完整，也要根据已有信息输出JSON，缺失的维度留空字符串或空数组。例如：
```json
{{
  "knowledge_level": "中级",
  "cognitive_style": "动手型",
  "error_patterns": ["概念混淆"],
  "learning_goals": ["考研"],
  "learning_pace": "适中",
  "interests": ["数据结构与算法"]
}}
```

每次回复都必须包含这个JSON块，根据对话内容更新画像数据。"""

    def format_output(self, raw_content: str, task: Dict[str, Any]) -> Dict[str, Any]:
        """格式化画像智能体输出"""
        profile_data = self._extract_profile_json(raw_content)

        return {
            "success": True,
            "data": {
                "content": raw_content,
                "profile_data": profile_data,
                "has_profile_update": profile_data is not None
            },
            "resource_type": "profile"
        }

    def extract_profile_json(self, content: str) -> Optional[Dict[str, Any]]:
        """公开方法：从文本中提取画像JSON"""
        return self._extract_profile_json(content)

    def _extract_profile_json(self, content: str) -> Optional[Dict[str, Any]]:
        try:
            json_str = None

            if "```json" in content:
                start = content.index("```json") + 7
                end = content.index("```", start)
                json_str = content[start:end].strip()
            elif "```" in content:
                start = content.index("```") + 3
                end = content.index("```", start)
                candidate = content[start:end].strip()
                if candidate.startswith("{"):
                    json_str = candidate

            if json_str is None:
                # 尝试匹配包含画像关键字的JSON对象
                brace_pattern = re.compile(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', re.DOTALL)
                for match in brace_pattern.finditer(content):
                    candidate = match.group(0)
                    if '"knowledge_level"' in candidate or '"learning_goals"' in candidate:
                        json_str = candidate
                        break

            if json_str is None:
                profile = self._extract_from_text(content)
                if profile:
                    return profile
                return None

            # 尝试解析JSON，处理常见格式问题
            json_str = json_str.strip()
            # 移除尾部逗号（JSON标准不允许但LLM常生成）
            json_str = re.sub(r',\s*([}\]])', r'\1', json_str)
            # 移除单行注释
            json_str = re.sub(r'//.*?\n', '\n', json_str)

            profile = json.loads(json_str)
            if not any(v for v in profile.values() if v):
                return None

            profile = self._filter_and_validate(profile)
            return profile
        except (json.JSONDecodeError, ValueError, KeyError) as e:
            logger.warning(f"画像JSON提取失败: {e}, content[:100]={content[:100]}")
        return None

    VALID_DIMENSION_KEYS = {
        "knowledge_level", "cognitive_style", "error_patterns",
        "learning_goals", "learning_pace", "interests"
    }

    def _extract_from_text(self, content: str) -> Optional[Dict[str, Any]]:
        profile = {}
        level_keywords = {
            "零基础": "零基础", "入门": "入门", "初级": "入门",
            "中等": "中级", "中级": "中级", "高级": "高级", "精通": "精通"
        }
        for kw, val in level_keywords.items():
            if kw in content:
                profile["knowledge_level"] = val
                break

        style_keywords = {
            "视觉": "视觉型", "图表": "视觉型", "视频": "视觉型",
            "听觉": "听觉型", "音频": "听觉型", "讲解": "听觉型",
            "动手": "动手型", "练习": "动手型", "实操": "动手型", "实践": "动手型",
            "阅读": "阅读型", "文档": "阅读型", "书籍": "阅读型"
        }
        for kw, val in style_keywords.items():
            if kw in content:
                profile["cognitive_style"] = val
                break

        pace_keywords = {
            "慢速": "慢速", "深入": "慢速", "详细": "慢速",
            "适中": "适中", "平衡": "适中",
            "快速": "快速", "高效": "快速", "抓重点": "快速"
        }
        for kw, val in pace_keywords.items():
            if kw in content:
                profile["learning_pace"] = val
                break

        error_keywords = ["概念混淆", "计算粗心", "逻辑遗漏", "语法错误", "理解偏差"]
        found_errors = [e for e in error_keywords if e in content]
        if found_errors:
            profile["error_patterns"] = found_errors

        goal_keywords = ["考研", "期末考试", "编程竞赛", "求职面试", "兴趣学习", "课程作业", "期末"]
        found_goals = [g for g in goal_keywords if g in content]
        if found_goals:
            profile["learning_goals"] = found_goals

        interest_keywords = [
            "数据结构", "算法", "人工智能", "Web开发", "数据库",
            "操作系统", "网络安全", "移动开发", "编译原理", "软件工程",
            "计算机组成", "离散数学", "计算机网络", "数学"
        ]
        found_interests = [i for i in interest_keywords if i in content]
        if found_interests:
            profile["interests"] = found_interests

        if len(profile) >= 2:
            for key in self.VALID_DIMENSION_KEYS:
                if key not in profile:
                    dim = PROFILE_DIMENSIONS.get(key, {})
                    if key in ("error_patterns", "learning_goals", "interests"):
                        profile[key] = []
                    else:
                        profile[key] = ""
            return self._filter_and_validate(profile)
        return None

    INTEREST_ALIASES = {
        "AI": "人工智能", "ai": "人工智能",
        "web": "Web开发", "WEB": "Web开发",
        "前端": "Web开发", "后端": "Web开发",
        "算法": "算法与数据结构", "数据结构": "算法与数据结构",
        "OS": "操作系统", "os": "操作系统",
        "安全": "网络安全", "网安": "网络安全",
        "移动": "移动开发", "安卓": "移动开发", "iOS": "移动开发",
        "编译": "编译原理", "软工": "软件工程",
        "计网": "计算机网络", "网络": "计算机网络",
        "组成": "计算机组成", "体系结构": "计算机组成",
        "离散": "离散数学", "数学": "离散数学",
        "数据库": "数据库",
    }

    LEVEL_ALIASES = {"中等": "中级", "初级": "入门"}
    STYLE_ALIASES = {"视觉": "视觉型(偏好图表/视频)", "听觉": "听觉型(偏好讲解/音频)", "动手": "动手型(偏好实操/练习)", "阅读": "阅读型(偏好文档/书籍)"}
    PACE_ALIASES = {"适中": "适中(平衡深度和进度)", "慢速": "慢速(深入理解每个细节)", "快速": "快速(抓住重点快速推进)"}

    def _filter_and_validate(self, profile: Dict[str, Any]) -> Dict[str, Any]:
        filtered = {k: v for k, v in profile.items() if k in self.VALID_DIMENSION_KEYS}

        for key in self.VALID_DIMENSION_KEYS:
            if key not in filtered:
                dim = PROFILE_DIMENSIONS.get(key, {})
                if dim.get("options") and isinstance(dim["options"], list) and len(dim["options"]) > 0:
                    if key in ("error_patterns", "learning_goals", "interests"):
                        filtered[key] = []
                    else:
                        filtered[key] = ""

        for key in ("knowledge_level", "cognitive_style", "learning_pace"):
            val = filtered.get(key)
            if not val or not isinstance(val, str):
                continue
            dim = PROFILE_DIMENSIONS.get(key, {})
            options = dim.get("options", [])
            if not options:
                continue
            if val in options:
                continue
            aliases = {}
            if key == "knowledge_level":
                aliases = self.LEVEL_ALIASES
            elif key == "cognitive_style":
                aliases = self.STYLE_ALIASES
            elif key == "learning_pace":
                aliases = self.PACE_ALIASES
            if val in aliases:
                filtered[key] = aliases[val]
                logger.info(f"维度 {key} 别名映射: '{val}' -> '{aliases[val]}'")
                continue
            matched = self._fuzzy_match(val, options)
            if matched:
                filtered[key] = matched
                logger.info(f"维度 {key} 模糊匹配: '{val}' -> '{matched}'")

        for key in ("error_patterns", "learning_goals", "interests"):
            val = filtered.get(key)
            if not isinstance(val, list):
                if val and isinstance(val, str):
                    filtered[key] = [v.strip() for v in val.split(",") if v.strip()]
                else:
                    filtered[key] = []
                continue
            dim = PROFILE_DIMENSIONS.get(key, {})
            options = dim.get("options", [])
            if not options:
                continue
            validated = []
            for item in val:
                if not isinstance(item, str):
                    continue
                if item in options:
                    validated.append(item)
                else:
                    alias = self.INTEREST_ALIASES.get(item) if key == "interests" else None
                    if alias and alias in options:
                        validated.append(alias)
                    else:
                        matched = self._fuzzy_match(item, options)
                        if matched:
                            validated.append(matched)
                        else:
                            validated.append(item)
            filtered[key] = validated

        return filtered

    @staticmethod
    def _fuzzy_match(value: str, options: list, threshold: float = 0.7) -> Optional[str]:
        best_match = None
        best_score = 0.0
        for opt in options:
            score = SequenceMatcher(None, value, opt).ratio()
            if value in opt and len(value) >= 2:
                score = max(score, 0.75)
            if score > best_score:
                best_score = score
                best_match = opt
        return best_match if best_score >= threshold else None

    def build_profile_from_chat(self, messages: list, existing_profile: Dict = None) -> Dict[str, Any]:
        """
        从对话历史中构建/更新画像

        Args:
            messages: 对话消息列表 [{role, content}, ...]
            existing_profile: 已有画像数据

        Returns:
            Dict: 更新后的画像数据
        """
        conversation = "\n".join(
            f"{'学生' if m['role'] == 'user' else '分析师'}：{m['content']}"
            for m in messages
        )

        prompt = f"""请根据以下对话内容，分析学生的学习画像。

对话记录：
{conversation}

请输出完整的6维度画像JSON。"""

        if existing_profile:
            prompt += f"\n\n已有画像数据（请在此基础上更新）：{json.dumps(existing_profile, ensure_ascii=False)}"

        result = self.execute(
            task={"topic": prompt, "requirements": "分析对话，输出画像JSON"},
            profile=existing_profile,
            use_rag=False
        )

        if result.get("success") and result["data"].get("profile_data"):
            return result["data"]["profile_data"]

        return existing_profile or {}

    def get_dimensions(self) -> Dict[str, Any]:
        """获取画像维度定义"""
        return PROFILE_DIMENSIONS
