"""测试客户端配置"""

import pytest
from pathlib import Path
import tempfile

from skill_hub.config import ClientConfig, ClientConfigManager


class TestClientConfig:
    """ClientConfig 单元测试"""

    def test_default_values(self):
        """测试默认值"""
        config = ClientConfig()
        assert config.server_url == "http://localhost:16171"


class TestClientConfigManager:
    """ClientConfigManager 单元测试"""

    def test_config_property(self, tmp_path):
        """测试获取配置"""
        config_path = tmp_path / "client.yaml"
        manager = ClientConfigManager(config_path)

        config = manager.config

        assert config.server_url == "http://localhost:16171"

    def test_set_server_url(self, tmp_path):
        """测试设置服务器地址"""
        config_path = tmp_path / "client.yaml"
        manager = ClientConfigManager(config_path)

        manager.set_server_url("http://example.com:8080")

        assert manager.config.server_url == "http://example.com:8080"
        assert config_path.exists()

    def test_load_existing_config(self, tmp_path):
        """测试加载已有配置"""
        config_path = tmp_path / "client.yaml"
        config_path.write_text("server:\n  url: http://existing:9999\n")

        manager = ClientConfigManager(config_path)
        config = manager.config

        assert config.server_url == "http://existing:9999"