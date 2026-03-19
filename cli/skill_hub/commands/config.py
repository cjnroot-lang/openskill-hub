"""config 命令实现"""

import click

from ..config import ClientConfigManager


@click.command()
@click.option("--server", "-s", help="设置服务端地址")
@click.option("--show", is_flag=True, help="显示当前配置")
def config(server: str, show: bool) -> None:
    """配置服务端地址"""
    manager = ClientConfigManager()

    if show:
        current_config = manager.config
        click.echo(f"服务端地址: {current_config.server_url}")
        return

    if server:
        manager.set_server_url(server)
        click.echo(f"已设置服务端地址: {server}")
        return

    # 无参数时显示帮助
    click.echo("用法: skill-hub config [OPTIONS]")
    click.echo("")
    click.echo("选项:")
    click.echo("  --server, -s TEXT  设置服务端地址")
    click.echo("  --show             显示当前配置")