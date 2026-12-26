# 古诗词挖空喊麦播放器（教室大屏版）

一款面向课堂大屏展示与背诵训练的古诗词节奏播放器。项目将**人教版/部编版 K12 全学段课内古诗词**、**5 轮渐进式挖空背诵**与 **Web Audio API 实时合成节拍** 结合，帮助学生在节奏律动中高效记忆古诗词。

零后端、零构建依赖、零外部音频素材，浏览器直接打开 [`index.html`](./index.html) 即可运行。

## 核心特性

### 1. 完整 K12 课内古诗词库（234 首）
词库提取并清洗自开源项目 [`xuegushi/gushi_k12`](https://github.com/xuegushi/gushi_k12)，剔除文言散文与异文注释行，按适合大屏喊麦的句读规范断行（单句 ≤ 14 字），涵盖小学至高中全学段：

| 学段 | 数量 | 分级筛选支持 |
| :---: | :---: | :--- |
| 小学 | 109 首 | 一年级 ~ 六年级 |
| 初中 | 86 首 | 七年级 ~ 九年级 |
| 高中 | 39 首 | 必修（上/下册）、选修（上/中/下册） |
| **合计** | **234 首** | 支持按学段、年级/分册与关键词实时组合检索 |

同时支持通过「新增诗词」或「导入 JSON 词库」扩展自定义诗单，自定义条目自动持久化保存在浏览器 `localStorage` 中，并支持一键删除与导出。

### 2. 5 轮渐进式挖空机制
每首诗词自动按 5 轮递增难度推进，保留中文标点与书名号/引号，挖空位置以 `_` 占位并随节拍金色高亮提示：

| 轮次 | 模式名称 | 显示规则 |
| :---: | :--- | :--- |
| 第 1 轮 | 全文显示 | 显示全部汉字 |
| 第 2 轮 | 保留前 4 字 | 每句保留前 4 个汉字（若该句汉字数 ≤ 4，则保留前 2 字） |
| 第 3 轮 | 保留前 2 字 | 每句保留前 2 个汉字 |
| 第 4 轮 | 保留首字 | 每句仅保留第 1 个汉字 |
| 第 5 轮 | 全空盲背 | 隐藏全部汉字，仅保留标点 |

完整演完 5 轮后，播放器将自动连播当前筛选歌单中的下一首诗词（例如仅筛选「三年级」时，自动连播三年级课内诗词）。

### 3. 真实鼓组采样 + Web Audio 合成双引擎
音频引擎**优先加载公有领域的 Roland TR-505 真实鼓机采样**（底鼓/军鼓/拍手/踩镲/碎镲，位于 `data/samples/`），音色饱满真实；采样加载失败时（`file://` 直接打开或网络受限）自动回退为纯代码合成的音色，功能不受影响：
- **合成音色兜底**：Kick（底鼓）、Snare + Clap（军鼓/拍手）、Hi-Hat（闭合/开放踩镲）、Sub Bass（A1 / G1 / E1 / D1 四小节循环低音，支持句尾 808 下滑收拍）。
- **3 种鼓点风格**：`诗词喊麦`（默认，四拍跺步律动）、`Trap 动感`、`纯鼓点`。
- **诗词顿挫对位**：句首强起、齐言句按「二二」字步轻顿（如七言 2+2+3）、句尾 808 滑音收拍，鼓点跟随诗的呼吸走。
- **节奏控制**：支持 `60 - 180 BPM` 实时无级调速（默认 `108 BPM`），逐字按八分音符推进；支持音量调节与一键静音。
- **开场倒计时**：每轮开始前触发 `3 - 2 - 1 - 开始!` 全屏倒计时与提示音、Riser 上升音效和 Impact 落地重音。

### 4. 教室大屏舞台视觉与长诗适配
- **短诗全览 / 长诗居中滚动视窗**：5 句以内整首居中呈现；超过 5 句的律诗、宋词及长篇歌行（如《将进酒》《春江花月夜》《琵琶行》）自动启用上下渐隐滑动视窗，当前诵读句始终平滑锁定在舞台正中央。
- **单行字数自适应**：根据每句字数自动分级缩放字号，避免长句横向溢出。
- **点击诗句跳转**：点击舞台任意诗句即可直接定位到该句开始跟读，便于课堂分段精练。
- **多维律动反馈**：4 拍节拍指示灯（强拍金色高亮）、14 柱频谱律动条、背景底鼓脉冲光环、可折叠侧边栏与一键全屏。

## 快速开始

### 方式一：直接打开
双击或使用现代浏览器（Chrome / Edge / Safari / Firefox）直接打开 [`index.html`](./index.html) 即可使用（本地脚本 `data/k12_poems.js` 支持 `file://` 协议直接加载，无跨域限制）。

### 方式二：本地静态服务运行
```bash
python3 -m http.server 8080
```
随后在浏览器访问 `http://localhost:8080/`。

## 快捷键说明

| 快捷键 | 功能 |
| :---: | :--- |
| `Space` | 播放 / 暂停（在输入框聚焦时自动禁用） |
| `←` / `→` | 切换当前筛选歌单的上一首 / 下一首诗词 |
| `1` ~ `5` | 快速切换到第 1 ~ 5 轮挖空模式 |
| `Esc` | 关闭「新增诗词」弹窗或退出搜索框聚焦 |

## JSON 词库格式与重新提取

### 导入 JSON 词库
点击侧边栏底部的 **「导入 JSON 词库」** 可批量追加诗词（自动按 `title + author` 去重并保存到 `localStorage`），支持以下结构：
- 诗词对象数组 `[...]`（与 [`data/k12_poems.json`](./data/k12_poems.json) 格式完全一致）
- 包含 `poems` 数组的对象 `{ "poems": [...] }`
- 单个诗词对象 `{ ... }`

```json
[
  {
    "id": "fengqiao",
    "title": "枫桥夜泊",
    "dynasty": "唐",
    "author": "张继",
    "category": "小学",
    "grade": 5,
    "tag": "五年级上",
    "lines": [
      "月落乌啼霜满天，",
      "江枫渔火对愁眠。",
      "姑苏城外寒山寺，",
      "夜半钟声到客船。"
    ]
  }
]
```

**字段说明**：
- `title`（必填）：诗词标题。
- `lines`（必填，三选一）：诗句数组；也兼容 `paragraphs`（字符串数组）或 `content`（按换行符 `\n` 分隔的纯文本）。
- `dynasty` / `author`（可选）：朝代与作者，默认填充为 `佚名`。
- `category`（可选）：支持 `小学`、`初中`、`高中`、`课外诗单`，不在此范围时自动归入 `课外诗单`。
- `grade` / `tag` / `type` / `id`（可选）：年级编号（1-12）、年级/分册标签、体裁与唯一标识。

### 重新从 `gushi_k12` 提取词库
如需基于本地的 `xuegushi/gushi_k12` 仓库重新生成词库文件，可运行：
```bash
python3 scripts/extract_k12.py --source /path/to/gushi_k12-main --out ./data
```

## 项目结构

```text
.
├── .github/
│   └── workflows/
│       └── deploy-cos.yml # GitHub Actions 自动同步部署至腾讯云 COS
├── index.html             # 主应用页面（HTML + CSS + Tailwind CDN + 播放器与 Web Audio 引擎）
├── data/
│   ├── k12_poems.js       # 234 首 K12 课内诗词数据脚本（供浏览器直接加载，兼容 file://）
│   ├── k12_poems.json     # 234 首 K12 课内诗词标准 JSON 数据集
│   └── samples/           # TR-505 真实鼓组采样（公有领域，详见 samples/LICENSE.md）
├── scripts/
│   └── extract_k12.py     # 从 xuegushi/gushi_k12 提取、清洗并规范断行的 Python 脚本
└── README.md              # 项目说明文档
```

## 自动部署到腾讯云 COS

项目已内置 GitHub Actions 工作流 [`.github/workflows/deploy-cos.yml`](./.github/workflows/deploy-cos.yml)，当 `index.html`、`data/**` 或工作流文件推送到 `main` / `master` 分支时，会自动将静态资源同步至腾讯云 COS 存储桶根目录（亦可在 Actions 页面手动触发 `workflow_dispatch`）。

### 配置步骤
在 GitHub 仓库进入 **Settings → Secrets and variables → Actions → New repository secret**，添加以下 4 个 Secret：

| Secret 名称 | 说明 | 示例 |
| :--- | :--- | :--- |
| `COS_SECRET_ID` | 腾讯云访问密钥 SecretId（建议创建仅限该桶读写权限的子账号） | `AKIDxxxxxxxx...` |
| `COS_SECRET_KEY` | 腾讯云访问密钥 SecretKey | `xxxxxxxx...` |
| `COS_BUCKET` | COS 存储桶名称（含 APPID 后缀） | `poem-beat-125xxxxxxx` |
| `COS_REGION` | COS 存储桶所属地域 | `ap-guangzhou` |

> **提示**：请确保 COS 存储桶已开启 **基础配置 → 静态网站**（索引文档设为 `index.html`），并在 **域名与传输管理 → 自定义源站域名** 中绑定你的访问域名（源站类型选择「静态网站」）。

## 技术栈与注意事项

- **技术栈**：原生 HTML5 / CSS3 / Vanilla JavaScript + Tailwind CSS (CDN) + Web Audio API + Python 3（离线数据提取脚本）。
- **网络依赖**：界面样式通过 `https://cdn.tailwindcss.com` 加载，首次打开需保持联网；如需完全离线运行，可将样式构建为本地 CSS 文件引入。
- **数据备份**：新增或导入的自定义诗词保存在当前浏览器 `localStorage` 中；如需跨设备迁移，点击侧边栏 **「导出当前 JSON」** 即可下载完整词库。
- **词库致谢**：K12 同步古诗词内容整理自开源项目 [xuegushi/gushi_k12](https://github.com/xuegushi/gushi_k12)。
- **采样致谢**：鼓组采样来自公有领域的 [Roland TR-505 采样包](https://oramics.github.io/sampled/DM/TR-505/)（progsounds 制作，经 [oramics/sampled](https://github.com/oramics/sampled) 分发）。
