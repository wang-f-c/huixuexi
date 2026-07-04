"""
学习路径编辑 & 资源收藏功能单元测试
测试：路径状态更新、节点信息编辑、收藏切换、收藏列表查询
"""
import pytest
import sys
import os
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


# ============================================================
# 测试1：学习路径状态更新 update_path_status
# ============================================================

class TestUpdatePathStatus:
    """测试学习路径状态更新功能"""

    @pytest.fixture(autouse=True)
    def setup(self):
        from backend.db.mysql import update_path_status
        self.update_path_status = update_path_status

    def test_invalid_status_rejected(self):
        """无效状态值应被拒绝"""
        result = self.update_path_status(1, 'invalid_status')
        assert result is False

    def test_empty_status_rejected(self):
        """空状态值应被拒绝"""
        result = self.update_path_status(1, '')
        assert result is False

    def test_valid_statuses_accepted(self):
        """有效状态值应被接受（即使数据库操作可能失败）"""
        valid_statuses = ['active', 'paused', 'completed']
        for status in valid_statuses:
            # 仅验证状态校验逻辑不抛异常，数据库操作会mock
            with patch('backend.db.mysql.MySQLManager') as MockDB:
                mock_db = MockDB.return_value
                mock_db.execute.return_value = 1
                result = self.update_path_status(1, status)
                assert result is True

    def test_update_to_paused(self):
        """更新路径状态为暂停"""
        with patch('backend.db.mysql.MySQLManager') as MockDB:
            mock_db = MockDB.return_value
            mock_db.execute.return_value = 1
            result = self.update_path_status(1, 'paused')
            assert result is True
            mock_db.execute.assert_called_once_with(
                "UPDATE tb_learning_path SET status = %s WHERE id = %s",
                ('paused', 1)
            )

    def test_update_to_active(self):
        """更新路径状态为恢复"""
        with patch('backend.db.mysql.MySQLManager') as MockDB:
            mock_db = MockDB.return_value
            mock_db.execute.return_value = 1
            result = self.update_path_status(1, 'active')
            assert result is True

    def test_update_nonexistent_path(self):
        """更新不存在的路径应返回False"""
        with patch('backend.db.mysql.MySQLManager') as MockDB:
            mock_db = MockDB.return_value
            mock_db.execute.return_value = 0
            result = self.update_path_status(99999, 'paused')
            assert result is False


# ============================================================
# 测试2：节点信息编辑 update_node_info
# ============================================================

class TestUpdateNodeInfo:
    """测试学习节点信息编辑功能"""

    @pytest.fixture(autouse=True)
    def setup(self):
        from backend.db.mysql import update_node_info
        self.update_node_info = update_node_info

    def test_no_fields_returns_false(self):
        """不提供任何字段应返回False"""
        result = self.update_node_info(1)
        assert result is False

    def test_update_title_only(self):
        """仅更新标题"""
        with patch('backend.db.mysql.MySQLManager') as MockDB:
            mock_db = MockDB.return_value
            mock_db.execute.return_value = 1
            result = self.update_node_info(1, title="新标题")
            assert result is True
            call_args = mock_db.execute.call_args
            assert "title = %s" in call_args[0][0]
            assert "新标题" in call_args[0][1]

    def test_update_all_fields(self):
        """同时更新标题、知识点和预计时长"""
        with patch('backend.db.mysql.MySQLManager') as MockDB:
            mock_db = MockDB.return_value
            mock_db.execute.return_value = 1
            result = self.update_node_info(
                1,
                title="新标题",
                knowledge_point="新知识点",
                estimated_minutes=60
            )
            assert result is True
            call_args = mock_db.execute.call_args
            sql = call_args[0][0]
            assert "title = %s" in sql
            assert "knowledge_point = %s" in sql
            assert "estimated_minutes = %s" in sql

    def test_update_estimated_minutes(self):
        """更新预计学习时长"""
        with patch('backend.db.mysql.MySQLManager') as MockDB:
            mock_db = MockDB.return_value
            mock_db.execute.return_value = 1
            result = self.update_node_info(1, estimated_minutes=45)
            assert result is True

    def test_update_nonexistent_node(self):
        """更新不存在的节点应返回False"""
        with patch('backend.db.mysql.MySQLManager') as MockDB:
            mock_db = MockDB.return_value
            mock_db.execute.return_value = 0
            result = self.update_node_info(99999, title="test")
            assert result is False


