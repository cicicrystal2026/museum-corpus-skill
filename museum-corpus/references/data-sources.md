# 全球博物馆数据源手册

> 读这份文档：当你需要为新博物馆接入数据时

---

## A 类：开放 API（优先选择）

### 1. 大都会艺术博物馆（MET）— 已验证 ✓

| 项目 | 内容 |
|------|------|
| API Base | `https://collectionapi.metmuseum.org/public/collection/v1` |
| 授权 | CC0，无需 API Key |
| 中国文物量 | 3000+ 件（departmentId=6 亚洲艺术部门）|
| 图片 | 高清直链，可直接下载 |
| 关键接口 | `/search?q=关键词&departmentId=6&hasImages=true` |
| | `/objects/{id}` 获取文物详情 |
| 图片字段 | `primaryImage`（原图）/ `primaryImageSmall`（缩略图）|
| 限速 | 无明确限制，建议间隔 0.3s |

**推荐搜索关键词**（故宫同类文物）：

```python
MET_SEARCHES = [
    ("Chinese porcelain", "陶瓷"),
    ("Chinese ceramics", "陶瓷"),
    ("China palace", "宫廷文物"),
    ("Chinese bronze ritual", "青铜器"),
    ("Chinese jade carving", "玉器"),
    ("Chinese silk embroidery", "织绣"),
    ("Chinese cloisonne enamel", "珐琅"),
    ("Chinese lacquerware", "漆器"),
    ("Chinese painting scroll", "书画"),
    ("Chinese calligraphy", "书法"),
    ("Tang dynasty sancai", "陶瓷"),
    ("Song dynasty celadon", "陶瓷"),
    ("Ming dynasty blue white", "陶瓷"),
    ("Qing dynasty imperial", "宫廷文物"),
]
```

---

### 2. 克利夫兰艺术博物馆（CMA）— 已验证 ✓

| 项目 | 内容 |
|------|------|
| API Base | `https://openaccess-api.clevelandart.org/api/artworks` |
| 授权 | CC0，无需 API Key |
| 中国文物量 | 500+ 件 |
| 图片 | 提供 full/web/print/thumbnail 多尺寸 |
| 关键参数 | `?q=关键词&has_image=1&culture=Chinese` |
| 图片字段 | `images.full.url` / `images.web.url` |
| 注意 | full 尺寸可能达 1GB+，建议优先用 web |

**推荐搜索配置**：

```python
CMA_SEARCHES = [
    {"q": "Chinese porcelain", "type": "Ceramics"},
    {"q": "Chinese bronze",    "type": "Metal"},
    {"q": "Chinese jade",      "type": "Jade/Stone"},
    {"q": "Chinese painting",  "type": "Paintings"},
    {"q": "Tang dynasty",      "type": ""},
    {"q": "Song dynasty",      "type": ""},
    {"q": "Ming dynasty",      "type": ""},
    {"q": "Qing dynasty",      "type": ""},
]
```

---

### 3. 史密森尼学会 / 弗利尔美术馆（SI/FSG）

| 项目 | 内容 |
|------|------|
| API Base | `https://api.si.edu/openaccess/api/v1.0` |
| 授权 | CC0，DEMO_KEY 可免费使用（每日500次）|
| 正式 Key | 申请：https://api.data.gov/signup |
| 单位代码 | `unit_code=FSG`（弗利尔/赛克勒）|
| 中国文物量 | 1000+ 件 |
| 图片字段 | `content.descriptiveNonRepeating.online_media.media[].content` |

**申请正式 API Key**（免费，审核约1天）：
```
https://api.data.gov/signup/
用途填写：Academic research on Chinese cultural heritage
```

---

### 4. 芝加哥艺术学院（AIC）

| 项目 | 内容 |
|------|------|
| API Base | `https://api.artic.edu/api/v1/artworks` |
| 授权 | CC0，无需 Key |
| 图片 Base | `https://www.artic.edu/iiif/2/{image_id}/full/843,/0/default.jpg` |
| 查询 | `?q=Chinese&fields=id,title,date_display,medium_display,image_id` |

