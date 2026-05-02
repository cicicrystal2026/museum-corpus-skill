# Agent 配置参考手册

> 读这份文档：当你需要调整 Agent 的 Prompt 或参数时

---

## Agent 3：扩写器 Prompt 模板

### 导览文 Prompt

```python
PROMPT_GUIDE = """你是一位专业的{museum_type}文物研究员和博物馆讲解员。

请根据以下文物信息，生成一段专业、生动的中文导览文（300-500字）。

要求：
- 语言生动优美，适合博物馆展览讲解
- 必须包含：器物描述、工艺特点、时代背景、艺术价值（四个维度）
- 如有历史典故或皇室/贵族使用背景，请融入其中
- 用第三人称叙述，开头可以"各位观众"引导
- 禁止使用"首先""其次""综上所述"等 AI 口癖词

文物信息：
名称：{name}
朝代：{dynasty}
分类：{category}
材质：{material}
尺寸：{dimensions}
原始描述：{description}

请直接输出导览文，不要有任何前缀或标题。"""
```

**针对不同博物馆的调整**：
- 故宫文物：`museum_type = "故宫"`，强调宫廷文化
- 河南博物院：`museum_type = "中原"`，强调华夏文明发源
- 陕西历史博物馆：`museum_type = "唐代"`，强调盛唐文化

---

### 历史故事 Prompt

```python
PROMPT_STORY = """你是一位中国文物历史专家，专注于{dynasty}时期的文物研究。

请根据以下文物信息，创作一段历史故事（200-300字）。

要求：
- 围绕这件文物可能经历的历史时刻展开
- 可包含：制作背景、宫廷/贵族使用场景、历史流传、文化意义
- 语言生动，有具体的时间、地点、人物，有画面感
- 基于史实合理想象，不要编造重大历史事件
- 不要以"在那个年代"等空洞表达开头

文物信息：
名称：{name}
朝代：{dynasty}
分类：{category}
材质：{material}
原始历史信息：{history}

请直接输出故事内容，不要有任何前缀。"""
```

---

### Q&A Prompt（最重要，影响训练数据多样性）

```python
PROMPT_QA = """你是一位博物馆文物专家，请根据以下文物信息生成6组高质量的中文问答对。

强制要求：6个问题必须覆盖以下6个不同维度，每个维度恰好1题：
1. 工艺技法（如何制作、技术特点）
2. 历史背景（何时何地、历史事件）
3. 文化意义（象征价值、文化内涵）
4. 收藏价值（稀缺性、市场地位）
5. 艺术特点（造型、纹饰、美学）
6. 朝代特征（该朝代的典型风格）

每个答案100-150字，专业准确。

严格按以下JSON格式输出，不要有任何其他内容（不要加```）：
[
  {{"q": "关于工艺技法的问题", "a": "详细答案"}},
  {{"q": "关于历史背景的问题", "a": "详细答案"}},
  {{"q": "关于文化意义的问题", "a": "详细答案"}},
  {{"q": "关于收藏价值的问题", "a": "详细答案"}},
  {{"q": "关于艺术特点的问题", "a": "详细答案"}},
  {{"q": "关于朝代特征的问题", "a": "详细答案"}}
]

文物信息：
名称：{name}
朝代：{dynasty}
分类：{category}
材质：{material}
导览文：{guide}"""
```

---

## Agent 4：质检器配置

### 评分权重（可调整）

```python
WEIGHTS = {
    "completeness": 0.20,  # 完整性：字数/字段/Q&A数量
    "accuracy":     0.25,  # 准确性：LLM判断事实正确性
    "quality":      0.30,  # 质量：语言流畅 + 知识深度
    "consistency":  0.15,  # 一致性：各字段相互印证
    "safety":       0.10,  # 安全：无敏感内容（一票否决）
}
```

### 分级阈值（可调整）

```python
GRADE_EXCELLENT = 90   # 优质 → 直接入库
GRADE_GOOD      = 75   # 良好 → 入库+标记
GRADE_FIX       = 55   # 待修 → 重新生成
# < 55           淘汰 → 丢弃
```

### 安全词配置原则

**错误示范（太宽松会误杀正常文物描述）**：
```python
# ✗ 不要这样配
SAFETY_KEYWORDS = ["政治", "暴力", "歧视"]
# "具有重要的政治象征意义" 会被误杀
```

**正确示范（精准短语）**：
```python
# ✓ 应该这样配
SAFETY_KEYWORDS = [
    "政治迫害", "政治运动", "政治斗争",
    "暴力冲突", "种族歧视", "色情内容",
    "反动势力", "侵略战争", "殖民统治",
]
```

### AI 口癖词列表（定期更新）

```python
AI_CLICHES = [
    "首先", "其次", "最后", "总的来说", "综上所述",
    "值得注意的是", "不得不说", "毋庸置疑", "不可否认",
    "总而言之", "由此可见", "不难发现", "令人印象深刻",
    "In conclusion", "Furthermore", "Moreover", "It is worth noting",
]
```

---

## DeepSeek API 配置

```python
API_URL   = "https://api.deepseek.com/v1/chat/completions"
API_MODEL = "deepseek-chat"   # deepseek-v3，性价比最高

# 各任务推荐参数
GUIDE_MAX_TOKENS  = 700    # 导览文
STORY_MAX_TOKENS  = 500    # 历史故事
QA_MAX_TOKENS     = 1500   # Q&A（6组，需要更多 token）
SCORE_MAX_TOKENS  = 300    # 质检评分（只返回 JSON）

# 温度建议
GUIDE_TEMPERATURE = 0.7    # 导览文：稍有创意
STORY_TEMPERATURE = 0.8    # 故事：更有创意
QA_TEMPERATURE    = 0.3    # Q&A：更精确
SCORE_TEMPERATURE = 0.2    # 质检：尽量稳定
```

**费用参考**（deepseek-chat，2026年5月）：
- 导览文：约 0.05元/件
- 历史故事：约 0.03元/件
- Q&A：约 0.07元/件
- 质检评分：约 0.02元/件
- **合计：约 0.17元/件文物**
- 300件文物总成本：约 **51元人民币**

---

## 断点续传机制

所有 Agent 均支持断点续传，实现方式：

```python
# 读取已完成的 ID 集合
def load_done_ids(output_file):
    done = set()
    if output_file.exists():
        for line in output_file.read_text(encoding="utf-8").strip().splitlines():
            try:
                done.add(json.loads(line).get("artifact_id", ""))
            except Exception:
                pass
    return done

# 过滤已完成的
todo = [d for d in all_docs if d.get("artifact_id", "") not in done_ids]
```

**重要**：输出文件用 **追加模式（"a"）** 打开，每件完成立即 flush，Ctrl+C 不丢数据。

---

## 并发控制

图片下载使用线程池，文字生成串行（避免 API 速率限制）：

```python
# 图片：并发 5 线程
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(max_workers=5) as pool:
    futures = {pool.submit(download_image, doc): doc for doc in batch}

# 文字 API：串行，每次调用后 sleep
time.sleep(1.2)  # 避免 DeepSeek 429 速率限制
```
