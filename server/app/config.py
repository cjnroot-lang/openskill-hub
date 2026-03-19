"""服务端配置管理"""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import yaml


@dataclass
class ServerConfig:
    """服务端配置"""
    host: str = "0.0.0.0"
    port: int = 16171
    storage_path: str = "~/.openskill-hub/data"

    @property
    def storage_path_expanded(self) -> Path:
        """获取展开后的存储路径"""
        return Path(self.storage_path).expanduser()


class ConfigManager:
    """配置管理器，负责加载和管理服务端配置"""

    DEFAULT_CONFIG_DIR = Path.home() / ".openskill-hub"
    CONFIG_FILE_NAME = "server.yaml"

    def __init__(self, config_path: Optional[Path] = None):
        """
        初始化配置管理器

        Args:
            config_path: 配置文件路径，默认为 ~/.openskill-hub/server.yaml
        """
        self.config_path = config_path or self._get_default_config_path()
        self._config: Optional[ServerConfig] = None

    @property
    def config(self) -> ServerConfig:
        """获取配置对象"""
        if self._config is None:
            self._config = self._load_or_create_config()
        return self._config

    def _get_default_config_path(self) -> Path:
        """获取默认配置文件路径"""
        self.DEFAULT_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        return self.DEFAULT_CONFIG_DIR / self.CONFIG_FILE_NAME

    def _load_or_create_config(self) -> ServerConfig:
        """加载配置文件，不存在则创建默认配置"""
        if self.config_path.exists():
            return self._load_config()

        config = ServerConfig()
        self._save_config(config)
        return config

    def _load_config(self) -> ServerConfig:
        """从文件加载配置"""
        with open(self.config_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}

        server_data = data.get("server", {})
        storage_data = data.get("storage", {})

        return ServerConfig(
            host=server_data.get("host", "0.0.0.0"),
            port=server_data.get("port", 16171),
            storage_path=storage_data.get("path", "~/.openskill-hub/data")
        )

    def _save_config(self, config: ServerConfig) -> None:
        """保存配置到文件"""
        data = {
            "server": {
                "host": config.host,
                "port": config.port
            },
            "storage": {
                "path": config.storage_path
            }
        }

        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, "w", encoding="utf-8") as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True)