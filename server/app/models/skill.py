"""Skill 数据模型定义"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class SkillVersion:
    """Skill 版本信息"""
    version: str
    created_at: datetime
    size: int

    def to_dict(self) -> dict:
        """转换为字典格式"""
        return {
            "version": self.version,
            "createdAt": self.created_at.isoformat(),
            "size": self.size
        }

    @classmethod
    def from_dict(cls, data: dict) -> "SkillVersion":
        """从字典创建实例"""
        return cls(
            version=data["version"],
            created_at=datetime.fromisoformat(data["createdAt"]),
            size=data["size"]
        )


@dataclass
class SkillStats:
    """Skill 统计信息"""
    downloads: int = 0

    def to_dict(self) -> dict:
        """转换为字典格式"""
        return {"downloads": self.downloads}

    @classmethod
    def from_dict(cls, data: dict) -> "SkillStats":
        """从字典创建实例"""
        return cls(downloads=data.get("downloads", 0))


@dataclass
class SkillMetadata:
    """Skill 元数据"""
    name: str
    description: str
    latest_version: str
    versions: list[SkillVersion] = field(default_factory=list)
    stats: SkillStats = field(default_factory=SkillStats)
    author: Optional[str] = None
    tags: list[str] = field(default_factory=list)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def to_dict(self) -> dict:
        """转换为字典格式，用于存储到 metadata.json"""
        return {
            "name": self.name,
            "description": self.description,
            "author": self.author,
            "tags": self.tags,
            "latestVersion": self.latest_version,
            "versions": [v.to_dict() for v in self.versions],
            "stats": self.stats.to_dict(),
            "createdAt": self.created_at.isoformat() if self.created_at else None,
            "updatedAt": self.updated_at.isoformat() if self.updated_at else None
        }

    @classmethod
    def from_dict(cls, data: dict) -> "SkillMetadata":
        """从字典创建实例"""
        return cls(
            name=data["name"],
            description=data["description"],
            latest_version=data["latestVersion"],
            versions=[SkillVersion.from_dict(v) for v in data.get("versions", [])],
            stats=SkillStats.from_dict(data.get("stats", {})),
            author=data.get("author"),
            tags=data.get("tags", []),
            created_at=datetime.fromisoformat(data["createdAt"]) if data.get("createdAt") else None,
            updated_at=datetime.fromisoformat(data["updatedAt"]) if data.get("updatedAt") else None
        )


@dataclass
class SkillFrontmatter:
    """SKILL.md 文件的 YAML frontmatter"""
    name: str
    description: str
    version: str = "1.0.0"
    author: Optional[str] = None
    tags: list[str] = field(default_factory=list)