# OpenSkill Hub 技术设计文档

## 一、项目概述

### 1.1 背景

OpenSkill Hub 是一个轻量级的 Skill 管理平台，采用 C/S 架构，支持 Skill 的上传、下载、检索等核心功能。

### 1.2 目标

- 提供统一的 Skill 存储和管理能力
- 支持版本管理
- 提供全文检索能力
- 简单易用的 CLI 工具

### 1.3 技术栈

| 组件 | 技术选型 | 版本 |
|------|----------|------|
| Server 框架 | FastAPI | 0.109+ |
| Server 部署 | uvicorn | 0.27+ |
| CLI 框架 | Click | 8.1+ |
| HTTP 客户端 | httpx | 0.26+ |
| 配置解析 | PyYAML | 6.0+ |
| Python 版本 | Python | 3.10+ |

---

## 二、系统架构

### 2.1 整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                        Client (CLI)                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │   push      │  │   pull      │  │   search    │  ...    │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ REST API (HTTP)
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                       Server (FastAPI)                      │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  /api/skills│  │  /search    │  │  /versions  │  ...    │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    File System Storage                      │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  ~/.openskill-hub/data/skills/{skill-name}/         │   │
│  │    ├── {skill-name}-{version}.zip                   │   │
│  │    └── metadata.json                                │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 目录结构

#### 服务端目录

```
~/.openskill-hub/
├── server.yaml                        # 服务端配置
├── client.yaml                        # 客户端配置
│
└── data/                              # 数据目录
    └── skills/
        └── {skill-name}/
            ├── {skill-name}-{version}.zip
            └── metadata.json
```

#### Skill ZIP 包结构

```
{kiven-git}-{1.0.0}.zip
└── kiven-git/                         # 根目录 = skill 名称
    ├── SKILL.md                       # 必需
    └── references/                    # 可选
        ├── branch.md
        └── commit.md
```

---

## 三、数据模型

### 3.1 SKILL.md 格式

```yaml
---
name: skill-name
description: |
  Skill 描述信息。
  当用户说 "xxx" 时触发此 skill。
version: 1.0.0                         # 可选，上传时可指定
author: author-name                    # 可选
tags: [tag1, tag2]                     # 可选
---

# Skill 指令内容
...
```

### 3.2 metadata.json 结构

```json
{
  "name": "kiven-git",
  "description": "Skill 描述信息...",
  "author": "kiven",
  "tags": ["git", "workflow", "commit"],
  "latestVersion": "1.1.0",
  "versions": [
    {
      "version": "1.1.0",
      "createdAt": "2025-03-19T15:00:00Z",
      "size": 4096
    },
    {
      "version": "1.0.0",
      "createdAt": "2025-03-18T10:00:00Z",
      "size": 3584
    }
  ],
  "stats": {
    "downloads": 156
  },
  "createdAt": "2025-03-18T10:00:00Z",
  "updatedAt": "2025-03-19T15:00:00Z"
}
```

### 3.3 配置文件格式

#### server.yaml

```yaml
server:
  host: "0.0.0.0"
  port: 16171

storage:
  path: "~/.openskill-hub/data"
```

#### client.yaml

```yaml
server:
  url: "http://localhost:16171"
```

---

## 四、API 设计

### 4.1 API 列表

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/skills` | 列出所有 skill |
| POST | `/api/skills` | 上传 skill |
| GET | `/api/skills/{name}/download` | 下载最新版本 |
| GET | `/api/skills/{name}/download?version={version}` | 下载指定版本 |
| GET | `/api/skills/{name}/versions` | 获取版本列表 |
| GET | `/api/skills/search?q={keyword}` | 全文搜索 |

### 4.2 API 详细设计

#### 4.2.1 列出所有 Skill

**请求**
```
GET /api/skills
```

**响应**
```json
{
  "skills": [
    {
      "name": "kiven-git",
      "description": "个人 Git 工作流规范...",
      "author": "kiven",
      "tags": ["git", "workflow"],
      "latestVersion": "1.1.0"
    },
    {
      "name": "tech-doc-creator",
      "description": "创建技术设计文档...",
      "author": "kiven",
      "tags": ["doc", "design"],
      "latestVersion": "1.0.0"
    }
  ],
  "total": 2
}
```

#### 4.2.2 上传 Skill

**请求**
```
POST /api/skills
Content-Type: multipart/form-data

