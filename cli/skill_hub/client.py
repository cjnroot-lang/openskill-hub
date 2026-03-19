"""API 客户端"""

from pathlib import Path
from typing import Optional

import httpx


class ApiClient:
    """OpenSkill Hub API 客户端"""

    def __init__(self, base_url: str):
        """
        初始化 API 客户端

        Args:
            base_url: 服务端地址，如 http://localhost:16171
        """
        self.base_url = base_url.rstrip("/")
        self._client = httpx.Client(timeout=30.0)

    def close(self) -> None:
        """关闭客户端连接"""
        self._client.close()

    def list_skills(self) -> dict:
        """获取所有 skill 列表"""
        response = self._client.get(f"{self.base_url}/api/skills")
        response.raise_for_status()
        return response.json()

    def upload_skill(self, zip_path: Path) -> dict:
        """
        上传 skill

        Args:
            zip_path: zip 文件路径

        Returns:
            服务端响应
        """
        with open(zip_path, "rb") as f:
            files = {"file": (zip_path.name, f, "application/zip")}
            response = self._client.post(
                f"{self.base_url}/api/skills",
                files=files
            )

        response.raise_for_status()
        return response.json()

    def download_skill(
        self, name: str, output_dir: Path, version: Optional[str] = None
    ) -> Path:
        """
        下载 skill

        Args:
            name: skill 名称
            output_dir: 输出目录
            version: 版本号，为 None 时下载最新版本

        Returns:
            下载的 zip 文件路径
        """
        url = f"{self.base_url}/api/skills/{name}/download"
        if version:
            url = f"{url}?version={version}"

        response = self._client.get(url)
        response.raise_for_status()

        # 确定输出文件名
        version_str = version or "latest"
        output_path = output_dir / f"{name}-{version_str}.zip"

        output_dir.mkdir(parents=True, exist_ok=True)
        with open(output_path, "wb") as f:
            f.write(response.content)

        return output_path

    def search_skills(self, keyword: str) -> dict:
        """
        搜索 skill

        Args:
            keyword: 搜索关键词

        Returns:
            搜索结果
        """
        response = self._client.get(
            f"{self.base_url}/api/skills/search",
            params={"q": keyword}
        )
        response.raise_for_status()
        return response.json()

    def get_versions(self, name: str) -> dict:
        """
        获取 skill 版本列表

        Args:
            name: skill 名称

        Returns:
            版本信息
        """
        response = self._client.get(
            f"{self.base_url}/api/skills/{name}/versions"
        )
        response.raise_for_status()
        return response.json()

    def health_check(self) -> bool:
        """检查服务端是否可用"""
        try:
            response = self._client.get(f"{self.base_url}/health")
            return response.status_code == 200
        except httpx.RequestError:
            return False