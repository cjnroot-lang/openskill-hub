"""push 命令实现"""

import tempfile
import zipfile
from pathlib import Path

import click
import yaml

from ..client import ApiClient
from ..config import ClientConfigManager


@click.command()
@click.argument("path", type=click.Path(exists=True))
@click.option("--version", "-v", help="指定版本号（覆盖 SKILL.md 中的版本）")
def push(path: str, version: str) -> None:
    """上传 skill 到服务端

    PATH: skill 目录路径，使用 . 表示当前目录
    """
    skill_dir = Path(path).resolve()

    # 检查 SKILL.md 是否存在
    skill_md_path = skill_dir / "SKILL.md"
    if not skill_md_path.exists():
        click.echo(f"错误: 目录 {skill_dir} 中未找到 SKILL.md 文件", err=True)
        raise SystemExit(1)

    # 解析 SKILL.md 获取 skill 名称
    skill_info = _parse_skill_md(skill_md_path)
    skill_name = skill_info.get("name", skill_dir.name)
    skill_version = version or skill_info.get("version", "1.0.0")

    # 打包
    with tempfile.NamedTemporaryFile(suffix=".zip", delete=False) as tmp:
        zip_path = Path(tmp.name)

    _create_skill_zip(skill_dir, zip_path, skill_name)

    # 上传
    config_manager = ClientConfigManager()
    client = ApiClient(config_manager.config.server_url)

    try:
        click.echo(f"正在上传 {skill_name}-{skill_version}...")
        result = client.upload_skill(zip_path)
        click.echo(f"上传成功: {result.get('skill', {}).get('name', skill_name)}")
    except Exception as e:
        click.echo(f"上传失败: {e}", err=True)
        raise SystemExit(1)
    finally:
        zip_path.unlink(missing_ok=True)
        client.close()


def _parse_skill_md(file_path: Path) -> dict:
    """解析 SKILL.md 文件，提取 frontmatter"""
    content = file_path.read_text(encoding="utf-8")

    if not content.startswith("---"):
        return {}

    parts = content.split("---", 2)
    if len(parts) < 3:
        return {}

    try:
        return yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError:
        return {}


def _create_skill_zip(source_dir: Path, output_path: Path, skill_name: str) -> None:
    """创建 skill zip 包"""
    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for file_path in source_dir.rglob("*"):
            if file_path.is_file():
                # 使用 skill_name 作为根目录名
                arcname = f"{skill_name}/{file_path.relative_to(source_dir)}"
                zf.write(file_path, arcname)