"""Skill API 路由"""

import tempfile
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse

from ..services.skill_service import SkillService, SkillStorage

router = APIRouter(prefix="/api/skills", tags=["skills"])

# 全局服务实例（将在 main.py 中初始化）
skill_service: Optional[SkillService] = None


def get_skill_service() -> SkillService:
    """获取 Skill 服务实例"""
    global skill_service
    if skill_service is None:
        raise RuntimeError("Skill service not initialized")
    return skill_service


@router.get("")
async def list_skills():
    """列出所有 skill"""
    service = get_skill_service()
    skills = service.list_skills()
    return {"skills": skills, "total": len(skills)}


@router.post("")
async def upload_skill(file: UploadFile = File(...)):
    """
    上传 skill

    接收 zip 格式的 skill 压缩包，解压并保存到存储目录
    """
    # 验证文件类型
    if not file.filename or not file.filename.endswith(".zip"):
        raise HTTPException(status_code=400, detail="只支持 ZIP 格式文件")

    # 保存上传文件到临时目录
    with tempfile.NamedTemporaryFile(delete=False, suffix=".zip") as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = Path(tmp.name)

    try:
        service = get_skill_service()
        result = service.upload_skill(tmp_path)
        return {"success": True, "skill": result, "message": "Skill 上传成功"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        tmp_path.unlink(missing_ok=True)


@router.get("/{name}/download")
async def download_skill(
    name: str,
    version: Optional[str] = Query(None, description="版本号，不指定则下载最新版本")
):
    """下载 skill"""
    service = get_skill_service()
    zip_path = service.download_skill(name, version)

    if not zip_path:
        raise HTTPException(status_code=404, detail=f"Skill '{name}' 或指定版本不存在")

    filename = f"{name}-{version or 'latest'}.zip"
    return FileResponse(
        path=zip_path,
        media_type="application/zip",
        filename=filename
    )


@router.get("/{name}/versions")
async def get_versions(name: str):
    """获取 skill 的所有版本"""
    service = get_skill_service()
    versions = service.get_versions(name)

    if versions is None:
        raise HTTPException(status_code=404, detail=f"Skill '{name}' 不存在")

    metadata = service.get_metadata(name)
    return {
        "name": name,
        "versions": versions,
        "latestVersion": metadata.latest_version if metadata else None
    }


@router.get("/search")
async def search_skills(q: str = Query(..., description="搜索关键词")):
    """搜索 skill（基于 description 全文检索）"""
    service = get_skill_service()
    results = service.search_skills(q)
    return {"query": q, "results": results, "total": len(results)}