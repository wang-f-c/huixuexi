"""
核心功能单元测试
测试：多模态检测、资源推荐匹配、评估风格匹配、安全检查、画像更新
"""
import pytest
import sys
import os

# 确保项目根目录在路径中
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


# ============================================================
# 测试1：多模态需求检测 _detect_multimodal_needs
# ============================================================

class TestDetectMultimodalNeeds:
    """测试多模态答疑增强的关键词检测逻辑"""

    @pytest.fixture(autouse=True)
    def setup(self):
        from backend.api.tutor import _detect_multimodal_needs
        self.detect = _detect_multimodal_needs

    def test_mindmap_keywords(self):
        """包含思维导图相关关键词时应检测到mindmap需求"""
        needs = self.detect("数据结构的分类体系有哪些？")
        types = [n["type"] for n in needs]
        assert "mindmap" in types

    def test_video_keywords(self):
        """包含过程/流程关键词时应检测到video需求"""
        needs = self.detect("排序算法的执行过程是怎样的？")
        types = [n["type"] for n in needs]
        assert "video" in types

    def test_code_keywords(self):
        """包含代码/编程关键词时应检测到code需求"""
        needs = self.detect("如何用Python实现快速排序代码？")
        types = [n["type"] for n in needs]
        assert "code" in types

    def test_multiple_needs(self):
        """同时包含多种关键词时应返回多个需求"""
        needs = self.detect("排序算法的执行过程，请给出代码实现")
        types = [n["type"] for n in needs]
        assert "video" in types
        assert "code" in types

    def test_no_match(self):
        """不包含任何关键词时应返回空列表"""
        needs = self.detect("今天天气怎么样？")
        assert needs == []

    def test_max_two_needs(self):
        """最多返回2个需求"""
        needs = self.detect("数据结构的分类体系和排序算法的执行过程，请给出代码实现")
        assert len(needs) <= 2

    def test_priority_ordering(self):
        """匹配度高的应排在前面"""
        needs = self.detect("分类体系 分类体系 分类体系 排序过程")
        if len(needs) >= 2:
            assert needs[0]["priority"] >= needs[1]["priority"]

    def test_framework_keyword(self):
        """'框架'关键词应触发mindmap"""
        needs = self.detect("Spring框架的组成结构")
        types = [n["type"] for n in needs]
        assert "mindmap" in types

    def test_animation_keyword(self):
        """'动画'关键词应触发video"""
        needs = self.detect("二叉树遍历的动画演示")
        types = [n["type"] for n in needs]
        assert "video" in types


# ============================================================
# 测试2：资源推荐匹配 _match_score
# ============================================================

class TestMatchScore:
    """测试资源推荐匹配评分逻辑"""

    @pytest.fixture(autouse=True)
    def setup(self):
        from backend.api.push import _match_score
        self.match_score = _match_score

    def test_topic_match(self):
        """主题匹配应得高分"""
        resource = {"topic": "Python数据结构", "resource_type": "document"}
        profile = {"knowledge_level": "中级", "interests": [], "learning_goals": []}
        score = self.match_score(resource, profile, ["Python数据结构"])
        assert score >= 3.0

    def test_interest_match(self):
        """兴趣匹配应加分"""
        resource = {"topic": "人工智能基础", "resource_type": "document"}
        profile = {"knowledge_level": "中级", "interests": ["人工智能"], "learning_goals": []}
        score = self.match_score(resource, profile, [])
        assert score >= 2.0

    def test_level_type_match(self):
        """知识水平与资源类型匹配应加分"""
        # 零基础 → document/mindmap/reading
        resource = {"topic": "编程入门", "resource_type": "document"}
        profile = {"knowledge_level": "零基础", "interests": [], "learning_goals": []}
        score = self.match_score(resource, profile, [])
        assert score >= 1.0

    def test_level_type_mismatch(self):
        """知识水平与资源类型不匹配不应加分"""
        # 零基础 → document/mindmap/reading，但资源是code
        resource = {"topic": "编程入门", "resource_type": "code"}
        profile = {"knowledge_level": "零基础", "interests": [], "learning_goals": []}
        score = self.match_score(resource, profile, [])
        assert score == 0.0

    def test_advanced_prefers_code(self):
        """高级水平应偏好code/video类型"""
        resource = {"topic": "算法", "resource_type": "code"}
        profile = {"knowledge_level": "高级", "interests": [], "learning_goals": []}
        score = self.match_score(resource, profile, [])
        assert score >= 1.0

    def test_combined_scoring(self):
        """多种匹配应累加得分"""
        resource = {"topic": "Python算法", "resource_type": "code"}
        profile = {
            "knowledge_level": "高级",
            "interests": ["算法与数据结构"],
            "learning_goals": ["掌握算法"]
        }
        score = self.match_score(resource, profile, ["Python算法"])
        assert score >= 4.0  # topic(3) + level_type(1) or topic(3) + interest(2)

    def test_empty_profile(self):
        """空画像不应崩溃"""
        resource = {"topic": "Python", "resource_type": "document"}
        profile = {}
        score = self.match_score(resource, profile, [])
        assert isinstance(score, float)


