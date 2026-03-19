"""versions 命令实现"""

import click

from ..client import ApiClient
from ..config import ClientConfigManager


@click.command()
@click.argument("name")
def versions(name: str) -> None:
    """查看 skill 的所有版本

    NAME: skill 名称
    """
    config_manager = ClientConfigManager()
    client = ApiClient(config_manager.config.server_url)

    try:
        result = client.get_versions(name)
        version_list = result.get("versions", [])
        latest = result.get("latestVersion", "")

        if not version_list:
            click.echo(f"Skill '{name}' 不存在或无版本信息")
            return

        click.echo(f"Skill: {name}")
        click.echo(f"最新版本: {latest}\n")
        click.echo("版本列表:")

        for v in version_list:
            marker = " (latest)" if v["version"] == latest else ""
            click.echo(f"  {v['version']}{marker}")
            click.echo(f"    创建时间: {v['createdAt']}")
            click.echo(f"    文件大小: {v['size']} bytes")

    except Exception as e:
        click.echo(f"获取版本失败: {e}", err=True)
        raise SystemExit(1)
    finally:
        client.close()