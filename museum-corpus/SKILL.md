---
name: museum-corpus
description: |
  全流程文博语料库工程化工作流 SOP。用于从全球博物馆 Open Access API 采集文物数据，
  经 AI 扩写生成专业中文语料，通过质检 Agent 保障数据质量，最终输出标准 SFT 训练数据集，
  并部署 RAG+DeepSeek 驱动的多模态 AI 导览应用。

  触发场景：
  - 用户提到"文博语料库"、"博物馆文物数据"、"导览应用"
  - 用户想采集某家博物馆的文物数据（故宫、国家博物馆、河南博物院等）
  - 用户想为文物/艺术品构建 AI 问答或导览系统
  - 用户想生成文博领域的 SFT 训练数据集
  - 用户提到"文物爬虫"、"语料扩写"、"质检 Agent"等关键词

  请务必在以下场景主动使用此 Skill：任何涉及博物馆数据采集、文物知识库构建、
  文博 AI 应用开发的任务，即使用户未明确说"语料库"。
---

# 文博语料库工程化 SOP

> 本 Skill 封装了故宫文物语料库项目的完整工作流，可直接复用于任意博物馆。
> 换一个博物馆 = 修改数据源配置 + 重跑 5 个 Agent，其余代码完全不变。

## 快速导航

| 你想做什么 | 去哪里 |
|-----------|--------|
| 了解整体架构 | 本文件 §1-§3 |
| 接入新博物馆数据源 | [references/data-sources.md](references/data-sources.md) |
| Agent 详细参数配置 | [references/agent-config.md](references/agent-config.md) |
| API 接口规范 | [references/api-spec.md](references/api-spec.md) |
| 质检评分规则 | [references/quality-rules.md](references/quality-rules.md) |
| 快速启动脚本 | [scripts/quickstart.sh](scripts/quickstart.sh) |

---

## §1 工作流总览

本工作流分为 **5 个 Agent** + **1 个应用层**，全程自动化，支持断点续跑。

```
数据源 API
    ↓
[Agent 1] 采集器 crawl.py
    ↓  原始 JSONL + 图片
[Agent 2] 清洗器 dedup_clean.py
    ↓  干净数据（去重 + 过滤 + 验图）
[Agent 3] 扩写器 corpus_agent.py  ← DeepSeek V4
    ↓  导览文 + 历史故事 + Q&A
[Agent 4] 质检器 quality_agent.py ← 三层检查
    ↓  corpus_passed.jsonl（通过）
    ↓  corpus_failed.jsonl（待修）
[Agent 5] 数据集生成器 build_dataset.py
    ↓
SFT 训练数据集（Alpaca / ShareGPT / Q&A）
    +
RAG 向量库 → AI 导览应用（localhost:8001）
```

**预期产出**（以 300 件文物为例）：

| 产出物 | 数量 | 格式 |
|--------|------|------|
| 文物元数据 | 300 件 | JSONL |
| 本地图片 | 280+ 张 | JPG/PNG |
| 导览文 | 300 篇 × ~500 字 | JSONL |
| 历史故事 | 300 篇 × ~300 字 | JSONL |
| Q&A 问答对 | ~1800 组 | JSONL |
| SFT 训练样本 | ~4500 条 | JSON/JSONL |
| 质检通过率 | 目标 ≥ 90% | — |

---

## §2 复用指南（换博物馆三步走）

### Step 1：确认数据源

读 [references/data-sources.md](references/data-sources.md)，确认目标博物馆属于哪种接入方式：

- **A 类（开放 API）**：大都会博物馆、克利夫兰、弗利尔、史密森尼
  - 直接修改 `crawl.py` 的搜索关键词和 API Base URL
- **B 类（Open Data 下载）**：台北故宫、芝加哥艺术学院
  - 下载数据集后转为标准 JSONL 格式
- **C 类（网页抓取）**：河南博物院、陕西历史博物馆、国家博物馆
  - 需要写专用爬虫，但输出格式保持一致

### Step 2：修改配置

只需改一个配置文件：

