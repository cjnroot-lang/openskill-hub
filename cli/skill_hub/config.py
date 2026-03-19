"""客户端配置管理"""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import yaml


@dataclass
class ClientConfig:
    """客户端配置"""
    server_url: str = "http://localhost:16171"


class ClientConfigManager:
    """客户端配置管理器"""

    DEFAULT_CONFIG_DIR = Path.home() / ".openskill-hub"
    CONFIG_FILE_NAME = "client.yaml"

    def __init__(self, config_path: Optional[Path] = None):
        """
        初始化配置管理器

        Args:
            config_path: 配置文件路径，默认为 ~/.openskill-hub/client.yaml
        """
        self.config_path = config_path or self._get_default_config_path()
        self._config: Optional[ClientConfig] = None

    @property
    def config(self) -> ClientConfig:
        """获取配置对象"""
        if self._config is None:
            self._config = self._load_or_create_config()
        return self._config

    def set_server_url(self, url: str) -> None:
        """设置服务器地址"""
        self._config = ClientConfig(server_url=url)
        self._save_config(self._config)

    def _get_default_config_path(self) -> Path:
        """获取默认配置文件路径"""
        self.DEFAULT_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        return self.DEFAULT_CONFIG_DIR / self.CONFIG_FILE_NAME

    def _load_or_create_config(self) -> ClientConfig:
        """加载配置文件，不存在则创建默认配置"""
        if self.config_path.exists():
            return self._load_config()

        config = ClientConfig()
        self._save_config(config)
        return config

    def _load_config(self) -> ClientConfig:
        """从文件加载配置"""
        with open(self.config_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}

        server_data = data.get("server", {})
        return ClientConfig(
            server_url=server_data.get("url", "http://localhost:16171")
        )

    def _save_config(self, config: ClientConfig) -> None:
        """保存配置到文件"""
        data = {
            "server": {
                "url": config.server_url
            }
        }

        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, "w", encoding="utf-8") as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True)