file: {skill-name}-{version}.zip
```

**处理流程**
1. 解压 zip 包，校验目录结构
2. 读取 SKILL.md，提取 frontmatter 元数据
3. 校验：name 与目录名一致、version 格式正确（semver）
4. 保存 zip 到 `skills/{name}/{name}-{version}.zip`
5. 更新 `metadata.json`
6. 返回成功响应

**响应**
```json
{
  "success": true,
  "skill": {
    "name": "kiven-git",
    "version": "1.0.0",
    "message": "Skill uploaded successfully"
  }
}
```

**错误响应**
```json
{
  "success": false,
  "error": "SKILL.md not found in zip package"
}
```

#### 4.2.3 下载 Skill

**请求**
```
GET /api/skills/{name}/download
GET /api/skills/{name}/download?version=1.0.0
```

**响应**
- Content-Type: `application/zip`
- Content-Disposition: `attachment; filename="{name}-{version}.zip"`

#### 4.2.4 获取版本列表

**请求**
```
GET /api/skills/{name}/versions
```

**响应**
```json
{
  "name": "kiven-git",
  "versions": [
    {
      "version": "1.1.0",
      "createdAt": "2025-03-19T15:00:00Z",
      "size": 4096
    },
    {
      "version": "1.0.0",
      "createdAt": "2025-03-18T10:00:00Z",
      "size": 3584
    }
  ],
  "latestVersion": "1.1.0"
}
```

#### 4.2.5 搜索 Skill

**请求**
```
GET /api/skills/search?q=git
```

**处理逻辑**
1. 遍历所有 skill 的 metadata.json
2. 在 description 字段中进行全文检索（大小写不敏感）
3. 返回匹配的 skill 列表

**响应**
```json
{
  "query": "git",
  "results": [
    {
      "name": "kiven-git",
      "description": "个人 Git 工作流规范...",
      "author": "kiven",
      "latestVersion": "1.1.0",
      "highlights": [
        "...个人 <b>Git</b> 工作流规范..."
      ]
    }
  ],
  "total": 1
}
```

---

## 五、CLI 设计

### 5.1 命令列表

| 命令 | 说明 |
|------|------|
| `skill-hub config` | 配置服务端地址 |
| `skill-hub push <path>` | 上传 skill |
| `skill-hub pull <name>` | 下载 skill |
| `skill-hub search <keyword>` | 搜索 skill |
| `skill-hub list` | 列出所有 skill |
| `skill-hub versions <name>` | 查看版本列表 |

### 5.2 命令详细设计

#### 5.2.1 config

```bash
# 配置服务端地址
skill-hub config --server http://localhost:16171

# 查看当前配置
skill-hub config --show
```

#### 5.2.2 push

```bash
# 上传当前目录
skill-hub push .

# 上传指定目录
skill-hub push ./my-skill

# 指定版本号（覆盖 SKILL.md 中的版本）
skill-hub push . --version 2.0.0
```

**执行流程**
```
skill-hub push <path>
    │
    ├─→ 检测 <path>/SKILL.md 是否存在
    │       └─→ 不存在：报错退出
    │
    ├─→ 读取 SKILL.md，解析 YAML frontmatter
    │       ├─→ name（必需）
    │       ├─→ description（必需）
    │       ├─→ version（可选，默认 1.0.0）
    │       ├─→ author（可选）
    │       └─→ tags（可选）
    │
    ├─→ 打包 <path> 目录为 {name}-{version}.zip
    │
    └─→ POST /api/skills 上传