# ============================================================
# 测试3：资源收藏切换 toggle_resource_favorite
# ============================================================

class TestToggleResourceFavorite:
    """测试资源收藏切换功能"""

    @pytest.fixture(autouse=True)
    def setup(self):
        from backend.db.mysql import toggle_resource_favorite
        self.toggle = toggle_resource_favorite

    def test_add_favorite(self):
        """添加收藏（资源未收藏时）"""
        with patch('backend.db.mysql.MySQLManager') as MockDB:
            mock_db = MockDB.return_value
            mock_db.fetch_one.return_value = None  # 不存在收藏记录
            mock_db.execute.return_value = 1
            result = self.toggle("user1", 1)
            assert result["favorited"] is True

    def test_remove_favorite(self):
        """取消收藏（资源已收藏时）"""
        with patch('backend.db.mysql.MySQLManager') as MockDB:
            mock_db = MockDB.return_value
            mock_db.fetch_one.return_value = {"id": 1}  # 已存在收藏记录
            mock_db.execute.return_value = 1
            result = self.toggle("user1", 1)
            assert result["favorited"] is False

    def test_toggle_idempotent(self):
        """连续切换两次应回到初始状态"""
        with patch('backend.db.mysql.MySQLManager') as MockDB:
            mock_db = MockDB.return_value
            # 第一次：添加
            mock_db.fetch_one.return_value = None
            mock_db.execute.return_value = 1
            result1 = self.toggle("user1", 1)
            assert result1["favorited"] is True

            # 第二次：移除
            mock_db.fetch_one.return_value = {"id": 1}
            result2 = self.toggle("user1", 1)
            assert result2["favorited"] is False


# ============================================================
# 测试4：收藏状态检查 is_resource_favorited
# ============================================================

class TestIsResourceFavorited:
    """测试资源收藏状态检查"""

    @pytest.fixture(autouse=True)
    def setup(self):
        from backend.db.mysql import is_resource_favorited
        self.is_favorited = is_resource_favorited

    def test_favorited_resource(self):
        """已收藏资源应返回True"""
        with patch('backend.db.mysql.MySQLManager') as MockDB:
            mock_db = MockDB.return_value
            mock_db.fetch_one.return_value = {"id": 1}
            result = self.is_favorited("user1", 1)
            assert result is True

    def test_unfavorited_resource(self):
        """未收藏资源应返回False"""
        with patch('backend.db.mysql.MySQLManager') as MockDB:
            mock_db = MockDB.return_value
            mock_db.fetch_one.return_value = None
            result = self.is_favorited("user1", 1)
            assert result is False


# ============================================================
# 测试5：获取收藏资源列表 get_favorite_resources
# ============================================================

class TestGetFavoriteResources:
    """测试获取用户收藏资源列表"""

    @pytest.fixture(autouse=True)
    def setup(self):
        from backend.db.mysql import get_favorite_resources
        self.get_favorites = get_favorite_resources

    def test_returns_dict_with_resources_and_total(self):
        """返回值应包含resources和total字段"""
        with patch('backend.db.mysql.MySQLManager') as MockDB:
            mock_db = MockDB.return_value
            mock_db.fetch_one.return_value = {"total": 2}
            mock_db.fetch_all.return_value = [
                {"id": 1, "title": "资源1", "resource_type": "document"},
                {"id": 2, "title": "资源2", "resource_type": "quiz"}
            ]
            result = self.get_favorites("user1")
            assert "resources" in result
            assert "total" in result
            assert result["total"] == 2
            assert len(result["resources"]) == 2

    def test_empty_favorites(self):
        """无收藏时返回空列表"""
        with patch('backend.db.mysql.MySQLManager') as MockDB:
            mock_db = MockDB.return_value
            mock_db.fetch_one.return_value = {"total": 0}
            mock_db.fetch_all.return_value = []
            result = self.get_favorites("user1")
            assert result["total"] == 0
            assert result["resources"] == []

    def test_pagination_params(self):
        """分页参数应正确传递"""
        with patch('backend.db.mysql.MySQLManager') as MockDB:
            mock_db = MockDB.return_value
            mock_db.fetch_one.return_value = {"total": 10}
            mock_db.fetch_all.return_value = []
            self.get_favorites("user1", limit=5, offset=10)
            call_args = mock_db.fetch_all.call_args
            assert call_args[0][1] == ("user1", 5, 10)