```python
# config/museum_config.py
MUSEUM_NAME = "河南博物院"
MUSEUM_ID   = "hnbwy"           # 用于 artifact_id 前缀
SEARCH_KEYWORDS = [             # 对应目标博物馆的文物关键词
    ("商代青铜器", "青铜器"),
    ("玉器", "玉器"),
    ("陶瓷", "陶瓷"),
    # ...
]
API_BASE    = "https://api.xxx.com"  # 博物馆 API 地址
RIGHTS      = "CC0"                  # 版权说明
```

### Step 3：顺序执行 5 个 Agent

```powershell
cd C:\AICode\<museum_name>_web

# 1. 采集（约 10-30 分钟）
python scripts\crawl.py

# 2. 清洗（约 1 分钟）
python scripts\dedup_clean.py

# 3. 扩写（约 1-3 小时，取决于文物数量）
python scripts\corpus_agent.py

# 4. 质检（约 1-2 小时）
python scripts\quality_agent.py
python scripts\quality_agent.py --report

# 5. 生成数据集（约 1 分钟）
python scripts\build_dataset.py

# 部署导览应用
uvicorn scripts.guide_api:app --port 8001
```

---

## §3 各 Agent 关键参数速查

### Agent 1：采集器

**关键参数**：

```python
--limit   # 限制采集数量（测试用 --limit 20）
--delay   # 请求延迟秒数（默认 0.4，遇反爬可调高到 1.5）
--sources # 指定数据源：met,si,cma,npm（逗号分隔）
```

**图片下载注意事项**：
- 使用并发下载（5线程），大图自动用缩略图替代
- 文件夹名 = 文物中文名（安全处理特殊字符）
- 下载失败自动跳过，不影响主流程

**质量标准**：
- 每件文物必须有图片 URL
- 必填字段：name_zh 或 name_en、dynasty、category

---

### Agent 3：扩写器（最关键）

**Prompt 设计原则**（详见 [references/agent-config.md](references/agent-config.md)）：
1. 导览文 Prompt：强调"专业博物馆讲解员"角色，要求包含器物描述 + 工艺特点 + 时代背景 + 艺术价值
2. 历史故事 Prompt：强调"围绕文物的历史时刻"，基于史实合理想象
3. Q&A Prompt：**强制要求 6 个问题覆盖不同维度**（工艺/历史/文化/收藏/艺术/朝代），防止重复

**断点续传**：脚本自动跳过已扩写的文物，Ctrl+C 随时中断不丢失数据。

**费用估算**：
- DeepSeek V4 约 0.15元/件文物（3次API调用）
- 300件文物约 **45元人民币**

---

### Agent 4：质检器（三层检查）

**第一层（规则，零成本）**：
- 导览文字数 ≥ 200 字
- 历史故事字数 ≥ 100 字
- Q&A 数量 ≥ 4 组
- 安全词精准短语匹配（避免"政治背景"等正常表达误判）

**第二层（相似度，零成本）**：
- TF-IDF 检测跨文物导览文相似度 > 70% 视为重复

**第三层（LLM，约 0.05元/件）**：
- DeepSeek 从准确性 / 语言质量 / 知识深度 / 一致性四维打分

**分级策略**：
- ≥ 90 分：优质，直接入库
- 75-89 分：良好，入库+标记
- 55-74 分：待修，重新生成
- < 55 分：淘汰，丢弃

> ⚠️ 敏感词配置：`SAFETY_KEYWORDS` 只匹配完整负面短语，不要用单字（"政治"→"政治迫害"）

---

### Agent 5：数据集生成器

每件文物自动生成约 **11 条训练样本**（可按需调整）：
- 2 条导览介绍（不同问法）
- 2 条历史故事（不同问法）
- 6 条 Q&A 问答
- 1 条综合介绍（带上下文）

输出 3 种格式，对应不同模型微调需求：
- `Alpaca JSON`：LLaMA / Qwen / Baichuan
- `ShareGPT JSONL`：ChatGLM / Vicuna
- `纯Q&A JSONL`：RAG 检索 / RLHF

---

## §4 数据字段标准

