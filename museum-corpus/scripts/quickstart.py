#!/usr/bin/env python3
"""
文博语料库快速启动脚本
为新博物馆项目初始化完整目录结构和配置文件

用法:
    python quickstart.py --museum "河南博物院" --id hnbwy --port 8002
"""

import sys, os, shutil, argparse
from pathlib import Path

def create_project(museum_name, museum_id, port):
    project_dir = Path(f"C:/AICode/{museum_id}_web")
    
    print(f"\n创建项目: {project_dir}")
    
    # 创建目录结构
    dirs = [
        "scripts", "frontend", "config", "logs",
        "data/raw", "data/images", "data/corpus",
        "data/quality", "data/dataset", "data/vectordb",
        "data/gallery", "data/export",
    ]
    for d in dirs:
        (project_dir / d).mkdir(parents=True, exist_ok=True)
    
    # 创建 .env 配置
    env_content = f"""# {museum_name} 文博语料库配置
DEEPSEEK_API_KEY=sk-替换为你的Key

# 博物馆基本信息
MUSEUM_NAME={museum_name}
MUSEUM_ID={museum_id}
SERVICE_PORT={port}
"""
    (project_dir / "config" / ".env").write_text(env_content, encoding="utf-8")
    
    # 创建博物馆配置
    config_content = f'''#!/usr/bin/env python3
"""
{museum_name} 数据源配置
修改这里来适配新博物馆，其他脚本无需改动
"""

MUSEUM_NAME = "{museum_name}"
MUSEUM_ID   = "{museum_id}"    # artifact_id 前缀

# ── 数据源配置（根据博物馆类型选择）────────────────────
# A类：开放API（直接填写）
API_BASE  = "https://collectionapi.metmuseum.org/public/collection/v1"
API_KEY   = ""   # 如需要

# B类/C类：自定义爬虫（在 crawl.py 里实现）

# ── 搜索关键词（根据馆藏特色调整）──────────────────────
SEARCH_KEYWORDS = [
    ("Chinese porcelain",     "陶瓷"),
    ("Chinese bronze",        "青铜器"),
    ("Chinese jade",          "玉器"),
    ("Chinese painting",      "书画"),
    ("Chinese lacquer",       "漆器"),
    # 添加更多关键词...
]

# ── 朝代关键词（根据馆藏重点调整）──────────────────────
FOCUS_DYNASTIES = [
    "唐代", "宋代", "元代", "明代", "清代",
]

# ── 质检配置 ─────────────────────────────────────────
QUALITY_WEIGHTS = {{
    "completeness": 0.20,
    "accuracy":     0.25,
    "quality":      0.30,
    "consistency":  0.15,
    "safety":       0.10,
}}

GRADE_EXCELLENT = 90
GRADE_GOOD      = 75
GRADE_FIX       = 55

# ── 服务配置 ─────────────────────────────────────────
SERVICE_PORT = {port}
'''
    (project_dir / "config" / "museum_config.py").write_text(config_content, encoding="utf-8")
    
    # 创建 README
    readme = f"""# {museum_name} 文博语料库

基于 museum-corpus Skill 构建，复用故宫语料库完整工作流。

## 快速开始

```powershell
cd {project_dir}

# 1. 配置 API Key
notepad config\\.env

# 2. 复制脚本（从故宫项目复制）
# copy C:\\AICode\\gugong_web\\scripts\\*.py scripts\\

# 3. 按顺序执行
python scripts\\crawl.py --limit 20       # 先测试
python scripts\\crawl.py                   # 全量采集
python scripts\\dedup_clean.py             # 清洗
python scripts\\corpus_agent.py --limit 5  # 测试扩写
python scripts\\corpus_agent.py            # 全量扩写
python scripts\\quality_agent.py           # 质检
python scripts\\build_dataset.py           # 生成数据集

# 4. 启动导览应用
cd scripts
uvicorn guide_api:app --port {port} --reload
# 访问 http://localhost:{port}
```

## 项目状态

- [ ] 数据源配置完成
- [ ] 采集测试通过
- [ ] 全量采集完成（目标：___件）
- [ ] 语料扩写完成
- [ ] 质检通过率达标（≥85%）
- [ ] 训练数据集生成
- [ ] 导览应用上线
"""
    (project_dir / "README.md").write_text(readme, encoding="utf-8")
    
    print(f"  ✓ 目录结构创建完成")
    print(f"  ✓ 配置文件已生成")
    print(f"\n  下一步：")
    print(f"  1. 编辑 {project_dir}\\config\\.env  填入 DEEPSEEK_API_KEY")
    print(f"  2. 编辑 {project_dir}\\config\\museum_config.py  配置数据源")
    print(f"  3. 从故宫项目复制 scripts\\*.py 到新项目")
    print(f"  4. 运行 python scripts\\crawl.py --limit 20 测试")
    print(f"\n  参考文档: museum-corpus Skill → references/data-sources.md\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="文博语料库新项目初始化")
    parser.add_argument("--museum", required=True, help="博物馆名称，如：河南博物院")
    parser.add_argument("--id",     required=True, help="博物馆ID（英文），如：hnbwy")
    parser.add_argument("--port",   type=int, default=8002, help="服务端口，默认8002")
    args = parser.parse_args()
    create_project(args.museum, args.id, args.port)
