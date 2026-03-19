"""测试 SkillService"""

import json
import tempfile
import zipfile
from pathlib import Path

import pytest

from app.services.skill_service import SkillService, SkillStorage


class TestSkillService:
    """SkillService 单元测试"""

    @pytest.fixture
    def temp_storage(self, tmp_path):
        """创建临时存储目录"""
        storage = SkillStorage(tmp_path)
        storage.ensure_storage_exists()
        return storage

    @pytest.fixture
    def skill_service(self, temp_storage):
        """创建 SkillService 实例"""
        return SkillService(temp_storage)

    @pytest.fixture
    def sample_skill_zip(self, tmp_path):
        """创建示例 skill zip 文件"""
        skill_dir = tmp_path / "test-skill"
        skill_dir.mkdir()

        # 创建 SKILL.md
        skill_md = skill_dir / "SKILL.md"
        skill_md.write_text("""---
name: test-skill
description: 测试 skill 描述
version: 1.0.0
author: test-author
tags: [test]
---

# Test Skill Content
""")

        # 创建 zip 文件
        zip_path = tmp_path / "test-skill-1.0.0.zip"
        with zipfile.ZipFile(zip_path, "w") as zf:
            for file_path in skill_dir.rglob("*"):
                if file_path.is_file():
                    arcname = file_path.relative_to(tmp_path)
                    zf.write(file_path, arcname)

        return zip_path

    def test_upload_skill_success(self, skill_service, sample_skill_zip):
        """测试上传 skill 成功"""
        result = skill_service.upload_skill(sample_skill_zip)

        assert result["name"] == "test-skill"
        assert result["version"] == "1.0.0"

        # 验证文件已保存
        metadata = skill_service.get_metadata("test-skill")
        assert metadata is not None
        assert metadata.name == "test-skill"
        assert metadata.latest_version == "1.0.0"

    def test_upload_skill_missing_skill_md(self, skill_service, tmp_path):
        """测试上传缺少 SKILL.md 的 skill"""
        # 创建没有 SKILL.md 的 zip
        skill_dir = tmp_path / "no-skill-md"
        skill_dir.mkdir()
        (skill_dir / "other.txt").write_text("content")

        zip_path = tmp_path / "no-skill-md.zip"
        with zipfile.ZipFile(zip_path, "w") as zf:
            zf.write(skill_dir / "other.txt", "no-skill-md/other.txt")

        with pytest.raises(ValueError, match="SKILL.md"):
            skill_service.upload_skill(zip_path)

    def test_upload_skill_name_mismatch(self, skill_service, tmp_path):
        """测试上传目录名与 name 不匹配的 skill"""
        skill_dir = tmp_path / "wrong-name"
        skill_dir.mkdir()

        (skill_dir / "SKILL.md").write_text("""---
name: different-name
description: 描述
---

# Content
""")

        zip_path = tmp_path / "wrong-name.zip"
        with zipfile.ZipFile(zip_path, "w") as zf:
            zf.write(skill_dir / "SKILL.md", "wrong-name/SKILL.md")

        with pytest.raises(ValueError, match="不一致"):
            skill_service.upload_skill(zip_path)

    def test_download_skill(self, skill_service, sample_skill_zip):
        """测试下载 skill"""
        # 先上传
        skill_service.upload_skill(sample_skill_zip)

        # 下载
        zip_path = skill_service.download_skill("test-skill")
        assert zip_path is not None
        assert zip_path.exists()

        # 验证下载次数增加
        metadata = skill_service.get_metadata("test-skill")
        assert metadata.stats.downloads == 1

    def test_download_skill_not_found(self, skill_service):
        """测试下载不存在的 skill"""
        result = skill_service.download_skill("not-exist")
        assert result is None

    def test_download_specific_version(self, skill_service, sample_skill_zip, tmp_path):
        """测试下载指定版本"""
        # 上传第一个版本
        skill_service.upload_skill(sample_skill_zip)

        # 创建并上传第二个版本
        skill_dir = tmp_path / "test-skill"
        (skill_dir / "SKILL.md").write_text("""---
name: test-skill
description: 测试 skill 描述 v2
version: 2.0.0
---

# Test Skill v2
""")
        zip_path_v2 = tmp_path / "test-skill-2.0.0.zip"
        with zipfile.ZipFile(zip_path_v2, "w") as zf:
            zf.write(skill_dir / "SKILL.md", "test-skill/SKILL.md")

        skill_service.upload_skill(zip_path_v2)

        # 下载指定版本
        result = skill_service.download_skill("test-skill", "1.0.0")
        assert result is not None
        assert "1.0.0" in str(result)

    def test_list_skills(self, skill_service, sample_skill_zip):
        """测试列出所有 skill"""
        # 上传一个 skill
        skill_service.upload_skill(sample_skill_zip)

        skills = skill_service.list_skills()

        assert len(skills) == 1
        assert skills[0]["name"] == "test-skill"
        assert skills[0]["latestVersion"] == "1.0.0"

    def test_list_skills_empty(self, skill_service):
        """测试空列表"""
        skills = skill_service.list_skills()
        assert skills == []

    def test_search_skills(self, skill_service, sample_skill_zip):
        """测试搜索 skill"""
        skill_service.upload_skill(sample_skill_zip)

        results = skill_service.search_skills("测试")
        assert len(results) == 1
        assert results[0]["name"] == "test-skill"

    def test_search_skills_no_match(self, skill_service, sample_skill_zip):
        """测试搜索无匹配"""
        skill_service.upload_skill(sample_skill_zip)

        results = skill_service.search_skills("不存在的关键词")
        assert results == []

    def test_get_versions(self, skill_service, sample_skill_zip):
        """测试获取版本列表"""
        skill_service.upload_skill(sample_skill_zip)

        versions = skill_service.get_versions("test-skill")
        assert versions is not None
        assert len(versions) == 1
        assert versions[0]["version"] == "1.0.0"

    def test_get_versions_not_found(self, skill_service):
        """测试获取不存在 skill 的版本"""
        versions = skill_service.get_versions("not-exist")
        assert versions is None


class TestSkillStorage:
    """SkillStorage 单元测试"""

    def test_ensure_storage_exists(self, tmp_path):
        """测试存储目录创建"""
        storage = SkillStorage(tmp_path)
        storage.ensure_storage_exists()

        assert storage.skills_path.exists()

    def test_get_skill_dir(self, tmp_path):
        """测试获取 skill 目录"""
        storage = SkillStorage(tmp_path)

        result = storage.get_skill_dir("my-skill")

        assert result == tmp_path / "skills" / "my-skill"

    def test_get_zip_path(self, tmp_path):
        """测试获取 zip 路径"""
        storage = SkillStorage(tmp_path)

        result = storage.get_zip_path("my-skill", "1.0.0")

        assert result == tmp_path / "skills" / "my-skill" / "my-skill-1.0.0.zip"

    def test_skill_exists_true(self, tmp_path):
        """测试 skill 存在"""
        storage = SkillStorage(tmp_path)
        storage.ensure_storage_exists()

        # 创建 skill 目录
        skill_dir = storage.get_skill_dir("existing-skill")
        skill_dir.mkdir(parents=True)

        assert storage.skill_exists("existing-skill") is True

    def test_skill_exists_false(self, tmp_path):
        """测试 skill 不存在"""
        storage = SkillStorage(tmp_path)

        assert storage.skill_exists("not-exist") is False