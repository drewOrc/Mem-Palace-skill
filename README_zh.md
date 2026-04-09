# Memory Palace 記憶宮殿

> AI 助理的跨對話記憶系統。再也不用每次重新解釋。

**基於 [MemPalace](https://github.com/milla-jovovich/mempalace)，由 [Milla Jovovich](https://github.com/milla-jovovich) 和 [Ben Sigman](https://github.com/bensigman) 設計。** 他們提出的結構化 AI 記憶架構（wings、rooms、tunnels、ChromaDB wake-up 機制）是本專案的基礎。我們將其改寫為適用於 Claude Code 和 Cowork 的檔案式 skill。

**第一次使用？** 在瀏覽器打開 [`welcome.html`](welcome.html) 看互動式入門指南。

## 問題

你花了一小時跟 Claude 討論架構設計。下一次對話？它什麼都不記得。你得重新解釋一遍，浪費時間。

## 解決方案

Memory Palace 把對話重點存成結構化的檔案，AI 每次新對話開始時自動讀取：

```
memory/
├── PALACE.md                    # 大廳：全局狀態（~200 行，每次必讀）
├── wings/                       # 各主題的記憶翼（像大樓的樓層）
│   ├── 我的專案/
│   │   ├── 2026-04-08_API設計決策.md
│   │   └── 2026-04-10_跑分結果.md
│   └── 研究學習/
│       └── 2026-04-08_harness-engineering.md
└── tunnels/                     # 跨主題的概念連結（像秘密通道）
    └── routing-patterns.md
```

## 安裝

### 方式一：Cowork Plugin
從 [Releases](../../releases) 下載 `.skill` 檔，在 Cowork 中安裝。

### 方式二：使用統一 CLI
用 `palace` 指令進行所有操作：

```bash
# Clone 到你的專案的 skill 資料夾
git clone https://github.com/drewOrc/Mem-Palace-skill.git .claude/skills/memory-palace

# 初始化新 palace
cd /path/to/your/project
.claude/skills/memory-palace/palace init ./memory --wings paper1 paper2 research --name "My Project"

# 用統一 CLI 進行所有操作
.claude/skills/memory-palace/palace search ./memory "關鍵詞"
.claude/skills/memory-palace/palace health ./memory
.claude/skills/memory-palace/palace stats ./memory
.claude/skills/memory-palace/palace map ./memory
.claude/skills/memory-palace/palace archive ./memory --dry-run
```

或者把 skill 資料夾加到 PATH，使用更短的語法：
```bash
export PATH="/path/to/Mem-Palace-skill:$PATH"
palace init ./memory --wings project,research
palace search ./memory "關鍵詞"
```

### 方式三：只用結構
不裝 skill 也行。把 `example/` 複製到你的專案當 `memory/`，在 `CLAUDE.md` 加上記憶宮殿指引就好。

## 使用方式

| 你說什麼 | Claude 會做什麼 |
|---------|---------------|
| 「上次聊到什麼？」 | 讀取 palace，摘要最近活動 |
| 「存進 palace」 | 把今天重點寫進對應的 wing |
| 「show palace map」 | 生成 Mermaid 圖表，視覺化記憶結構 |
| 「palace stats」 | 顯示 token 數、筆記數、活動時間線 |
| 「export palace」 | 匯出成 Markdown 或 Obsidian 格式 |
| 「繼續做 XX」 | 自動載入相關 wing 的上下文 |

## CLI 指令參考

所有指令用 `palace <command>` 執行。用 `palace help` 查看所有選項。

| 指令 | 用途 |
|------|------|
| `palace init` | 建立新 palace 結構 |
| `palace search` | 全文搜尋筆記 |
| `palace health` | 驗證結構、找出過期筆記 |
| `palace stats` | 顯示 palace 指標（wings、筆記數、token 數） |
| `palace map` | 生成 Mermaid 視覺化圖表 |
| `palace archive` | 移動舊筆記到歸檔 |
| `palace export` | 匯出為 Markdown 或 Obsidian 格式 |
| `palace import` | 從對話紀錄匯入 |
| `palace autosave` | 切換自動存檔 hooks |

**注：** 你也可以直接執行 `scripts/` 中的單個腳本（例如 `python scripts/palace_search.py ./memory "query"`）。

## 功能

### 核心：讀寫記憶
- 新對話自動載入 palace
- 結構化筆記格式（核心內容 + 研究連結 + 引用）
- 自動更新 PALACE.md 的 hot cache 表格

### 自動存檔
記憶無需手動存檔指令就會自動保存。`palace_autosave.py` 整合對話 hooks，自動偵測重要發現並提交到 palace。這是相比手動記憶系統的關鍵優勢——即使你忘了說「存進 palace」，洞察也會被捕捉。

```bash
# Hooks 在對話結束時自動觸發
# 完全無需人工干預
```

### 歸檔
透過歸檔舊筆記讓 palace 保持精簡：

```bash
palace archive ./memory --older-than 90  # 天數
# 或先預覽變更
palace archive ./memory --older-than 90 --dry-run
```

陳舊筆記會被移動到 `memory/archive/`，但保留參考連結。

### Tunnel 自動建議
存檔新筆記時，Claude 主動建議跨 wing 連結。如果發現與多個 wing 相關，skill 會自動建立 tunnel 項目連結它們。這能發現意外的模式，避免知識孤島。

### Hall 分類
可選的 wing 內部子組織方式，用於管理擁擠的記憶空間。把相關筆記分組到「hall」（子目錄），同時保持相同的 PALACE.md 索引結構。

```
wings/我的專案/
├── hall_架構/
│   ├── 2026-04-08_api-設計.md
│   └── 2026-04-09_資料庫-schema.md
└── hall_佈署/
    └── 2026-04-10_ci-cd-pipeline.md
```

### 視覺化
```bash
palace map ./memory
# 產出：palace_map.mermaid + palace_map.html
```

### 統計
```bash
palace stats ./memory
```

### 搜尋
全文搜尋所有筆記並顯示上下文：

```bash
palace search ./memory "搜尋關鍵詞"
# 顯示符合的筆記與周邊內容
```

### 健康檢查
驗證 palace 結構，找出過期筆記或孤立的 tunnel：

```bash
palace health ./memory
# 回報問題和維護建議
```

### 匯入 / 匯出
```bash
# 匯出到 Obsidian
palace export ./memory --format obsidian --output ./my-vault

# 從 Claude/ChatGPT 對話匯入
palace import transcript.json ./memory --wing my-project --dry-run
```
(使用 `--dry-run` 預覽變更，再決定要不要提交)

## 專案結構

```
memory-palace/
├── palace               # 統一 CLI 進入點（可執行檔）
├── SKILL.md            # Skill 定義（Claude 的指引）
├── scripts/
│   ├── __init__.py
│   ├── palace_utils.py  # 共用工具模組
│   ├── palace_map.py    # Mermaid 視覺化產生器
│   ├── palace_stats.py  # 統計分析
│   ├── palace_search.py # 全文搜尋與上下文顯示
│   ├── palace_health.py # 驗證結構、找過期筆記
│   ├── palace_init.py   # 建立新 palace
│   ├── palace_export.py # 匯出成 Markdown/Obsidian
│   ├── palace_import.py # 從對話紀錄匯入
│   ├── palace_autosave.py # 自動偵測存檔（關鍵差異化優勢）
│   ├── palace_archive.py  # 歸檔舊筆記讓 palace 精簡
│   └── test_palace.py   # 所有腳本的單元測試
├── hooks/
│   └── README.md        # 自動存檔 hooks 整合指南
├── example/             # 範例 palace，可複製到你的專案
│   └── memory/
│       ├── PALACE.md
│       ├── wings/...
│       └── tunnels/...
├── README.md
└── README_zh.md         # 中文文件
```

**注：** 你也可以直接執行 `scripts/` 中的單個腳本（例如 `python scripts/palace_search.py ./memory "query"`），但建議使用統一的 `palace` CLI 取得更好的便利性。

## 技術原理

Memory Palace 本質上是 **context engineering** 的實踐。靈感來自 [MemPalace](https://github.com/milla-jovovich/mempalace) 的核心發現：不需要向量資料庫就能做有效的 AI 記憶。結構化的檔案層級 + metadata filtering 就能達到大部分效果，而且幾乎零成本。

Hot cache 模式（PALACE.md）模仿 MemPalace 的 wake-up 機制：載入 ~200 行恢復 AI 狀態，需要細節時再去讀具體的 wing 筆記。

## 需求

- Python 3.8+（腳本用，只用標準庫）
- Claude Code 或 Cowork
- 不需要外部套件。不需要 API key。全部本地運行。

## 貢獻

歡迎提 PR！一些想法：

- [x] 自動偵測何時該存檔（不用等使用者說「存進 palace」） — `palace_autosave.py` 已上線
- [x] 搜尋筆記 — `palace_search.py` 已上線
- [x] 健康檢查 — `palace_health.py` 驗證結構
- [x] 初始化新 palace — `palace_init.py` 從 CLI 建立
- [ ] Web UI dashboard 瀏覽 palace
- [ ] Git 整合（自動 commit palace 變更）
- [ ] 支援圖片 / PDF 筆記
- [ ] VS Code 擴充套件
- [ ] 支援其他 AI 助理（Cursor、Copilot）
- [ ] ChromaDB 語意搜尋（選擇性增強功能）

## 授權

MIT

## 致謝

本專案的核心設計來自：

- **[MemPalace](https://github.com/milla-jovovich/mempalace) by [Milla Jovovich](https://github.com/milla-jovovich) & [Ben Sigman](https://github.com/bensigman)** — 原始的 Memory Palace AI 記憶架構。Wings/rooms/tunnels 的組織方式、ChromaDB 向量檢索、以及 wake-up 機制（用 ~170 tokens 恢復 agent 狀態）都是他們的設計。本專案將其改為純檔案式架構，適配 Claude Code 和 Cowork。推薦去給他們的 repo 按星。
- [Harness Engineering](https://martinfowler.com/articles/harness-engineering.html) 和 [Context Engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) 概念