# ============================================================
# 测试6：获取收藏ID列表 get_user_favorite_ids
# ============================================================

class TestGetUserFavoriteIds:
    """测试获取用户收藏ID列表"""

    @pytest.fixture(autouse=True)
    def setup(self):
        from backend.db.mysql import get_user_favorite_ids
        self.get_ids = get_user_favorite_ids

    def test_returns_id_list(self):
        """应返回资源ID列表"""
        with patch('backend.db.mysql.MySQLManager') as MockDB:
            mock_db = MockDB.return_value
            mock_db.fetch_all.return_value = [
                {"resource_id": 1},
                {"resource_id": 3},
                {"resource_id": 5}
            ]
            result = self.get_ids("user1")
            assert result == [1, 3, 5]

    def test_empty_list(self):
        """无收藏时返回空列表"""
        with patch('backend.db.mysql.MySQLManager') as MockDB:
            mock_db = MockDB.return_value
            mock_db.fetch_all.return_value = []
            result = self.get_ids("user1")
            assert result == []


# ============================================================
# 测试7：API端点验证 - 路径状态更新
# ============================================================

class TestPathStatusAPI:
    """测试路径状态更新API请求模型验证"""

    def test_path_status_request_model(self):
        """PathStatusRequest模型应正确解析"""
        from backend.api.agents import PathStatusRequest
        req = PathStatusRequest(path_id=1, status="paused")
        assert req.path_id == 1
        assert req.status == "paused"

    def test_node_info_request_model(self):
        """NodeInfoRequest模型应正确解析"""
        from backend.api.agents import NodeInfoRequest
        req = NodeInfoRequest(node_id=1, title="新标题", knowledge_point="新知识点", estimated_minutes=60)
        assert req.node_id == 1
        assert req.title == "新标题"
        assert req.knowledge_point == "新知识点"
        assert req.estimated_minutes == 60

    def test_node_info_request_optional_fields(self):
        """NodeInfoRequest可选字段应为None"""
        from backend.api.agents import NodeInfoRequest
        req = NodeInfoRequest(node_id=1)
        assert req.title is None
        assert req.knowledge_point is None
        assert req.estimated_minutes is None

    def test_favorite_toggle_request_model(self):
        """FavoriteToggleRequest模型应正确解析"""
        from backend.api.agents import FavoriteToggleRequest
        req = FavoriteToggleRequest(resource_id=42)
        assert req.resource_id == 42


# ============================================================
# 测试8：收藏表SQL建表语句验证
# ============================================================

class TestFavoriteTableSchema:
    """测试收藏表建表SQL"""

    def test_favorite_table_in_create_tables(self):
        """tb_resource_favorite应在CREATE_TABLES_SQL中"""
        from backend.db.mysql import CREATE_TABLES_SQL
        assert "tb_resource_favorite" in CREATE_TABLES_SQL

    def test_favorite_table_has_unique_constraint(self):
        """收藏表应有用户+资源唯一约束"""
        from backend.db.mysql import CREATE_TABLES_SQL
        sql = CREATE_TABLES_SQL["tb_resource_favorite"]
        assert "uk_user_resource" in sql
        assert "UNIQUE KEY" in sql

    def test_favorite_table_has_user_id_index(self):
        """收藏表应有user_id索引"""
        from backend.db.mysql import CREATE_TABLES_SQL
        sql = CREATE_TABLES_SQL["tb_resource_favorite"]
        assert "idx_user_id" in sql

    def test_favorite_table_columns(self):
        """收藏表应包含必要字段"""
        from backend.db.mysql import CREATE_TABLES_SQL
        sql = CREATE_TABLES_SQL["tb_resource_favorite"]
        assert "user_id" in sql
        assert "resource_id" in sql
        assert "create_time" in sql
