"""list 命令实现"""

import click

from ..client import ApiClient
from ..config import ClientConfigManager


@click.command("list")
@click.option("--json", "json_output", is_flag=True, help="JSON 格式输出")
def list_skills(json_output: bool) -> None:
    """列出所有 skill"""
    config_manager = ClientConfigManager()
    client = ApiClient(config_manager.config.server_url)

    try:
        result = client.list_skills()
        skills = result.get("skills", [])

        if not skills:
            click.echo("暂无 skill")
            return

        if json_output:
            import json
            click.echo(json.dumps(skills, ensure_ascii=False, indent=2))
            return

        click.echo(f"共 {len(skills)} 个 skill:\n")

        for skill in skills:
            click.echo(f"  {skill['name']}")
            click.echo(f"    描述: {skill['description'][:50]}...")
            click.echo(f"    版本: {skill['latestVersion']}")
            click.echo()

    except Exception as e:
        click.echo(f"获取列表失败: {e}", err=True)
        raise SystemExit(1)
    finally:
        client.close()