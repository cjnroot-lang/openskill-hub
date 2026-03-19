"""CLI 安装配置"""

from setuptools import find_packages, setup

setup(
    name="skill-hub",
    version="1.0.0",
    description="OpenSkill Hub CLI - 轻量级 Skill 管理工具",
    author="OpenSkill Hub",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "click>=8.1.0",
        "httpx>=0.26.0",
        "pyyaml>=6.0",
    ],
    entry_points={
        "console_scripts": [
            "skill-hub=skill_hub.cli:cli",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
)