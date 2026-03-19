"""Skill Hub CLI 入口"""

import click

from .commands import config, list_skills, pull, push, search, versions


@click.group()
@click.version_option(version="1.0.0", prog_name="skill-hub")
def cli() -> None:
    """OpenSkill Hub CLI - 轻量级 Skill 管理工具"""
    pass


# 注册命令
cli.add_command(config)
cli.add_command(push)
cli.add_command(pull)
cli.add_command(search)
cli.add_command(list_skills)
cli.add_command(versions)


if __name__ == "__main__":
    cli()