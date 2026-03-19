"""search 命令实现"""

import click

from ..client import ApiClient
from ..config import ClientConfigManager


@click.command()
@click.argument("keyword")
def search(keyword: str) -> None:
    """搜索 skill

    KEYWORD: 搜索关键词
    """
    config_manager = ClientConfigManager()
    client = ApiClient(config_manager.config.server_url)

    try:
        result = client.search_skills(keyword)
        skills = result.get("results", [])

        if not skills:
            click.echo(f"未找到匹配 '{keyword}' 的 skill")
            return

        click.echo(f"找到 {len(skills)} 个 skill:\n")

        for skill in skills:
            click.echo(f"  {skill['name']}")
            click.echo(f"    描述: {skill['description'][:50]}...")
            click.echo(f"    版本: {skill['latestVersion']}")
            click.echo()

    except Exception as e:
        click.echo(f"搜索失败: {e}", err=True)
        raise SystemExit(1)
    finally:
        client.close()