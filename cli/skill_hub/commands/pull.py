"""pull 命令实现"""

import zipfile
from pathlib import Path

import click

from ..client import ApiClient
from ..config import ClientConfigManager


@click.command()
@click.argument("name")
@click.option("--version", "-v", help="指定版本号")
@click.option("--output", "-o", "output_dir", help="输出目录，默认为当前目录")
def pull(name: str, version: str, output_dir: str) -> None:
    """下载 skill 到本地

    NAME: skill 名称
    """
    # 确定输出目录
    dest_dir = Path(output_dir) if output_dir else Path.cwd()
    dest_dir.mkdir(parents=True, exist_ok=True)

    # 下载
    config_manager = ClientConfigManager()
    client = ApiClient(config_manager.config.server_url)

    try:
        version_str = version or "latest"
        click.echo(f"正在下载 {name} ({version_str})...")

        zip_path = client.download_skill(name, dest_dir, version)

        # 解压
        target_dir = dest_dir / name
        _extract_skill_zip(zip_path, target_dir)
        zip_path.unlink()

        click.echo(f"已下载到: {target_dir}")
    except Exception as e:
        click.echo(f"下载失败: {e}", err=True)
        raise SystemExit(1)
    finally:
        client.close()


def _extract_skill_zip(zip_path: Path, dest_dir: Path) -> None:
    """解压 skill zip 包"""
    with zipfile.ZipFile(zip_path, "r") as zf:
        # 提取所有文件
        for member in zf.namelist():
            # 移除顶级目录名，直接提取到目标目录
            parts = member.split("/", 1)
            if len(parts) > 1:
                target_path = dest_dir / parts[1]

                # 创建父目录
                target_path.parent.mkdir(parents=True, exist_ok=True)

                # 写入文件
                with zf.open(member) as src, open(target_path, "wb") as dst:
                    dst.write(src.read())