```

#### 5.2.3 pull

```bash
# 下载最新版本到当前目录
skill-hub pull kiven-git

# 下载指定版本
skill-hub pull kiven-git -v 1.0.0
skill-hub pull kiven-git --version 1.0.0

# 下载到指定目录
skill-hub pull kiven-git -d ./skills/
```

**执行流程**
```
skill-hub pull <name> [-v version]
    │
    ├─→ GET /api/skills/{name}/download[?version=xxx]
    │
    ├─→ 下载 zip 文件
    │
    └─→ 解压到当前目录（或指定目录）
```

#### 5.2.4 search

```bash
# 搜索包含 "git" 的 skill
skill-hub search git

# 搜索多个关键词
skill-hub search "commit message"
```

#### 5.2.5 list

```bash
# 列出所有 skill
skill-hub list

# JSON 格式输出
skill-hub list --json
```

#### 5.2.6 versions

```bash
# 查看 skill 的所有版本
skill-hub versions kiven-git
```

---

## 六、项目结构

```
openskill-hub/
├── server/                               # 服务端
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                       # FastAPI 入口
│   │   ├── config.py                     # 配置加载
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   └── skills.py                 # Skill API 路由
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   └── skill_service.py          # Skill 业务逻辑
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── skill.py                  # 数据模型
│   │   └── utils/
│   │       ├── __init__.py
│   │       └── yaml_parser.py            # YAML 解析工具
│   ├── requirements.txt
│   ├── run.sh                            # 启动脚本
│   └── Dockerfile
│
├── cli/                                  # CLI 客户端
│   ├── skill_hub/
│   │   ├── __init__.py
│   │   ├── cli.py                        # CLI 入口
│   │   ├── commands/
│   │   │   ├── __init__.py
│   │   │   ├── config.py                 # config 命令
│   │   │   ├── push.py                   # push 命令
│   │   │   ├── pull.py                   # pull 命令
│   │   │   ├── search.py                 # search 命令
│   │   │   ├── list.py                   # list 命令
│   │   │   └── versions.py               # versions 命令
│   │   ├── client.py                     # API 客户端
│   │   └── config.py                     # 配置管理
│   ├── setup.py
│   ├── requirements.txt
│   └── pyproject.toml
│
├── README.md
└── TECHNICAL_DESIGN.md                   # 本文档
```

---

## 七、错误处理

### 7.1 服务端错误码

| 错误码 | 说明 |
|--------|------|
| 400 | 请求参数错误 |
| 404 | Skill 不存在 |
| 409 | Skill 版本已存在 |
| 500 | 服务器内部错误 |

### 7.2 CLI 错误提示

| 场景 | 错误信息 |
|------|----------|
| SKILL.md 不存在 | `Error: SKILL.md not found in current directory` |
| 服务端连接失败 | `Error: Cannot connect to server at {url}` |
| Skill 不存在 | `Error: Skill '{name}' not found` |
| 版本不存在 | `Error: Version '{version}' not found for skill '{name}'` |

---

## 八、部署方案

### 8.1 开发环境

```bash
# 服务端
cd server
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 16171

# 客户端
cd cli
pip install -e .
skill-hub config --server http://localhost:16171
```

### 8.2 生产环境

```bash
# 使用 Docker 部署服务端
cd server
docker build -t openskill-hub-server .
docker run -d -p 16171:16171 -v ~/.openskill-hub:/root/.openskill-hub openskill-hub-server
```

---

## 九、后续扩展

### 9.1 短期规划

- [ ] 支持 Skill 更新（自动版本递增）
- [ ] 支持私有 Skill
- [ ] 支持用户认证

### 9.2 长期规划

- [ ] Web UI 管理界面
- [ ] Skill 评分和评论
- [ ] Skill 依赖管理
- [ ] 团队协作功能