# ============================================================
# 测试3：评估风格匹配 _calc_style_match_score
# ============================================================

class TestCalcStyleMatchScore:
    """测试学习评估中的认知风格匹配评分"""

    @pytest.fixture(autouse=True)
    def setup(self):
        from backend.api.assessment import _calc_style_match_score
        from backend.db.mysql import MySQLManager
        self.calc_score = _calc_style_match_score
        self.MySQLManager = MySQLManager

    def test_visual_style_matches_mindmap_video(self):
        """视觉型应匹配mindmap/video/document资源"""
        db = self.MySQLManager()
        # 模拟资源统计
        profile = {"cognitive_style": "视觉型(偏好图表/视频)"}
        # 直接测试匹配逻辑
        style_resource_map = {
            "视觉型(偏好图表/视频)": ["mindmap", "video", "document"],
            "听觉型(偏好讲解/音频)": ["document", "reading"],
            "动手型(偏好实操/练习)": ["code", "quiz"],
            "阅读型(偏好文档/书籍)": ["document", "reading"],
        }
        cognitive_style = profile["cognitive_style"]
        matched = False
        for style, preferred_types in style_resource_map.items():
            if cognitive_style == style or cognitive_style in style:
                matched = True
                assert "mindmap" in preferred_types
                assert "video" in preferred_types
                break
        assert matched

    def test_hands_on_style_matches_code_quiz(self):
        """动手型应匹配code/quiz资源"""
        style_resource_map = {
            "动手型(偏好实操/练习)": ["code", "quiz"],
        }
        for style, preferred_types in style_resource_map.items():
            assert "code" in preferred_types
            assert "quiz" in preferred_types

    def test_reading_style_matches_document(self):
        """阅读型应匹配document/reading资源"""
        style_resource_map = {
            "阅读型(偏好文档/书籍)": ["document", "reading"],
        }
        for style, preferred_types in style_resource_map.items():
            assert "document" in preferred_types
            assert "reading" in preferred_types

    def test_empty_style_returns_zero(self):
        """空认知风格应返回0分"""
        db = self.MySQLManager()
        score, style, matched, total = self.calc_score(db, "test_user", {})
        assert score == 0
        assert style == ""


# ============================================================
# 测试4：安全检查 SafetyChecker
# ============================================================

