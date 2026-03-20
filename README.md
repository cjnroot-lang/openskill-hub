# OpenSkill Hub

一个轻量级的个人 Skill 仓库，支持 Skill 的上传、下载、检索和版本管理。

## 特性

- **简单易用**：纯文件系统存储，无需数据库
- **版本管理**：支持多版本 Skill 存储
- **全文检索**：基于 description 的全文搜索
- **CLI 工具**：简洁的命令行界面

## 系统架构

```mermaid
graph LR
    subgraph 客户端
        CLI[CLI 工具<br>skill-hub]
    end

    subgraph 服务端
        API[REST API<br>FastAPI]
        Storage[(文件系统<br>纯本地存储)]
    end

    CLI -- HTTP GET/POST --> API
    API -- 读/写 Zip & Metadata --> Storage
```

## 安装指南

### 前置要求
- Python 3.10 或更高版本

### 1. 安装并启动服务端

推荐使用虚拟环境来安装服务端依赖以避免环境冲突：

```bash
cd server

# 创建并激活虚拟环境
python -m venv venv
source venv/bin/activate  # Windows 用户使用: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 启动服务
python -m uvicorn app.main:app --port 16171
```
*注：Linux/macOS 用户也可直接运行 `bash run.sh` 脚本一键启动。*

### 2. 安装客户端 (CLI)

客户端可以安装在全局环境或虚拟环境中，建议直接全局安装以便在任意目录使用：

```bash
cd cli

# 安装客户端到当前 Python 环境
pip install -e .
```

### 3. 初始化配置

安装完成后，需要告诉客户端服务端的地址：

```bash
# 配置服务端地址
skill-hub config --server http://localhost:16171
```

## 使用方法

### 上传 Skill

```bash
# 在 skill 目录下执行
skill-hub push .

# 上传指定目录的 skill
skill-hub push ~/.claude/skills/my-skill

# 指定版本号
skill-hub push . --version 2.0.0

# 上传指定目录并指定版本号
skill-hub push ~/.claude/skills/my-skill --version 2.0.0
```

### 下载 Skill

```bash
# 下载最新版本到当前目录
skill-hub pull kiven-git

# 下载指定版本
skill-hub pull kiven-git -v 1.0.0

# 下载到指定目录
skill-hub pull kiven-git -o ~/.claude/skills

# 下载指定版本到指定目录
skill-hub pull kiven-git -v 1.0.0 -o ~/.claude/skills
```

### 搜索 Skill

```bash
skill-hub search git
```

### 列出所有 Skill

```bash
skill-hub list
```

### 查看版本列表

```bash
skill-hub versions kiven-git
```

## Skill 结构

```
my-skill/
├── SKILL.md               # 必需，Skill 定义文件
└── references/            # 可选，参考文档
    └── guide.md
```

### SKILL.md 格式

```yaml
---
name: my-skill
description: |
  Skill 描述信息。
  当用户说 "xxx" 时触发此 skill。
version: 1.0.0
author: your-name
tags: [tag1, tag2]
---

# Skill 指令内容

这里是给 Claude 的具体指令...
```

## 配置文件

配置文件位于 `~/.openskill-hub/` 目录下：

### server.yaml

```yaml
server:
  host: "0.0.0.0"
  port: 16171

storage:
  path: "~/.openskill-hub/data"
```

### client.yaml

```yaml
server:
  url: "http://localhost:16171"
```

## API 文档

启动服务端后，访问以下地址查看 API 文档：

- Swagger UI: http://localhost:16171/docs
- ReDoc: http://localhost:16171/redoc

### API 列表

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/skills` | 列出所有 skill |
| POST | `/api/skills` | 上传 skill |
| GET | `/api/skills/{name}/download` | 下载最新版本 |
| GET | `/api/skills/{name}/download?version={version}` | 下载指定版本 |
| GET | `/api/skills/{name}/versions` | 获取版本列表 |
| GET | `/api/skills/search?q={keyword}` | 全文搜索 |

## 项目结构

```
openskill-hub/
├── server/              # Python 服务端 (FastAPI)
├── cli/                 # CLI 客户端 (Click)
├── README.md
└── TECHNICAL_DESIGN.md  # 详细技术文档
```

## 技术栈

- **服务端**: Python 3.10+, FastAPI, uvicorn
- **客户端**: Python 3.10+, Click, httpx
- **存储**: 文件系统

## 开发

### 运行服务端

```bash
cd server
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 16171
```

### 运行客户端

```bash
cd cli
pip install -e .
skill-hub --help
```

## 联系方式

- WeChat: sayu955

## License

MIT