所有博物馆的输出必须统一为以下字段，方便后续混合训练：

```json
{
  "artifact_id":    "前缀_编号",
  "name_zh":        "文物中文名（必填）",
  "name_en":        "英文名（可选）",
  "dynasty":        "朝代（标准值见附录）",
  "category":       "分类（标准值见附录）",
  "material":       "材质",
  "museum":         "馆藏博物馆全称",
  "thumbnail_url":  "图片 URL",
  "local_image":    "本地路径",
  "source_url":     "原始页面链接",
  "guide_text":     "AI 导览文",
  "story_text":     "AI 历史故事",
  "qa_pairs":       [{"q": "...", "a": "..."}],
  "quality_score":  87,
  "quality_grade":  "良好",
  "rights":         "CC0 / 公开数据 / 版权归博物馆"
}
```

**朝代标准值**：新石器时代 / 夏代 / 商代 / 西周 / 春秋 / 战国 / 秦代 / 汉代 / 三国 / 魏晋南北朝 / 隋代 / 唐代 / 五代 / 宋代 / 北宋 / 南宋 / 辽代 / 金代 / 元代 / 明代 / 清代 / 近现代

**分类标准值**：陶瓷 / 书画 / 玉器 / 青铜器 / 珐琅 / 织绣 / 漆器 / 金银器 / 家具 / 雕塑 / 牙雕 / 文物（兜底）

---

## §5 常见问题与解决方案

| 问题 | 根因 | 解决 |
|------|------|------|
| 台北故宫 HTTP 0 | 国内网络超时 | 换用大都会/克利夫兰 API |
| 图片下载超慢 | 下载原图（GB级） | 已内置并发+超时控制，卡住直接 Ctrl+C 续跑 |
| 文件夹名报错 | 特殊字符（括号/分号）| `safe_name()` 白名单过滤，已修复 |
| Q&A 解析失败 | LLM 返回非标准 JSON | 运行 `fix_corpus.py` 重新生成 |
| 敏感词误判 | 单字匹配太宽泛 | 改为精准短语：`"政治迫害"` 而非 `"政治"` |
| 相似度误报 | 不同文物描述雷同 | 降低 DEDUP_THRESHOLD 或放宽处理 |

---

## §6 扩展博物馆路线图

```
已完成（Pilot）：
  ✓ 大都会艺术博物馆（纽约）    280 件  CC0
  ✓ 克利夫兰艺术博物馆          87 件   CC0

下一批（海外开放 API）：
  ○ 弗利尔/赛克勒美术馆（史密森尼）  预计 200 件  CC0
  ○ 大英博物馆                        预计 300 件  有限制
  ○ 维多利亚阿尔伯特博物馆            预计 150 件  部分开放

下下批（国内）：
  ○ 河南博物院
  ○ 陕西历史博物馆
  ○ 国家博物馆
  ○ 上海博物馆

目标：全网文博语料库 5000+ 件文物
```

---

## 附录：文件清单

```
项目根目录/
├── scripts/
│   ├── crawl.py           Agent 1：多源爬虫
│   ├── dedup_clean.py     Agent 2：清洗去重
│   ├── corpus_agent.py    Agent 3：DeepSeek 扩写
│   ├── quality_agent.py   Agent 4：三层质检
│   ├── fix_corpus.py      语料修复（名称翻译+Q&A补充）
│   ├── build_dataset.py   Agent 5：训练数据集生成
│   ├── export_excel.py    Excel 报表导出
│   ├── rag_engine.py      RAG 向量检索引擎
│   └── guide_api.py       AI 导览后端 API
├── frontend/
│   └── guide.html         多模态导览前端
├── data/
│   ├── raw/               原始爬虫数据
│   ├── images/            本地文物图片
│   ├── corpus/            AI 扩写语料
│   ├── quality/           质检结果
│   ├── dataset/           SFT 训练数据集
│   ├── vectordb/          ChromaDB 向量索引
│   └── export/            Excel 报表
└── config/
    ├── .env               API Key 配置
    └── museum_config.py   博物馆配置（换馆只改这里）
```
