# 文博语料库工程化 Skill

> 全流程文博 AI 语料库构建工作流 · 从数据采集到 AI 导览应用一站式 SOP

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![DeepSeek V4](https://img.shields.io/badge/AI-DeepSeek%20V4-green.svg)](https://deepseek.com)

---

## 项目简介

本仓库封装了**故宫文物语料库**项目的完整工程化工作流，以 Skill 形式沉淀，可直接复用于任意博物馆的文博 AI 语料库构建。

**一句话**：换一个博物馆 = 修改数据源配置 + 重跑 5 个 Agent，其余代码完全不变。

---

## 成果展示（故宫 Pilot）

| 指标 | 数值 |
|------|------|
| 文物总数 | 280 件 |
| 本地图片 | 226 张 |
| AI 导览文 | 280 篇（平均 500 字）|
| AI 历史故事 | 280 篇（平均 300 字）|
| Q&A 问答对 | 1668 组 |
| SFT 训练样本 | 4048 条 |
| 质检通过率 | 90.7%（平均83分）|
| 数据来源 | 大都会艺术博物馆 · 克利夫兰艺术博物馆 |

---

## 工作流架构

```
多博物馆 Open Access API
         ↓
[Agent 1] 采集器         多源爬虫 + 并发图片下载
         ↓
[Agent 2] 清洗器         去重 + 过滤 + 字段标准化
         ↓
[Agent 3] 扩写器         DeepSeek V4 生成导览文 / 历史故事 / Q&A
         ↓
[Agent 4] 质检器         三层检查：规则 + 相似度 + LLM 评分
         ↓
[Agent 5] 数据集生成器   Alpaca / ShareGPT / Q&A 三种格式
         ↓
    SFT 训练数据集  +  RAG 向量库  →  AI 导览应用
```

---

## 快速开始

### 1. 初始化新博物馆项目

```powershell
python museum-corpus/scripts/quickstart.py `
  --museum "河南博物院" `
  --id hnbwy `
  --port 8002
```

### 2. 配置数据源

编辑 `config/museum_config.py`，修改 API 地址和搜索关键词。
参考：[数据源手册](museum-corpus/references/data-sources.md)

### 3. 顺序执行 5 个 Agent

```powershell
python scripts\crawl.py              # 约 10-30 分钟
python scripts\dedup_clean.py        # 约 1 分钟
python scripts\corpus_agent.py       # 约 1-3 小时
python scripts\quality_agent.py      # 约 1-2 小时
python scripts\build_dataset.py      # 约 1 分钟
```

### 4. 启动 AI 导览应用

```powershell
cd scripts
uvicorn guide_api:app --port 8001 --reload
# 浏览器访问 http://localhost:8001
```

---

## 文件结构

```
museum-corpus/
├── SKILL.md                    主 SOP 文档（工作流总览 + 复用指南）
├── references/
│   ├── data-sources.md         全球博物馆数据源手册（API + 授权说明）
│   ├── agent-config.md         Agent Prompt 模板 + 参数配置
│   ├── quality-rules.md        五维质检评分规则详解
│   └── api-spec.md             后端 API 接口规范（前端对接用）
└── scripts/
    └── quickstart.py           新博物馆项目一键初始化脚本
```

---

## 支持的数据源

| 博物馆 | 类型 | 授权 | 状态 |
|--------|------|------|------|
| 大都会艺术博物馆（纽约）| Open API | CC0 | ✅ 已接入 |
| 克利夫兰艺术博物馆 | Open API | CC0 | ✅ 已接入 |
| 台北故宫博物院 | Open Data | 公开 | ⚠️ 国内网络不稳定 |
| 弗利尔/赛克勒美术馆（史密森尼）| Open API | CC0 | 🔜 待接入 |
| 大英博物馆 | 有限 API | 有限制 | 🔜 待接入 |
| 河南博物院 | 网页抓取 | — | 📋 规划中 |
| 陕西历史博物馆 | 网页抓取 | — | 📋 规划中 |
| 国家博物馆 | 网页抓取 | — | 📋 规划中 |

---

## 技术栈

- **采集**：Python · urllib · concurrent.futures
- **AI 扩写**：DeepSeek V4（deepseek-chat）
- **向量检索**：ChromaDB · sentence-transformers
- **后端 API**：FastAPI · Uvicorn
- **前端导览**：原生 HTML/CSS/JS · Web Speech API · SpeechSynthesis
- **数据格式**：JSONL · Alpaca JSON · ShareGPT JSONL

---

## 费用估算

以 300 件文物为例：

| 阶段 | 费用 |
|------|------|
| Agent 3 扩写（3次API/件）| ≈ 45 元 |
| Agent 4 质检 LLM 评分 | ≈ 6 元 |
| **合计** | **≈ 51 元** |

---

## 路线图

- [x] 故宫文物 Pilot（280件）
- [x] 多源采集（MET + CMA）
- [x] DeepSeek V4 语料扩写
- [x] 三层质检体系
- [x] AI 导览应用（多模态）
- [x] Skill 文档封装
- [ ] 弗利尔美术馆接入
- [ ] 大英博物馆接入
- [ ] 河南博物院（国内首个）
- [ ] 全网文博语料库 5000+ 件

---

## License

MIT License · 数据版权归各博物馆所有，使用前请确认授权类型。
