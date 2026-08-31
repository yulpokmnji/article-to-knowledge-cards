# make-knowledge-cards

把一篇文本或文章提炼成结构化知识卡片，用于复习、背诵、理解或分享。

## 项目解决什么问题

阅读或整理长文时，人很难快速抓住真正重要的知识点，也不方便事后复习。`make-knowledge-cards` 把一篇粘贴的文章或本地 Markdown/TXT 文件自动提炼成**知识卡片**，每张卡片只讲一个知识点，省去手动摘抄与归纳的工作，方便用于记忆、自测和分享。

它严格做到：

- 只提取真正重要的知识，一张卡片只讲一个知识点
- 删除重复内容，忠于原文，**不编造原文没有的信息**
- 信息不足时如实减少卡片数量，**不强行凑到 5 张**

## 主要功能

- 接收**粘贴的文本**或**本地 `.md` / `.txt` 文件**作为输入
- 输出 5~8 张知识卡片，每张包含：
  - **标题**：一个知识点的高度概括
  - **核心知识**：一句话讲清这个知识点
  - **简明解释**：2~3 句平实解释（是什么 / 为什么 / 怎么用）
  - **例子 / 自测**：一个具体例子，或一道附答案的自测问题
- 自动合并重复内容、按重要性排序、忠于原文不编造
- 支持中英文输出（与原文语言一致，也可按用户要求切换）

暂不支持：网页抓取、PDF、Anki 和图形界面。

## 安装方法

本仓库是一个 Skill（技能），目录结构如下：

```
skills/make-knowledge-cards/
├── SKILL.md              # 通用技能定义（opencode / Claude 等）
└── agents/
    └── openai.yaml       # OpenAI / Codex 平台配置
quick_validate.py         # 结构校验脚本（无第三方依赖）
```

### opencode

将 `skills/make-knowledge-cards` 复制到项目或全局的 skills 目录即可：

```bash
# 项目级
mkdir -p .opencode/skills
cp -r skills/make-knowledge-cards .opencode/skills/

# 或全局
cp -r skills/make-knowledge-cards ~/.config/opencode/skills/
```

也可以不改动目录，直接在 `opencode.json` 里声明扫描路径：

```json
{
  "$schema": "https://opencode.ai/config.json",
  "skills": {
    "paths": ["./skills"]
  }
}
```

### OpenAI / Codex

`skills/make-knowledge-cards/agents/openai.yaml` 是面向 OpenAI / Codex 平台的技能配置，按对应平台的 skills 目录约定放置即可。

安装后请**重启对应的 Agent**，使其重新加载技能。

## 使用方法

1. 确认技能已挂载到所用 Agent 的 skills 目录。
2. 触发方式二选一：
   - 直接在对话中**粘贴文章**，并说「帮我做知识卡片」；
   - 或提供一个**本地 `.md` / `.txt` 文件路径**，要求转换成知识卡片。

### 校验技能结构

```bash
python quick_validate.py
```

输出 `RESULT: PASS` 表示技能结构正确。

## 输入输出示例

### 输入

粘贴文本：

> 番茄工作法把工作时间划分为 25 分钟一个的“番茄钟”，每完成一个番茄钟休息 5 分钟，连续完成 4 个后休息 15~30 分钟……

或提供文件路径：`/path/to/article.md`、`/path/to/notes.txt`。

### 输出

```markdown
### 卡片 1：番茄钟的定义

**核心知识**：一个“番茄钟”是 25 分钟的专注工作单元。

**简明解释**：把工作时间切成固定 25 分钟的小段，便于专注与计时。

**例子 / 自测**：设定 25 分钟计时器只做一件事，铃声响起即完成一个番茄钟。

### 卡片 2：番茄工作法的休息节奏

**核心知识**：每完成 1 个番茄钟休息 5 分钟，连续完成 4 个后休息 15~30 分钟。

**简明解释**：短休息恢复精力，长休息避免长时间高强度工作带来的疲劳。

**例子 / 自测**：连续完成 4 个番茄钟后，应休息多久？（答案：15~30 分钟。）
```

> 信息不足时可能输出少于 5 张卡片，这是符合预期的行为。
