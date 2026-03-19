"""FastAPI 应用入口"""

import sys
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from app import routers
from app.config import ConfigManager
from app.services.skill_service import SkillService, SkillStorage


def create_app() -> FastAPI:
    """创建并配置 FastAPI 应用"""
    app = FastAPI(
        title="OpenSkill Hub",
        description="轻量级 Skill 管理平台 API",
        version="1.0.0"
    )

    # 配置 CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 初始化服务
    init_skill_service()

    # 注册路由
    app.include_router(routers.skills.router)

    return app


def init_skill_service() -> None:
    """初始化 Skill 服务"""
    config_manager = ConfigManager()
    config = config_manager.config

    storage = SkillStorage(config.storage_path_expanded)
    service = SkillService(storage)

    # 直接设置模块级别的变量
    routers.skills.skill_service = service


# 创建应用实例
app = create_app()


@app.get("/")
async def root():
    """根路径"""
    return {
        "name": "OpenSkill Hub",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


def main():
    """启动服务器"""
    config_manager = ConfigManager()
    config = config_manager.config

    uvicorn.run(
        "app.main:app",
        host=config.host,
        port=config.port,
        reload=False
    )


if __name__ == "__main__":
    main()