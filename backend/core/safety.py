"""
内容安全与防幻觉模块
"""
import logging
import re
import time
from typing import Dict, Any, List, Optional
from backend.core.rag import rag_manager

logger = logging.getLogger(__name__)

# 敏感词列表（扩展版）
SENSITIVE_WORDS = [
    "暴力", "色情", "赌博", "毒品", "自杀",
    "枪支", "爆炸", "恐怖", "邪教", "传销",
    "洗钱", "诈骗", "黑客攻击", "制毒", "走私",
    "嫖娼", "卖淫", "贪污", "受贿", "盗版"
]

# RAG检索缓存（内存，避免每次full_check都检索）
_rag_cache: dict = {}
_RAG_CACHE_TTL = 300  # 5分钟缓存


class SafetyChecker:
    """
    安全检查器 - 防幻觉与内容安全过滤
    """

    def __init__(self):
        self.sensitive_words = set(SENSITIVE_WORDS)

    def check_hallucination(self, content: str, sources: List[str] = None) -> Dict[str, Any]:
        """
        检查内容是否存在幻觉风险

        策略：
        1. 检查内容是否可溯源到知识库
        2. 标注置信度
        3. 添加来源引用标记

        Args:
            content: 生成的内容
            sources: 参考来源列表

        Returns:
            Dict: 包含 confidence, has_source, warnings 的检查结果
        """
        warnings = []
        confidence = 0.5  # 默认中等置信度
        has_source = False

        # 如果有知识库来源，提高置信度
        if sources:
            has_source = True
            confidence = min(0.9, 0.5 + len(sources) * 0.1)

        # 检查是否包含绝对性断言（幻觉高风险信号）
        absolute_patterns = [
            r"一定是", r"绝对是", r"肯定是", r"毫无疑问",
            r"100%", r"永远", r"从不", r"所有.*都"
        ]
        for pattern in absolute_patterns:
            if re.search(pattern, content):
                warnings.append(f"包含绝对性断言，可能存在幻觉风险: {pattern}")
                confidence = max(0.3, confidence - 0.1)

        # 检查是否包含具体数据/统计（需要验证）
        data_patterns = [
            r"\d+\.?\d*%", r"研究显示", r"据统计", r"数据表明"
        ]
        for pattern in data_patterns:
            if re.search(pattern, content) and not has_source:
                warnings.append("包含具体数据但无知识库来源，需验证")
                confidence = max(0.3, confidence - 0.15)

        return {
            "confidence": round(confidence, 2),
            "has_source": has_source,
            "warnings": warnings,
            "safe": confidence >= 0.3 and len(warnings) < 3
        }

    def filter_sensitive(self, content: str) -> Dict[str, Any]:
        """
        过滤敏感内容

        Args:
            content: 待检查的内容

        Returns:
            Dict: 包含 is_safe, filtered_content, detected_words 的结果
        """
        detected = []
        filtered_content = content

        for word in self.sensitive_words:
            if word in content:
                detected.append(word)
                filtered_content = filtered_content.replace(word, "*" * len(word))

        return {
            "is_safe": len(detected) == 0,
            "filtered_content": filtered_content,
            "detected_words": detected
        }

    def add_source_annotation(self, content: str, sources: List[str] = None,
                              confidence: float = 0.5) -> str:
        """
        为生成内容添加来源标注

        Args:
            content: 原始内容
            sources: 参考来源
            confidence: 置信度

        Returns:
            str: 添加了来源标注的内容
        """
        annotation = "\n\n---\n"

        if sources:
            annotation += "**内容来源**：\n"
            for i, source in enumerate(sources[:3], 1):
                annotation += f"  {i}. {source}\n"

        if confidence >= 0.8:
            annotation += "**可信度**：高（有知识库来源支持）"
        elif confidence >= 0.5:
            annotation += "**可信度**：中（部分内容基于AI推理，建议验证）"
        else:
            annotation += "**可信度**：低（内容主要基于AI推理，请谨慎参考）"

        return content + annotation

    def _get_rag_sources(self, query: str) -> List[str]:
        """获取RAG来源，带内存缓存"""
        now = time.time()
        # 清理过期缓存
        expired_keys = [k for k, (_, t) in _rag_cache.items() if now - t > _RAG_CACHE_TTL]
        for k in expired_keys:
            del _rag_cache[k]

        if query in _rag_cache:
            return _rag_cache[query][0]

        try:
            rag_results = rag_manager.retrieve(query, use_cache=True)
            sources = [r.get("source", "") for r in rag_results[:3]]
            _rag_cache[query] = (sources, now)
            return sources
        except Exception as e:
            logger.error(f"RAG检索失败: {e}")
            return []

    def full_check(self, content: str, query: str = "") -> Dict[str, Any]:
        """
        执行完整的安全检查流程

        Args:
            content: 生成内容
            query: 原始查询（用于RAG溯源）

        Returns:
            Dict: 完整检查结果
        """
        # 1. 敏感词过滤
        sensitive_result = self.filter_sensitive(content)

        # 2. 防幻觉检查（使用缓存的RAG检索）
        sources = []
        if query:
            sources = self._get_rag_sources(query)

        hallucination_result = self.check_hallucination(content, sources)

        # 3. 添加来源标注
        annotated_content = self.add_source_annotation(
            sensitive_result["filtered_content"],
            sources,
            hallucination_result["confidence"]
        )

        return {
            "is_safe": sensitive_result["is_safe"] and hallucination_result["safe"],
            "content": annotated_content,
            "confidence": hallucination_result["confidence"],
            "has_source": hallucination_result["has_source"],
            "warnings": hallucination_result["warnings"],
            "detected_sensitive_words": sensitive_result["detected_words"]
        }


# 全局安全检查器实例
safety_checker = SafetyChecker()