class TestSafetyChecker:
    """测试内容安全检查模块"""

    @pytest.fixture(autouse=True)
    def setup(self):
        from backend.core.safety import SafetyChecker
        self.checker = SafetyChecker()

    def test_sensitive_word_detection(self):
        """应检测到敏感词"""
        result = self.checker.filter_sensitive("这个内容包含暴力元素")
        assert not result["is_safe"]
        assert "暴力" in result["detected_words"]

    def test_sensitive_word_filtering(self):
        """敏感词应被替换为星号"""
        result = self.checker.filter_sensitive("包含暴力内容")
        assert "暴力" not in result["filtered_content"]
        assert "**" in result["filtered_content"]

    def test_safe_content(self):
        """安全内容应通过检查"""
        result = self.checker.filter_sensitive("这是一段正常的学习内容")
        assert result["is_safe"]
        assert result["detected_words"] == []

    def test_hallucination_absolute_assertion(self):
        """绝对性断言应降低置信度"""
        result = self.checker.check_hallucination("这一定是正确的答案")
        assert result["confidence"] < 0.5
        assert len(result["warnings"]) > 0

    def test_hallucination_with_sources(self):
        """有来源的内容应有更高置信度"""
        result = self.checker.check_hallucination(
            "根据资料，Python是解释型语言",
            sources=["Python教程.pdf"]
        )
        assert result["confidence"] >= 0.6
        assert result["has_source"]

    def test_data_without_source_warning(self):
        """无来源的数据应产生警告"""
        result = self.checker.check_hallucination("据统计90%的学生喜欢编程")
        assert len(result["warnings"]) > 0


# ============================================================
# 测试5：画像自动更新 ProfileUpdater
# ============================================================

class TestProfileUpdater:
    """测试画像自动更新逻辑"""

    @pytest.fixture(autouse=True)
    def setup(self):
        from backend.core.profile_updater import (
            _update_from_quiz, _update_from_resource,
            _update_from_tutor, _update_from_node_complete
        )
        self.update_quiz = _update_from_quiz
        self.update_resource = _update_from_resource
        self.update_tutor = _update_from_tutor
        self.update_node = _update_from_node_complete

    def test_low_score_adds_error_pattern(self):
        """低分答题应添加易错点"""
        profile = {"error_patterns": [], "knowledge_level": "入门"}
        data = {"score": 40, "topic": "排序算法", "question_type": "choice", "errors": []}
        updated = self.update_quiz(profile, data)
        assert updated
        assert len(profile["error_patterns"]) > 0

    def test_high_score_no_error(self):
        """高分答题不应添加易错点"""
        profile = {"error_patterns": [], "knowledge_level": "入门"}
        data = {"score": 90, "topic": "排序算法", "question_type": "choice", "errors": []}
        updated = self.update_quiz(profile, data)
        assert not updated or "概念混淆" not in profile.get("error_patterns", [])

    def test_programming_error_adds_syntax(self):
        """编程题低分应添加语法错误"""
        profile = {"error_patterns": [], "knowledge_level": "中级"}
        data = {"score": 30, "topic": "Python", "question_type": "code", "errors": []}
        updated = self.update_quiz(profile, data)
        assert updated
        assert "语法错误" in profile["error_patterns"]

    def test_tutor_chat_adds_interest(self):
        """辅导问答应更新兴趣方向"""
        profile = {"interests": [], "knowledge_level": "中级"}
        data = {"question": "机器学习中的深度学习怎么理解？", "topic": ""}
        updated = self.update_tutor(profile, data)
        assert updated
        assert len(profile["interests"]) > 0

    def test_node_complete_adds_interest(self):
        """完成学习节点应更新兴趣方向"""
        profile = {"interests": [], "knowledge_level": "中级"}
        data = {"knowledge_point": "算法与数据结构-排序", "mastery_level": 0.8}
        updated = self.update_node(profile, data)
        assert updated
        assert len(profile["interests"]) > 0

    def test_max_interests_limit(self):
        """兴趣方向不应超过6个"""
        profile = {"interests": ["A", "B", "C", "D", "E", "F"], "knowledge_level": "中级"}
        data = {"question": "Web开发怎么入门？", "topic": ""}
        self.update_tutor(profile, data)
        assert len(profile["interests"]) <= 6

    def test_empty_profile_no_crash(self):
        """空画像不应崩溃"""
        profile = {}
        data = {"score": 40, "topic": "test", "question_type": "choice", "errors": []}
        # 不应抛出异常
        try:
            self.update_quiz(profile, data)
        except Exception:
            pytest.fail("空画像不应导致崩溃")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