---

### 5. 台北故宫博物院（NPM）

| 项目 | 内容 |
|------|------|
| API Base | `https://opendata.npm.edu.tw/opendata/category/0` |
| 授权 | 公开数据 |
| 注意 | **国内网络经常超时（HTTP 0）**，建议作为备用数据源 |
| 字段 | 全中文，含 Title_zh / Period_zh / Medium_zh |

---

## B 类：批量下载数据集

### 维基共享资源（Wikimedia Commons）

| 项目 | 内容 |
|------|------|
| 搜索 API | `https://commons.wikimedia.org/w/api.php` |
| 授权 | CC/CC0（各文件不同）|
| ⚠️ 注意 | 图片反爬较严，HTTP 400 常见，建议配 Referer 头 |
| 适用 | 补充历史照片，不建议作主数据源 |

### Wikipedia 历史故事

```python
# 通过 MediaWiki API 获取文物词条简介
# 用作历史故事的补充材料（非主数据源）
params = {
    "action": "query",
    "titles": "汝窑",
    "prop": "extracts",
    "exintro": "true",
    "explaintext": "true",
    "exsentences": "6",
    "format": "json",
}
url = f"https://zh.wikipedia.org/w/api.php?{urllib.parse.urlencode(params)}"
```

---

## C 类：需自定义爬虫（国内博物馆）

### 河南博物院

| 项目 | 内容 |
|------|------|
| 官网 | https://www.chnmuseum.cn（中国国家博物馆）|
| | https://www.hnmuseum.com（河南博物院）|
| 方式 | HTML 解析（requests + BeautifulSoup）|
| 重点文物 | 妇好鸮尊、四神云气图、贾湖骨笛 |
| 反爬 | 需要 Cookie + 随机 UA，间隔 2-3s |

**爬取思路**：
```
1. 访问藏品列表页 → 获取文物 ID 列表
2. 逐个访问详情页 → 解析名称/朝代/材质/描述
3. 下载缩略图（通常有防盗链，需要 Referer）
4. 输出统一 JSONL 格式
```

### 陕西历史博物馆

| 项目 | 内容 |
|------|------|
| 官网 | https://www.sxhm.com |
| 重点文物 | 唐三彩、镶金兽首玛瑙杯、鎏金铜蚕 |
| 方式 | HTML 解析 |

### 国家博物馆

| 项目 | 内容 |
|------|------|
| 官网 | https://www.chnmuseum.cn |
| 数字博物馆 | https://www.vr-museum.com.cn |
| 方式 | HTML 解析 + 部分有 JSON 接口 |

---

## 数据源选择决策树

```
目标：采集某博物馆的中国文物数据

是否有开放 API？
├── 是 → 直接用 API（A类），参考上面配置
└── 否 → 是否有数据集下载？
    ├── 是 → 下载后转 JSONL（B类）
    └── 否 → 写自定义爬虫（C类）
        ├── 评估反爬难度
        ├── 确认版权可用性
        └── 输出统一字段格式
```

---

## 版权使用指南

| 授权类型 | 可商用 | 可修改 | 需署名 | 典型来源 |
|---------|--------|--------|--------|---------|
| CC0 | ✓ | ✓ | 不需要 | MET、CMA、AIC |
| CC BY | ✓ | ✓ | 需要 | 部分 Wikipedia |
| CC BY-SA | ✓ | ✓ | 需要+相同方式 | Wikipedia |
| CC BY-NC | ✗ | ✓ | 需要 | 部分博物馆 |
| 版权所有 | ✗ | ✗ | — | 国内大多数博物馆 |

> **用于 AI 训练的建议**：优先使用 CC0 数据源（MET、CMA），
> 其次 CC BY 类，CC BY-NC 仅用于内部研究，版权所有数据谨慎使用。
