# API 接口规范

> 读这份文档：前端开发对接 / 集成其他系统时

## 基础信息

| 项目 | 值 |
|------|-----|
| Base URL（本地）| `http://localhost:8001` |
| 协议 | HTTP · RESTful · JSON |
| 字符集 | UTF-8 |
| 跨域 | 已配置 CORS，前端直接调用 |
| 图片静态 | `GET /images/{文物名称}/main.jpg` |

---

## 接口一览

| 方法 | 路径 | 用途 |
|------|------|------|
| POST | `/api/ask` | 文物问答（核心接口）|
| GET | `/api/artifacts` | 文物列表（分页+筛选）|
| GET | `/api/artifact/{id}` | 单件文物详情 |
| GET | `/api/categories` | 分类及数量 |
| GET | `/api/stats` | 系统状态 |
| GET | `/images/{folder}/{file}` | 文物图片静态文件 |

---

## POST /api/ask

**最核心的接口**，输入问题，返回 AI 回答 + 相关文物。

**请求体**：
```json
{
  "query": "汝窑天青釉的特点",
  "top_k": 3
}
```

**响应体**：
```json
{
  "query": "汝窑天青釉的特点",
  "answer": "各位朋友，您问到了中国陶瓷史上最为珍贵的釉色之一...",
  "artifacts": [
    {
      "artifact_id":  "cma_149658",
      "name_zh":      "北宋汝窑天青釉洗",
      "dynasty":      "北宋",
      "category":     "陶瓷",
      "material":     "汝窑瓷",
      "museum":       "克利夫兰艺术博物馆",
      "image":        "/images/北宋汝窑天青釉洗/main.jpg",
      "source_url":   "https://www.clevelandart.org/art/149658",
      "guide_text":   "各位贵宾，请看这件..."
    }
  ]
}
```

---

## GET /api/artifacts

**请求参数**（Query String）：

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| page | int | 1 | 页码 |
| size | int | 20 | 每页数量（最大50）|
| category | string | "" | 分类筛选，留空=全部 |

**响应**：
```json
{
  "total": 280,
  "page": 1,
  "data": [
    {
      "artifact_id": "met_39901",
      "name_zh":     "照夜白",
      "dynasty":     "唐代",
      "category":    "书画",
      "image":       "/images/照夜白/main.jpg"
    }
  ]
}
```

---

## GET /api/artifact/{artifact_id}

返回完整文物信息，包含导览文、历史故事、Q&A。

**路径参数**：`artifact_id` 如 `met_39901` / `cma_135432`

**响应**：完整文物 JSON，含所有字段（见数据模型）。

---

## GET /api/categories

返回所有分类及数量，按数量降序。

**响应**：
```json
[
  ["书画", 141],
  ["陶瓷", 34],
  ["玉器", 24],
  ["文物", 23],
  ["青铜器", 20],
  ["珐琅", 16],
  ["织绣", 7],
  ["金银器", 7]
]
```

---

## GET /api/stats

**响应**：
```json
{
  "total":     280,
  "has_guide": 280,
  "has_story": 280,
  "has_qa":    278,
  "api_ready": true
}
```

---

## 图片加载最佳实践

```javascript
// 图片 URL 处理（三级降级）
function getImageSrc(artifact, apiBase = 'http://localhost:8001') {
  const img = artifact.image;
  if (!img) return null;
  // 本地图片（相对路径）
  if (img.startsWith('/images/')) return `${apiBase}${img}`;
  // 在线图片（绝对URL）
  if (img.startsWith('http')) return img;
  return null;
}

// 组件中使用
<img
  src={getImageSrc(artifact)}
  alt={artifact.name_zh}
  onError={(e) => {
    e.target.style.display = 'none';
    e.target.nextSibling.style.display = 'flex';
  }}
/>
<div className="no-img" style={{display:'none'}}>
  {artifact.category}
</div>
```

---

## 启动命令

```powershell
# 方式1：在 scripts 目录下启动（推荐）
cd C:\AICode\<project>\scripts
uvicorn guide_api:app --host 0.0.0.0 --port 8001 --reload

# 方式2：在项目根目录启动
cd C:\AICode\<project>
uvicorn scripts.guide_api:app --host 0.0.0.0 --port 8001 --reload

# 验证启动成功
curl http://localhost:8001/api/stats
```

---

## 错误码

| HTTP 状态 | 含义 | 处理方式 |
|-----------|------|---------|
| 200 | 成功 | — |
| 400 | 请求参数错误（如 query 为空）| 前端校验 |
| 404 | 文物不存在 | 显示"未找到该文物" |
| 500 | 服务器内部错误 | 检查日志，通常是 API Key 问题 |
| ERR_CONNECTION_REFUSED | 后端未启动 | 启动 uvicorn |
