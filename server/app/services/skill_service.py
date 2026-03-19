"""Skill 业务服务"""

import json
import shutil
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Optional

from ..models.skill import SkillFrontmatter, SkillMetadata, SkillVersion
from ..utils.yaml_parser import YamlParser


class SkillStorage:
    """Skill 存储管理器，负责文件系统操作"""

    def __init__(self, storage_path: Path):
        self.storage_path = storage_path
        self.skills_path = storage_path / "skills"

    def ensure_storage_exists(self) -> None:
        """确保存储目录存在"""
        self.skills_path.mkdir(parents=True, exist_ok=True)

    def get_skill_dir(self, name: str) -> Path:
        """获取 skill 存储目录"""
        return self.skills_path / name

    def get_metadata_path(self, name: str) -> Path:
        """获取 skill 元数据文件路径"""
        return self.get_skill_dir(name) / "metadata.json"

    def get_zip_path(self, name: str, version: str) -> Path:
        """获取 skill zip 文件路径"""
        return self.get_skill_dir(name) / f"{name}-{version}.zip"

    def skill_exists(self, name: str) -> bool:
        """检查 skill 是否存在"""
        return self.get_skill_dir(name).exists()


class SkillService:
    """Skill 业务服务，处理 skill 的上传、下载、查询等操作"""

    def __init__(self, storage: SkillStorage):
        self.storage = storage
        self.storage.ensure_storage_exists()

    def upload_skill(self, zip_file_path: Path) -> dict:
        """
        上传 skill

        Args:
            zip_file_path: 上传的 zip 文件路径

        Returns:
            包含 skill 名称和版本的字典

        Raises:
            ValueError: zip 文件格式错误或缺少必需字段
        """
        # 解压并解析 skill
        with tempfile.TemporaryDirectory() as temp_dir:
            extracted_path = self._extract_zip(zip_file_path, Path(temp_dir))
            frontmatter = self._parse_skill_frontmatter(extracted_path)

            # 验证 skill 结构
            self._validate_skill(extracted_path, frontmatter)

            # 保存 skill
            self._save_skill_zip(zip_file_path, frontmatter)
            self._update_metadata(frontmatter, zip_file_path)

        return {"name": frontmatter.name, "version": frontmatter.version}

    def download_skill(self, name: str, version: Optional[str] = None) -> Optional[Path]:
        """
        下载 skill

        Args:
            name: skill 名称
            version: 版本号，为 None 时下载最新版本

        Returns:
            zip 文件路径，skill 不存在返回 None
        """
        metadata = self.get_metadata(name)
        if not metadata:
            return None

        target_version = version or metadata.latest_version
        zip_path = self.storage.get_zip_path(name, target_version)

        if not zip_path.exists():
            return None

        # 更新下载次数
        self._increment_downloads(name)
        return zip_path

    def list_skills(self) -> list[dict]:
        """列出所有 skill 的简要信息"""
        skills = []
        for skill_dir in self.storage.skills_path.iterdir():
            if skill_dir.is_dir():
                metadata = self.get_metadata(skill_dir.name)
                if metadata:
                    skills.append(self._to_summary_dict(metadata))

        return sorted(skills, key=lambda x: x["name"])

    def search_skills(self, keyword: str) -> list[dict]:
        """
        搜索 skill

        Args:
            keyword: 搜索关键词

        Returns:
            匹配的 skill 列表
        """
        keyword_lower = keyword.lower()
        results = []

        for skill in self.list_skills():
            if keyword_lower in skill["description"].lower():
                results.append(skill)

        return results

    def get_versions(self, name: str) -> Optional[list[dict]]:
        """获取 skill 的所有版本"""
        metadata = self.get_metadata(name)
        if not metadata:
            return None

        return [v.to_dict() for v in metadata.versions]

    def get_metadata(self, name: str) -> Optional[SkillMetadata]:
        """获取 skill 元数据"""
        metadata_path = self.storage.get_metadata_path(name)
        if not metadata_path.exists():
            return None

        with open(metadata_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        return SkillMetadata.from_dict(data)

    def _extract_zip(self, zip_path: Path, dest: Path) -> Path:
        """解压 zip 文件，返回 skill 目录路径"""
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(dest)

        # 获取解压后的根目录（假设只有一个顶级目录）
        extracted_dirs = [p for p in dest.iterdir() if p.is_dir()]
        if not extracted_dirs:
            raise ValueError("ZIP 文件中未找到 skill 目录")

        return extracted_dirs[0]

    def _parse_skill_frontmatter(self, skill_dir: Path) -> SkillFrontmatter:
        """解析 skill 目录中的 SKILL.md"""
        skill_md_path = skill_dir / "SKILL.md"
        frontmatter = YamlParser.parse_skill_md_file(skill_md_path)

        if not frontmatter:
            raise ValueError("SKILL.md 文件格式错误或缺少 frontmatter")

        if not frontmatter.name:
            raise ValueError("SKILL.md 缺少 name 字段")

        return frontmatter

    def _validate_skill(self, skill_dir: Path, frontmatter: SkillFrontmatter) -> None:
        """验证 skill 结构的合法性"""
        # 检查目录名与 skill name 是否一致
        if skill_dir.name != frontmatter.name:
            raise ValueError(
                f"目录名 '{skill_dir.name}' 与 skill name '{frontmatter.name}' 不一致"
            )

    def _save_skill_zip(self, source_zip: Path, frontmatter: SkillFrontmatter) -> None:
        """保存 skill zip 文件"""
        skill_dir = self.storage.get_skill_dir(frontmatter.name)
        skill_dir.mkdir(parents=True, exist_ok=True)

        dest_zip = self.storage.get_zip_path(
            frontmatter.name, frontmatter.version
        )
        shutil.copy2(source_zip, dest_zip)

    def _update_metadata(self, frontmatter: SkillFrontmatter, zip_path: Path) -> None:
        """更新 skill 元数据"""
        metadata_path = self.storage.get_metadata_path(frontmatter.name)
        now = datetime.now()

        # 加载或创建元数据
        if metadata_path.exists():
            metadata = self.get_metadata(frontmatter.name)
        else:
            metadata = SkillMetadata(
                name=frontmatter.name,
                description=frontmatter.description,
                latest_version=frontmatter.version,
                author=frontmatter.author,
                tags=frontmatter.tags,
                created_at=now,
                stats=self._load_stats(frontmatter.name)
            )

        # 更新元数据
        self._add_version_to_metadata(metadata, frontmatter, zip_path, now)
        metadata.description = frontmatter.description
        metadata.author = frontmatter.author
        metadata.tags = frontmatter.tags
        metadata.updated_at = now

        # 检查是否为最新版本
        self._update_latest_version(metadata, frontmatter.version)

        # 保存元数据
        self._save_metadata(metadata)

    def _add_version_to_metadata(
        self, metadata: SkillMetadata, frontmatter: SkillFrontmatter,
        zip_path: Path, now: datetime
    ) -> None:
        """添加新版本到元数据"""
        # 检查版本是否已存在
        existing_versions = {v.version for v in metadata.versions}
        if frontmatter.version not in existing_versions:
            metadata.versions.append(SkillVersion(
                version=frontmatter.version,
                created_at=now,
                size=zip_path.stat().st_size
            ))

    def _update_latest_version(self, metadata: SkillMetadata, new_version: str) -> None:
        """更新最新版本号（简单比较版本号字符串）"""
        if new_version > metadata.latest_version:
            metadata.latest_version = new_version

    def _save_metadata(self, metadata: SkillMetadata) -> None:
        """保存元数据到文件"""
        metadata_path = self.storage.get_metadata_path(metadata.name)
        with open(metadata_path, "w", encoding="utf-8") as f:
            json.dump(metadata.to_dict(), f, ensure_ascii=False, indent=2)

    def _load_stats(self, name: str) -> "SkillStats":
        """加载统计数据，保留已有的下载次数"""
        from ..models.skill import SkillStats

        existing_metadata = self.get_metadata(name)
        if existing_metadata:
            return existing_metadata.stats
        return SkillStats()

    def _increment_downloads(self, name: str) -> None:
        """增加下载次数"""
        metadata = self.get_metadata(name)
        if metadata:
            metadata.stats.downloads += 1
            self._save_metadata(metadata)

    def _to_summary_dict(self, metadata: SkillMetadata) -> dict:
        """将元数据转换为简要信息字典"""
        return {
            "name": metadata.name,
            "description": metadata.description,
            "author": metadata.author,
            "tags": metadata.tags,
            "latestVersion": metadata.latest_version
        }