# Memory Palace 記憶宮殿

> AI 助理的跨對話記憶系統。再也不用每次重新解釋。

**基於 [MemPalace](https://github.com/milla-jovovich/mempalace)，由 [Milla Jovovich](https://github.com/milla-jovovich) 和 [Ben Sigman](https://github.com/bensigman) 設計。** 他們提出的結構化 AI 記憶架構（wings、rooms、tunnels、ChromaDB wake-up 機制）是本專案的基礎。我們將其改寫為適用於 Claude Code 和 Cowork 的檔案式 skill。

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

### 方式二：Claude Code
```bash
git clone https://github.com/drewOrc/Mem-Palace-skill.git .claude/skills/memory-palace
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

## 功能

### 核心：讀寫記憶
- 新對話自動載入 palace
- 結構化筆記格式（核心內容 + 研究連結 + 引用）
- 自動更新 PALACE.md 的 hot cache 表格

### 視覺化
```bash
python scripts/palace_map.py ./memory
# 產出：palace_map.mermaid + palace_map.html
```

### 統計
```bash
python scripts/palace_stats.py ./memory
```

### 匯入 / 匯出
```bash
# 匯出到 Obsidian
python scripts/palace_export.py ./memory --format obsidian --output ./my-vault

# 從 Claude/ChatGPT 對話匯入
python scripts/palace_import.py transcript.json ./memory --wing my-project
```

## 技術原理

Memory Palace 本質上是 **context engineering** 的實踐。靈感來自 [MemPalace](https://github.com/milla-jovovich/mempalace) 的核心發現：不需要向量資料庫就能做有效的 AI 記憶。結構化的檔案層級 + metadata filtering 就能達到大部分效果，而且幾乎零成本。

Hot cache 模式（PALACE.md）模仿 MemPalace 的 wake-up 機制：載入 ~200 行恢復 AI 狀態，需要細節時再去讀具體的 wing 筆記。

## 需求

- Python 3.8+（腳本用，只用標準庫）
- Claude Code 或 Cowork
- 不需要外部套件。不需要 API key。全部本地運行。

## 授權

MIT

## 致謝

本專案的核心設計來自：

- **[MemPalace](https://github.com/milla-jovovich/mempalace) by [Milla Jovovich](https://github.com/milla-jovovich) & [Ben Sigman](https://github.com/bensigman)** — 原始的 Memory Palace AI 記憶架構。Wings/rooms/tunnels 的組織方式、ChromaDB 向量檢索、以及 wake-up 機制（用 ~170 tokens 恢復 agent 狀態）都是他們的設計。本專案將其改為純檔案式架構，適配 Claude Code 和 Cowork。推薦去給他們的 repo 按星。
- [Harness Engineering](https://martinfowler.com/articles/harness-engineering.html) 和 [Context Engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) 概念
