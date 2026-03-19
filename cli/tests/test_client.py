"""测试 API 客户端"""

import pytest
from pathlib import Path
from unittest.mock import Mock, patch
import httpx

from skill_hub.client import ApiClient


class TestApiClient:
    """ApiClient 单元测试"""

    @pytest.fixture
    def client(self):
        """创建测试用客户端"""
        return ApiClient("http://localhost:16171")

    def test_init(self, client):
        """测试初始化"""
        assert client.base_url == "http://localhost:16171"

    def test_list_skills_success(self, client):
        """测试列出 skills 成功"""
        with patch.object(client._client, "get") as mock_get:
            mock_get.return_value = Mock(
                status_code=200,
                json=lambda: {"skills": [{"name": "test"}], "total": 1}
            )

            result = client.list_skills()

            assert result["total"] == 1
            mock_get.assert_called_with("http://localhost:16171/api/skills")

    def test_search_skills(self, client):
        """测试搜索 skills"""
        with patch.object(client._client, "get") as mock_get:
            mock_get.return_value = Mock(
                status_code=200,
                json=lambda: {"results": [{"name": "git-skill"}], "total": 1}
            )

            result = client.search_skills("git")

            assert result["total"] == 1
            mock_get.assert_called()

    def test_get_versions(self, client):
        """测试获取版本列表"""
        with patch.object(client._client, "get") as mock_get:
            mock_get.return_value = Mock(
                status_code=200,
                json=lambda: {
                    "name": "test-skill",
                    "versions": [{"version": "1.0.0"}],
                    "latestVersion": "1.0.0"
                }
            )

            result = client.get_versions("test-skill")

            assert result["name"] == "test-skill"
            assert len(result["versions"]) == 1

    def test_health_check_success(self, client):
        """测试健康检查成功"""
        with patch.object(client._client, "get") as mock_get:
            mock_get.return_value = Mock(status_code=200)

            result = client.health_check()

            assert result is True

    def test_health_check_failure(self, client):
        """测试健康检查失败"""
        with patch.object(client._client, "get") as mock_get:
            mock_get.side_effect = httpx.RequestError("Connection error")

            result = client.health_check()

            assert result is False

    def test_close(self, client):
        """测试关闭连接"""
        with patch.object(client._client, "close") as mock_close:
            client.close()
            mock_close.assert_called_once()