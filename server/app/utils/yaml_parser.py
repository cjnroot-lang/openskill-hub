"""YAML 解析工具"""

import re
from pathlib import Path
from typing import Optional

import yaml

from ..models.skill import SkillFrontmatter


class YamlParser:
    """YAML frontmatter 解析器，用于解析 SKILL.md 文件"""

    # frontmatter 正则模式：匹配 --- 包裹的 YAML 块
    FRONTMATTER_PATTERN = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)

    @classmethod
    def parse_skill_md(cls, content: str) -> Optional[SkillFrontmatter]:
        """
        解析 SKILL.md 文件内容

        Args:
            content: SKILL.md 文件的完整内容

        Returns:
            SkillFrontmatter 对象，解析失败返回 None
        """
        frontmatter_dict = cls._extract_frontmatter(content)
        if not frontmatter_dict:
            return None

        return cls._build_frontmatter(frontmatter_dict)

    @classmethod
    def parse_skill_md_file(cls, file_path: Path) -> Optional[SkillFrontmatter]:
        """
        解析 SKILL.md 文件

        Args:
            file_path: SKILL.md 文件路径

        Returns:
            SkillFrontmatter 对象，文件不存在或解析失败返回 None
        """
        if not file_path.exists():
            return None

        content = file_path.read_text(encoding="utf-8")
        return cls.parse_skill_md(content)

    @classmethod
    def _extract_frontmatter(cls, content: str) -> Optional[dict]:
        """提取并解析 YAML frontmatter"""
        match = cls.FRONTMATTER_PATTERN.match(content)
        if not match:
            return None

        try:
            return yaml.safe_load(match.group(1))
        except yaml.YAMLError:
            return None

    @classmethod
    def _build_frontmatter(cls, data: dict) -> SkillFrontmatter:
        """构建 SkillFrontmatter 对象"""
        return SkillFrontmatter(
            name=data.get("name", ""),
            description=cls._normalize_description(data.get("description", "")),
            version=data.get("version", "1.0.0"),
            author=data.get("author"),
            tags=data.get("tags", [])
        )

    @staticmethod
    def _normalize_description(desc) -> str:
        """规范化 description 字段，确保返回字符串"""
        if isinstance(desc, str):
            return desc
        if isinstance(desc, dict):
            # 处理 YAML 多行字符串
            return desc.get("text", str(desc))
        return str(desc)