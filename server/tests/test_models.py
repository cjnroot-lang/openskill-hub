"""测试 Skill 数据模型"""

import pytest
from datetime import datetime

from app.models.skill import SkillMetadata, SkillStats, SkillVersion


class TestSkillVersion:
    """SkillVersion 单元测试"""

    def test_to_dict(self):
        """测试转换为字典"""
        version = SkillVersion(
            version="1.0.0",
            created_at=datetime(2025, 3, 19, 10, 0, 0),
            size=1024
        )
        result = version.to_dict()

        assert result["version"] == "1.0.0"
        assert "2025-03-19" in result["createdAt"]
        assert result["size"] == 1024

    def test_from_dict(self):
        """测试从字典创建"""
        data = {
            "version": "1.0.0",
            "createdAt": "2025-03-19T10:00:00",
            "size": 1024
        }
        version = SkillVersion.from_dict(data)

        assert version.version == "1.0.0"
        assert version.size == 1024


class TestSkillStats:
    """SkillStats 单元测试"""

    def test_default_values(self):
        """测试默认值"""
        stats = SkillStats()
        assert stats.downloads == 0

    def test_to_dict(self):
        """测试转换为字典"""
        stats = SkillStats(downloads=100)
        result = stats.to_dict()

        assert result["downloads"] == 100

    def test_from_dict(self):
        """测试从字典创建"""
        stats = SkillStats.from_dict({"downloads": 50})
        assert stats.downloads == 50

    def test_from_dict_missing_field(self):
        """测试从字典创建时缺少字段"""
        stats = SkillStats.from_dict({})
        assert stats.downloads == 0


class TestSkillMetadata:
    """SkillMetadata 单元测试"""

    def test_to_dict(self):
        """测试转换为字典"""
        metadata = SkillMetadata(
            name="test-skill",
            description="测试 skill",
            latest_version="1.0.0",
            author="test-author",
            tags=["test"],
            created_at=datetime(2025, 3, 19, 10, 0, 0),
            updated_at=datetime(2025, 3, 19, 11, 0, 0)
        )
        result = metadata.to_dict()

        assert result["name"] == "test-skill"
        assert result["description"] == "测试 skill"
        assert result["latestVersion"] == "1.0.0"
        assert result["author"] == "test-author"
        assert result["tags"] == ["test"]

    def test_from_dict(self):
        """测试从字典创建"""
        data = {
            "name": "test-skill",
            "description": "测试描述",
            "latestVersion": "2.0.0",
            "versions": [
                {"version": "1.0.0", "createdAt": "2025-03-19T10:00:00", "size": 1024}
            ],
            "stats": {"downloads": 10},
            "author": "test",
            "tags": ["a", "b"],
            "createdAt": "2025-03-19T10:00:00",
            "updatedAt": "2025-03-19T11:00:00"
        }
        metadata = SkillMetadata.from_dict(data)

        assert metadata.name == "test-skill"
        assert metadata.latest_version == "2.0.0"
        assert len(metadata.versions) == 1
        assert metadata.stats.downloads == 10