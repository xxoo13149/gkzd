# 公考作战台 · 设计说明（DESIGN.md）

依据 `lsf-website-design` v34 制作：无指定主参考网址 → 五站调研后进入 A 风格参考路径，由当前对话主 Agent 直接制作一套。本文件是本次实现与评审的依据。

## Overview

**核心记忆点：一格一天。** 从开卷日（2026-11-02，知识库《规划 v4》S1 起点）到考试日（2027-11-28 国考笔试，周日 anchor），每天是一格；留过学习痕迹的日子被墨绿填满并留一枚朱红勾，今天这一格亮起朱红流动边界，还没到的日子是虚线空框。打开页面第一眼看到的不是一句口号，而是「自己已经铺了多少格、还剩多少空格」。**2026-11-28 起同一记忆点向下延续**：知识库《规划 v6》把本期定为 90 天全科收尾，规划区是一面 90 格的周期墙（13 周 × 7 天，一行一周），每格写当天主讲课。

- **为什么属于这个产品**：这是私人备考工作台，内容按天累积。倒计时与学习痕迹本来就是同一件事的两面，格子把两者合成一个对象；换成任何别的产品都不成立。
- **怎样被感受到并延续**：首屏是格历墙；勾选今日任务会点亮今天那一格；点任意一格打开那一天的痕迹；下方时间轴按同一套「逐日推进」逻辑排 D-60 → D-Day；痕迹流按日期倒序，与格子里已填的日期一一对应。
- **怎样实际成立**：CSS Grid + DOM 格子由 `traces.js` 的真实日期数据驱动，不是背景图；触屏点击与键盘 Enter/Space 等价；`prefers-reduced-motion` 下取消流动光与逐格铺开，格子状态仍完整可读。

## 五站调研（实际打开，2026-11-11）

证据：`.lsf/research/*-fold.png`、`*-scroll.png`、`observations.json`、`observations-more.json`。失败候选如实记录，不以站名凑数。

| 网站与证据 | 记忆点及产品关系 | 如何做成 | 本项目取舍 |
|---|---|---|---|
| [Habitica](https://habitica.com/) 截图 habitica-fold/scroll | 把每日习惯变成可累积的角色与奖励，动力来自「不想断」 | 任务清单 + 连续完成态 + 游戏化反馈 | 学「每天有可见状态」，**不学**游戏化装饰、头像、升级弹窗；动力由格子自己承担 |
| [Streaks](https://streaksapp.com/) 截图 streaks-fold/scroll | 连胜天数是最强提醒，断一天就归零 | 每天完成任务 → 链条增长，界面直接显示链长 | 学「连续可视」，改成**不惩罚式**：断掉的日子留白，不归零、不显示责备文案 |
| [Linear](https://linear.app/) 截图 linear-fold/scroll | 周期与进度是工作状态本身，不是营销图 | 密集但克制的表格/状态条，信息密度高于装饰 | 学「状态即界面」，工作台用细线表格与格子而非卡片堆；不学其深色渐变 hero |
| [Readwise](https://www.readwise.io/) 截图 readwise-fold/scroll | 每日复习把旧内容重新推到眼前 | 间隔重复 + 每日一批高亮 | 学「每天翻旧痕迹」，痕迹流按日回看；不学其营销落地页结构 |
| [Duolingo](https://www.duolingo.com/) 截图 duolingo-fold/scroll | 连胜（streak）是打开 App 的第一动力 | 首屏给连续天数与今日任务 | 学「打开就看到连续记录」，但把天数放进格子，不做大数字＋吉祥物 |
| [Toggl Track](https://toggl.com/track/) 截图 toggl-fold/scroll | 逐日累计时间，记录本身就是成果 | 时间条目列表 + 汇总 | 学「累计题量/分钟由记录自动汇总」，不做计时器 |
| [Notion](https://www.notion.so/) 截图 notion-fold/scroll | 一个人也能拥有可改、可查的工作台 | 数据库视图 + 就地编辑 | 学「就地记一笔、筛选搜索」，不学其通用块编辑器外观 |
| [Are.na](https://www.are.na/) 截图 arena-fold/scroll | 网格块本身就是收集痕迹的形状 | 等距网格陈列，块比文字先被看到 | 学「网格作为内容容器」，定为本项目的主构图 |

超时未取得证据：Beeminder、github.com（不计入合格数量）。合格 8 站，满足至少 5 站。

## Colors

固定档位，不用流体字号，不照抄任何参考站数值。

| 令牌 | 值 | 用途 |
|---|---|---|
| `--bg` | `#E9ECEB` 冷灰白 | 页面底，**刻意不是米色**（避开反套路 A1） |
| `--surface` | `#F4F6F5` | 表格/格历面板 |
| `--ink` | `#16211E` 墨绿黑 | 正文与标题 |
| `--green` | `#17463A` | 已留痕的格子、主按钮、深色段 |
| `--red` | `#C0392B` | 仅用于「今天」「红笔批注」「勾」；不是全站强调色（避开 A2） |
| `--line` | `rgba(22,33,30,.14)` | 细线表格与格子边界 |

## Typography

- 标题与正文统一 **无衬线**（`system-ui / Noto Sans CJK SC / PingFang SC`），不用衬线标题（避开 A1）；数字与日期用等宽 `ui-monospace`。
- 工具类界面用**固定字号档位**，不用 `clamp()` 流体字号。
- 短文本（标题、按钮、标签、格子提示）：`word-break: keep-all` + `Intl.Segmenter('zh',{granularity:'word'})` 插 `<wbr>` + `text-wrap: balance`；正文 `text-wrap: pretty`。这是对官方 `check-text-wrap` 报出 7 处断行的直接修法，不是加宽容器。
- 标题、导航、按钮、标签行末不加标点。

## Layout

- 主构图是**格历墙**：7 列周历网格，每格固定宽高比，边界由细线给出；不是悬浮卡片。
- 全站共用少数几条对齐线（左边缘统一 `wrap` 左线），带 padding 的容器内部文字用统一内边距，避免官方 `check-alignment` 报出的 1–6px 偏差。
- 375 / 768 / 1440 三档：格历在手机上改为 7 列小格仍完整可见，痕迹流由双列改单列。

## Elevation & Depth / Shapes

- 零渐变、零装饰光球、零玻璃拟态；深度由 1px 细线与实心色块区分。
- 圆角 2px（≤8px），不做 SaaS 卡片阴影。
- 「今天」这一格用 **Border Beam** 式流动边界（细线光沿边框走），是全站唯一循环动效，理由：它标记的是唯一需要行动的那一格。

## Components

| 组件 | 状态与交互 | 来源 / 适配 |
|---|---|---|
| 格历格子 | 已留痕 / 今天 / 未来 / hover / focus / 点击 | CSS Grid + 数据驱动；Are.na 网格陈列方法迁移 |
| 今日任务行 | 未做 / 已做（红笔划线）/ 按压反馈 | shadcn/ui 表单状态模式（MIT）适配原生 DOM |
| 记一笔 / 改日期弹层 | 进出场、焦点回到触发处、Esc 关闭、遮罩点击 | shadcn/ui Dialog 焦点管理（MIT）适配原生 dialog 语义 |
| 那一天抽屉 | 滑入 / 滑出 / 内容切换 | Transitions.dev dropdown-morph 的形变思路，改为侧滑 |
| 痕迹卡展开 | 折叠形变、状态过渡 | 同上 |
| 数字滚动 | 从 0 到真实值，GSAP tween | React Bits 计数动效思路 + GSAP 实现 |
| 月份翻页条 | 上一月 / 下一月 / 回到今天 / 边界禁用 / 键盘与轻扫 | `.cal-panel` 内一行细线控件，Lucide `chevron-left` / `chevron-right` / `rotate-ccw`，沿用 `.tbtn` 状态语言 |
| 90 天周期墙（v6） | 留痕 / 今天 / 未到 / 整卷 / 块首日 / 期末周 / 点块聚焦 / 点格开抽屉 | `.cal-panel` 同款细线面板；格子状态类与月历一致，整卷上沿 3px 墨绿线、块首日左侧 3px 墨绿线 |
| 今日档位切换（v6） | 好状态 / 普通 / 保底，三选一，按日保存 | 细线分段控件 `.tiers`（`aria-pressed`），选中反色，无位移无阴影 |
| 课程总账 / 本期目标（v6） | 只读细线表格，进度条进入视口后展开 | `.ptable`，数字用 `--mono` |
| 限时练得分率轨道（v6） | 点 = 一次带得分的限时记录，≥80% 实心、未到空心 | 折线 + 点，`vector-effect: non-scaling-stroke`；80% 线取自 v6 目标 4 |
| 章节编排 / 滚动手感 | ScrollTrigger + Lenis | 开源真实源码，本地 vendor |

**组件复用记录（≥5，均实际落地）**：① GSAP + ScrollTrigger（章节编排、格子 stagger）② Lenis（滚动手感）③ Lucide（开源图标，无手写 SVG）④ shadcn/ui Dialog/Sheet 焦点与状态模式（MIT）⑤ Libraries.dev Border Beam 流动边界（MIT）⑥ Transitions.dev 折叠形变 ⑦ Intl.Segmenter + `<wbr>` 中文断行组件（MDN / 本技能排版细节）。来源与许可见 `references/component-bookmarks.json`；本次未逐个复制上游视觉，按机制适配。

## 动效清单（GSAP 负责编排，不冒充场景渲染）

| 动效 | 帮助理解什么 | 实现 |
|---|---|---|
| 逐日铺开 | 格历是「按天累积」的 | GSAP stagger timeline，仅一次 |
| 今天流动边界 | 哪格需要今天行动 | CSS @keyframes，可被 reduced-motion 关闭 |
| 勾选任务 → 点亮今天 | 操作与格子状态是同一件事 | GSAP tween + 状态写入 |
| 弹层/抽屉进出场 | 视图层级变化 | transform + opacity，禁用 scale(0) 与 ease-in |
| 按压反馈 | 可点 | `:active` 轻微缩放，无 hover 上浮、无 hover 图标运动 |
| 痕迹卡展开 | 内容展开关系 | 高度/形变过渡 |
| 月份切换 | 翻到前一月 / 后一月，表达视图方向 | GSAP fromTo 方向性短位移 ≤ .6s，reduced-motion 跳过 |
| 数字滚动 | 数值来自真实记录 | GSAP |
| 周期墙逐格铺开 | 本期是一格一格走过去的 | GSAP stagger，总时长恒定 ≤ .5s，仅一次 |
| 课程进度条展开 | 已学 / 总讲的真实比例 | GSAP + ScrollTrigger（进入视口一次） |
| 得分率轨道描线 | 分数是按日期形成的 | GSAP stroke-dashoffset + 点 stagger |
| 档位切换 | 同一天的三种过法 | 列表短位移 ≤ .3s，无整页淡入 |

**核心表现技术**：DOM + CSS Grid + GSAP 属性驱动。工具型工作台的真实机制就是数据驱动的 DOM 状态，不使用 WebGL/Three.js，也不以图片位移或通用淡入冒充。

## 反套路避让（对照 `references/反套路清单.md`）

| 条目 | 上一版命中 | 本版处理 |
|---|---|---|
| A1 米色底＋衬线标题＋陶土红 | 命中 | 冷灰白底、无衬线标题、墨绿主色 |
| A2 近黑底＋单一朱红 | 命中 | 首屏浅色格历，朱红只给今天与批注 |
| A5 全大写眉标／编号 01 02／等宽小标签 | 命中 | 去掉 eyebrow 与章节编号，改用真实字段名 |
| A8 内容上方多余眉标 | 命中 | 删除 |
| A9 非序列内容编号 | 命中 | 删除 |
| A10 每区块淡入上滑 | 命中 | 删除 reveal，改为真实状态过渡 |
| A11 每张卡片 hover | 命中 | 仅可操作元素给状态反馈 |
| A12 首屏大数字＋小标签＋渐变 | 命中 | 首屏主视觉改为格历墙，倒计时是一行状态文字 |
| A4 / B1 / B4 SaaS 卡片堆叠、左右分栏卡片 hero | 命中 | 细线表格与网格，零阴影 |
| M0 页面死板 | 部分 | 补按压、状态过渡、进出场 |

保留例外的理由：细线分隔与零圆角是**表格类工作台**的最优解（内容按天成行成列），不是硬凹编辑感；已写在 Layout。

## 文案来源与如实缺项

- 站内文案全部为 **用户 ima 知识库《公考之道 · 行动纲要》原文**（打气语、铁律、顺序、复盘动作、一页纸）或功能性字段标签；主 Agent 未新写标语、说明文案。
- **Gemini 文案链路未执行**：`lsf-ai-agent` 未安装，Google AI Studio 浏览器入口不可用；按 skill 要求不自动切 API、不由主 Agent 冒写，故本次沿用知识库原文并在交付中标注缺项。
- 独立文案审核（page 模式）、Ego Lite 现场取证、Gemini/Claude 评分如不可用，均按独立评审入口如实记录。

## Do's and Don'ts

- Do：格子状态永远来自 `traces.js` / localStorage 的真实日期；新增痕迹后格历、统计、筛选同步更新。
- Don't：不加大数字标语、不加游戏化惩罚、不把断掉的日子标红责备、不加卡片 hover 上浮、不用手写 SVG 图标。

## 后续改动约定（自动沿用，无需每次重述）

- 任何针对本工作台的修改，先加载 `lsf-website-design` skill（`/root/.codebuddy/skills/lsf-website-design/`），以本文件与 `.lsf/target.md` 为设计依据。局部增补不走整站 A 侦察流程，但必须遵守上面的反套路表、组件复用，并跑官方核验：`check-text-wrap`、`check-icons`、`check-copy --style-only`、`check-transitions`。
- 数据分三层：`traces.js` 是文件级种子（IMA 同步写入）；`localStorage` 的 `gk:traces` 是页面内「记一笔」的个人数据；`gk:deletedTraces` 是被删痕迹的 id 黑名单（种子痕迹靠它屏蔽，刷新不会复活）。三者由 `allTraces()` 合并，格历、统计、筛选、痕迹流永远同源。删除是就地两段式确认 + 撤销，撤销按来源分别还原。
- `index.html` 内含**静态兜底**（不执行 JS 的预览通道也能看到完整页面）。凡改动由 JS 渲染的容器，改完必须重新导出真实 DOM 并刷新兜底，否则预览与线上不一致。导出一律走 `sync_ima.py` 的 `replace_container()`（同名标签配平）＋发版前 `data-day` 洁净度断言；**曾因非贪婪正则在 `#calGrid` 内第一个 `</div>` 处截断，每次发版把一整份 42 格追加到容器外、累积 8 份不受 grid 约束的裸格，窄屏下竖排成单列并撑出大片空白——已修复，禁止改回简单正则**。
- 图标只用 Lucide（`data-lucide`），禁止手写 SVG；禁用 hover 上浮与 hover 图标运动；标题、导航、按钮、标签行末不加标点。
- **格历布局四层保障（2026-11-11 修复「改考试日后格历塌成竖排单列」）**：① `index.html` 的 `<style id="grid-fallback">` 用 ID 选择器内联 `#calGrid{display:grid;grid-template-columns:repeat(7,1fr);gap:1px}`，外部 CSS 缓存/失效也不塌；② `styles.css` 的 `.cal-grid` / `.cal-weekhead` 先写 `repeat(7,1fr)` 再由 `repeat(7,minmax(0,1fr))` 覆盖，兼容不认 `minmax()` 的旧 WebView；③ `app.js` 的 `ensureGrid()` 在每次 `renderCalendar()` 后检测 computed display/列数，异常则 inline 强制回 7 列；④ 本地资源带 `?v=<内容hash>`，由 `sync_ima.py` 的 `bump_versions()` 每次发版自动刷新，破 App 缓存。**改动这几处时必须一起回归：CSS 拦截/删 `.cal-grid`/喂旧版 CSS 三种故障注入下仍须 7 列**。
- **零子资源单文件部署（2026-11-11 真正根因，永久约束）**：发布平台分享链接靠根 URL 的 `sharecode` 种下 `Set-Cookie: __wb_rsc=...; SameSite=None; Secure; HttpOnly`，之后所有子资源（`styles.css` / `*.js` / `assets/vendor/*`）必须带该 cookie 才放行，否则返回 **403「链接不完整」**。iPad Safari(ITP) 与多数移动 WebView 拦截这类第三方 cookie → CSS/JS 全部加载失败 → 页面只剩 HTML 骨架、格历塌成竖排单列；桌面浏览器与自动化验证因正常回传 cookie 一直「全绿」，导致此前几轮误判为已修复。**解法：`build.py` 把 CSS 与 7 个 JS 全部内联，部署目录只放一个零子资源 `index.html`**，页面不发出任何非文档请求。源目录 `/workspace/gkzd/` 保留结构化文件供维护与定时任务改 `traces.js`；禁止手工改部署目录，禁止退回多文件版。回归判据：真实浏览器里页面请求总数 = 1、把全部非文档请求 403 掉仍完整、iPad/Android 模拟无 cookie 下「改考试日」仍 7 列。
- **规划 v6 适配（2026-11-28，知识库规划改版：「个人备考规划 v6·90天全科收尾」，v4 已标作废）**：
  - **长线锚点不变**：首屏倒计时与月历区间仍是 2027-11-28 国考、开卷 2026-11-02。v6 的 90 天（2026-11-28 → 2027-02-25）是「六门课 87 讲全部收尾」的本期，不是考试，所以两层并存：国考管倒计时，周期墙管本期节奏。
  - **数据都在 `config.js` 的 `cycle`**：`blocks`（块 A/B/C 与讲数）、`ramp`（爬坡曲线）、`exams`（整卷 4 次）、`courses`（课程总账）、`tiers`（三档）、`lectures`（主讲课次段）、`extra`（块 A 穿插讲的具体日期）、`goals`（6 条目标）、`weekPlan`（任务文案）。**全部取知识库原文，不推算、不补写**。`milestones` 改为 v6 排期的**绝对日期**（`{id, date, block, label, desc}`），不再按「距考试 N 天」推算；旧的 S1–S5 节点与 `d` 字段已移除。
  - **周期墙**：90 格 = 13 行 × 7 列，**按 v6 周次分行（周六起，W1 = 11/28–12/04）**，这样爬坡曲线与整卷日精确落在行和格上；列头「六 日 一 二 三 四 五」。每格写当天主讲课：整卷 ＞ 期末 / 补讲缓冲 / A4 收口 ＞ 主讲（周六一律 ×2，「周末双讲」段周日也 ×2）＋ 穿插讲。375 窄屏退成单字简称（`data-s`）。点格复用「那一天」抽屉；块图例点一下只留该块（键盘可达，再点取消）。状态行四段：周期第 N / 90 天、已过与留痕、本周目标（爬坡）、整卷 N / 4。
  - **今日清单按日生成**（`planFor(date)`）：不再用写死的四件事。规则取 v6 周节奏模板：周一至周五中午数量 15 题 + 晚上 1 讲 + 隔天半组练 + 睡前 10 分，周三附申论、周五附科学推理；周六 2 讲 + 1 组练 + 20 分钟复盘；周日 1 讲 + 补漏 + 申论；整卷日只排整卷与记录口径；期末块（01/01–01/24）中午数量照旧 + 晚上 20 分钟软件练 + 每周 3 讲；补讲缓冲 / A4 收口各有清单。**三档切换**（好状态 / 普通 / 保底）按日存 `gk:tier:<date>`，默认普通；清单全划掉仍自动留痕，取消可逆。周期外显示空态，不套 v6 模板。
  - **两条落地推断（知识库没写死，可推翻）**：① 第 1 周不排软件练（第 1 周 1.2–1.5h 容不下），第 2 周起加半组练；② 「隔天半组练」按周期第几天的奇偶取，期末块每周 3 讲按周一/周五科学推理、周三申论摊开。
  - **分数轨道已移除**：v6 明写「仍然不设分数线、不刷模拟题、不看排名」，原「目标 75 分」与它冲突。改为**限时练得分率轨道**：取痕迹里带得分且训练类型为限时真题 / 套卷 / 诊断基线的最近 8 次，80% 参考线取自目标 4（连续 3 次 ≥80%）。
  - **标签体系对齐六门课**：`taxonomy.topics` = 资料分析 / 判断推理 / 数量关系 / 言语理解 / 申论 / 科学推理 / 全卷综合（申论、科学推理为 v6 新增课程）。
  - **锦囊与语录**：`quickRefs` 前四组换成 v6 的止损线、改方向的证据、计时口径、每月三问（原文），后四组 v4 的铁律 / 顺序 / 复盘 / 一页纸保留；`quotes` 头部加 8 条 v6 原句。
  - **静态兜底**：`IDS` 加入 `taskTitle / tiers / taskFoot / cycStatus / cycleBlocks / cycBudget / cycleGrid / nextBlock / scoreTrack / courseTable / goalTable`；`data-day` 洁净度断言改为「月历 + 周期墙」两处之和；导出前先滚到底，否则课程进度条会被导成 0%。
  - 回归判据：90 格 13 行 8 列、期末周 4 行、整卷 4 格、块首日 3 格、爬坡 W1/W2 标签、三档切换项数、全勾后两面墙同亮且可逆、375 与 820 无横向溢出。
- **考试锚点与阶段节点（2026-11-18 修正「规划全错、文字一成不变」；其中 S1–S5 节点已被上方 v6 适配取代，仅国考锚点与开卷日仍有效）**：考试默认 `2027-11-28T09:00`（2028 年度国考笔试，用户确认 27 年考；知识库 v4 虽写广东事业编 2028.3，但用户明确以国考为主锚点，依用户口径），`start=2026-11-02`。`milestones` 不用「考前 60/30/14 天」冲刺节奏，改为知识库《规划 v4》真实阶段的绝对日期锚到 D 值：D-391 S1 开卷(11.02) / D-329 S1 收官(01.03) / D-307 S2 套卷为主(01.25) / D-272 S3 弱项专项(03.01) / D-150 S4 每天一套(07.01) / D-88 S5 选岗冲刺(09.01) / D-0 上场(11.28)；节点文案全部为知识库原文，改考试日整条仍按 D 值重排。`examCfg()` 的非法日期兜底同步改为 2027-11-28 / 2026-11-02。
- **双维度标签体系（2026-11-18 修正「标签按行为动作分、没意义」）**：一条痕迹 = 一个 `topic`（板块：资料分析 / 数量关系 / 言语理解 / 判断推理 / 常识判断 / 政治理论 / 公基 / 全卷综合，可往后加）＋一个 `kind`（训练类型：限时真题 / 套卷 / 专项练习 / 听课 / 复盘 / 诊断基线 / 随手记）。原来单一 `type`（刷题/听课/装工具/用工具…）混合了行为与工具状态、无法按模块归类，已废弃仅留作兼容。分类清单在 `config.js` 的 `taxonomy`，表单、筛选、导出共用。`renderFilters()` 生成「全部 + 板块(chip 实线) + 训练类型(chip 虚线)」，`filter` 用 `topic:值` / `kind:值` 前缀区分维度；卡片顶部板块墨绿实心、训练类型朱红描边双标签。`traceTopic()`/`traceKind()` 兼容只有旧 type 的 localStorage 数据（旧 type 一律归到「全卷综合」板块）。`sync_ima.py` 的 FIELDS 与 to_js_obj 已加 topic/kind，任务指令同步按板块+训练类型归类；源站未明确归类的字段留 null，不臆造。回归判据：9 条痕迹筛选按板块/训练类型均生效、限时真题可单独筛出 11-13 那条、表单写入新字段、IMA 同步不丢字段。
- **打气语洗牌轮播（同日修复「刷新来来回回都是那几句」）**：`quotes` 从 8 条扩到 30 条，全部知识库原文。弃用「日期取模 + 随机跳 1~3」算法（池子小 + 取模导致每天固定、连点多重复）；改 `reshuffleQuote()` 洗牌袋：`initQuote()` 每次进页面重洗并从随机位置取，点「换一句」按袋序 `pop()`，一轮 30 条走完不重复，换新轮时首句避开上一句。回归判据：连点 11 句 unique=11、刷新 5 次起点 unique=5。
- 格历防御性约束（**2026-11-11 改为按月分页**）：格历不再按「开卷日→考试日」连续铺整面墙，而是 `renderCalendar()` 按 `viewMonth` 渲染**单月**，固定 7 列 × 5~6 行、最多 42 格，备考跨度再长也不会撑爆页面；`monthStep()` 把可翻范围限制在 2000-01 ~ 2100-12，边界按钮 `disabled`。备考区间（`EX.start` ~ `EX.date`）外的日期加 `cell--outside` 弱化但仍可点开查看 / 补记，不制造假状态。`examCfg()` 对非法日期回退默认、开卷日不得晚于考试日仍然有效；逐格淡入总 stagger 恒定 ≤ .5s，翻页另用 `animateMonth()` 的方向性短位移（≤ .6s），`prefers-reduced-motion` 下跳过。
- **月份翻页组件（2026-11-11 新增，沿用本文件设计系统）**：`.cal-nav` 是 `.cal-panel` 内的一行细线控件——上一月 / 月份标题＋本月留痕数 / 下一月 / 回到今天；固定字号、细线、`--mono` 数字、零阴影零渐变、圆角 2px，不是悬浮卡片，不新增首屏大数字。交互三通道等价：按钮点击（`#calNav` 事件委托）、键盘 `←` `→`（输入框聚焦或弹层打开时不抢键）、触屏左右轻扫（水平位移 > 48px 且纵向 < 40px 才触发，不抢纵向滚动）。改考试日或用回默认时 `viewMonth` 归零，回到今天所在月。图标沿用 Lucide `chevron-left` / `chevron-right` / `rotate-ccw`，无 hover 上浮、无 hover 图标位移；月份标题与按钮文案行末不加标点。
- 静态兜底：`sync_ima.py` 的 `IDS` 增加 `calNav`，`refresh_fallback()` 一并导出导航条（含渲染后的 Lucide SVG）；跨月后每日自动同步刷新兜底会导出当天所在月，`data-day` 洁净度断言仍按当月格数校验，`replace_container()` 的同名标签配平算法不变。
- 线上站点目录 `/workspace/gkzd-site/` **只放由 `build.py` 生成的单文件 `index.html`**（自启动 `python3 -m http.server 3000`），源目录 `/workspace/gkzd/` 保留结构化文件。**同步到部署目录会立即覆盖线上内容，必须先获得当轮确认**（全自动同步任务已获长期授权）；发版一律走 `sync_ima.py`，它会调用 `build.py` 打包。
- IMA 同步映射：知识库「公考之道·行动纲要」(`ima_kb_d6gay3Kf`) 中标题匹配 `学习痕迹 YYYY-MM-DD` 的文档 → 一条痕迹；按 `date` 去重；id 用 `ima-<date>`；`by:'ima'`、`src:'学习痕迹 <date>'`；`title` 取 `·` 后的短语，`body` 取「今日终点」段，`note` 取「下一步 / 红笔批注」里给明天的一句话，`questions` 从正文明确出现的「N 题」提取；取不到的字段一律填 `null`，不用默认值兜底。
  - `questions` 口径：只认正文里明确的「N 题」表述（如「25 题」「做 11 题」）；素材行里的讲义题数、答案汇总里的题号范围不算当日实际题量，不填。2026-11-05 / 11-09 / 11-11 三篇「今日终点」段无明确「N 题」，故均填 `null`（统计题量保持 121 题，不虚增）。
  - `type` 按当日主体动作归入 `定标 / 装工具 / 用工具 / 工具落地 / 刷题 / 复盘 / 模考 / 听课 / 随手记`；`minutes`、`score` 取不到即 `null`。

## 全自动同步（2026-11-11 用户确认「全自动」）

链路：`IMA 知识库` → 定时任务触发的 Agent 会话（调 IMA MCP 读列表 / 取全文 / 按上节映射生成 JSON）→ `sync_ima.py --add <json>`（按 date 去重 → 追加 `traces.js` → 用真实浏览器导出 DOM 刷新 `index.html` 静态兜底 → `bump_versions()` → **`build.py` 把 CSS 与 7 个 JS 内联打包成零子资源单文件写入 `/workspace/gkzd-site/index.html`** → 浏览器验证 JS 开 / 关 / 零子资源三态）→ 汇报新增条目。

- 脚本：`/workspace/gkzd/sync_ima.py`（发版）、`/workspace/gkzd/build.py`（单文件打包）。子命令 `--add <json>`（常规）、`--deploy-only`（源码已手工改、只发版）、`--check`（只读体检，输出 `single_file` 摘要）。定时任务指令正文见 `.lsf/task-prompt.txt`。
- **覆盖线上不再逐次确认**（用户已授权全自动）；但「无新增」时脚本不发版，避免无意义覆盖。
- 部署目录 `/workspace/gkzd-site/` 由 `python3 -m http.server 3000` 静态托管，`restart:true` 自启动；**覆盖单文件 `index.html` 即上线**，分享链接不变，不需要重复 `publish.js`。仅当 3000 端口失活时脚本才自动重新发布。
- 定时任务：名称「IMA 学习痕迹每日同步（公考作战台）」，`daily` 每天 21:00（`0 0 21 * * *`，Asia/Shanghai），超时 300 秒 / 重试 3 次，长期有效。
- 依赖与如实边界：定时任务会话须能调用 IMA MCP（若授权失效则如实报错、不伪造成功）；链接仍绑定当前沙箱运行时，沙箱回收即失效，要长期稳定需迁到独立静态托管。

## 跨沙箱自举与 fail-closed（2026-11-13 新增）

**问题**：定时任务 `15514107` 的 `agentConfig.runtime_id` 绑定创建时的沙箱，执行会话可能落在全新沙箱，`/workspace/gkzd`（DESIGN.md、traces.js、sync_ima.py、build.py）与 `/workspace/gkzd-site` 全部缺失。2026-11-12 那次因 IMA 无新增，会话改用线上单文件里内联的 traces 比对才未出事；一旦有新增，就会因缺同步脚本与打包流水线而无法按本文件约定发版。

**解法：线上单文件即唯一持久真相源。**

- `build.py` 打包时把 `BOOTSTRAP_FILES`（源 `index.html`、`styles.css`、7 个 JS、`build.py`、`sync_ima.py`、`bootstrap.py`、`DESIGN.md`、`.lsf/task-prompt.txt`）打成 base64 zip，嵌进 HTML 注释 `<!-- LSF-BOOTSTRAP-BEGIN … LSF-BOOTSTRAP-END -->`。注释不执行、不产生 DOM、无子资源，页面行为与零子资源判定完全不变；用 `writestr` 固定 zip 元数据，内容不变则字节不变。
- 源 `index.html` 里放 `<!-- LSF-BOOTSTRAP-SLOT -->` 占位；`bootstrap.py` 恢复时把注释还原成占位符，保证可再次打包。
- `bootstrap.py --from-url <分享链接>`：解出恢复包 → 写回 `/workspace/gkzd` → 部署目录逐字节写为线上单文件 → 用恢复出来的 `build.py` 重新打包做字节自校验（`rebuild_match`）。
- `sync_ima.py` 的 `verify_online()` 增加 `public_hash_match`：发版后回读公网链接与本地单文件比对 sha256（重试 3 次），为 false 必须如实报错，不得声称上线成功。
- `build.py` / `sync_ima.py` 的 `SRC`/`SITE` 支持 `GK_SRC`/`GK_SITE` 环境变量，供 bootstrap 在临时目录做自校验，正式路径不变。

**定时任务硬规则（写进 prompt，先于任何同步动作）**：

1. **环境自检**：关键文件缺失 → 从分享链接自举恢复；`bootstrap.py --check` 与 `rebuild_match` 全绿才继续。
2. **fail-closed**：恢复失败（公网不可达 / 恢复包缺失 / 自校验不一致 / 关键文件仍缺）→ **如实报错终止，不手工改部署文件、不伪造同步、不声称成功**。这正是本次「无新增」侥幸路径不能复制到「有新增」的原因。
3. 有新增走 `sync_ima.py --add`；检查报告里 `deployed=true`、`deploy.single_file=true`、`deploy.subresource_refs=[]`、三态验证无异常、`public_hash_match=true` 全部成立，否则如实报错。
4. 无新增仍直接结束，不发版。

**剩余如实边界**：若定时任务会话运行在独立 runtime，其 `sync_ima.py` 覆盖的是自己沙箱里的部署目录；公网是否随之更新由 `public_hash_match` 判定，判不出来就报错而非假设成功。要彻底消除这一层，需把任务绑定到持有分享链接的 runtime，或迁到独立静态托管。

## GitHub Pages 永久发布（2026-11-17 迁移，用户选 A）

**问题实锤**：定时任务每次在临时沙箱执行时，`ensure_service()` 发现 3000 服务不在就调 `publish.js` 重新发布 → **每次生成一个新分享链接**（旧版"链接每晚都变"的元凶）；且临时沙箱覆盖的部署目录推不到 WorkBuddy 公网快照，四天（11-13 至 11-16）新增痕迹全部没上去。

**解法：GitHub 仓库即唯一真相源，clone 即恢复（取代网页内嵌恢复包的自举）。**

- 仓库 `xxoo13149/gkzd`（公开）：根目录 `index.html` = 部署单文件（GitHub Pages 从 main 根目录发布）；`src/` = 完整工程镜像。永久地址：**https://xxoo13149.github.io/gkzd/**（不再变更，任何汇报不得出现自生成的链接）。
- `sync_ima.py` 新增 `gh_publish()`：镜像单文件与源码进 `/tmp/gkzd-gh` 工作副本 → commit → push（重试 3 次）→ `gh_api` 等 `pages/builds/latest` 变 `built` 且 commit 匹配 → Pages 首尾 Range 抽查（尽力而为）。
- 校验口径（沙箱实测：github.com git 通道稳定，github.io / raw CDN 传输常被掐断，完整下载不可靠）：
  1. `github.remote_match=true`——远程 `main` 的 sha 与本地构建 commit 一致（git 通道校验，可靠）；
  2. `github.build=built`——Pages 已构建该 commit（API 校验，可靠）；
  3. `github.pages_probe`——首尾 4KB 抽查，`null` 属 CDN 传输受限，如实汇报不算失败。
- **`GK_SKIP_PUBLISH=1`**（定时会话硬规则）：跳过 `ensure_service()`，绝不重新发布 WorkBuddy 分享链接；本地验证改用 `GK_LOCAL_URL=file:///workspace/gkzd-site/index.html`。
- **工作克隆模式防假成功**（2026-11-17 全新环境彩排实测）：定时任务场景 `GK_SRC=/tmp/gkzd-gh/src` 即工作克隆自身。两条硬约束写进 `sync_ima.py`：① `gh_mirror_files()` 逐文件 `realpath` 判重，绝不自己复制自己（否则 SameFileError、推送必失败）；② `gh_prepare()` 在该模式下**禁止 fetch/reset/clean**——发版中途 reset 会抹掉本会话 `--add` 写入的痕迹与兜底刷新，随后提交出「无变化」的假成功。同步远程状态是任务流程步骤 0c 的职责。
- 静态兜底内嵌倒计时快照使逐次构建产物天然不同（秒级）；幂等判断只看 `remote_match`/`build`，不用「构建字节不变」当判据。令牌：IMA 知识库文档「GitHub 同步令牌」（`gho_`/`ghp_`/`github_pat_` 前缀均认），任务步骤 0a 读取。
- 定时任务 token：fine-grained PAT（只授权 gkzd 仓库、Contents RW），由用户存于 IMA 知识库文档「GitHub 同步令牌」，任务每晚会话读取后 `export GITHUB_TOKEN`；取不到如实报错终止。token 绝不写入仓库、网页、恢复包或汇报消息。
- WorkBuddy 旧链接（`aea6f47a0565841ad...`）降级为备用入口，只由用户主会话手动维护；定时任务任何情况下不碰它。
- 如实边界：GitHub Pages 在中国大陆直连可能时快时慢甚至打不开，用户已知情并将亲自实测；若不可用，备用入口仍是 WorkBuddy 链接。

### 2026-11-28 · v6 周期墙窄屏孤字/拆词防回归（三项核验全绿后发版）
- 官方 `check-text-wrap` 在 375px 报 33 处：32 处周期格孤字/拆词 + 1 处答案串拆词。根因两条：
  1. 周期格曾用 `font-size:0 + ::after{content:attr(data-s)}` 显示单字简称——视觉正常，但**隐藏的真实文本节点仍进 innerText**，核验脚本逐字取 ClientRect 把它判成「日号/期末」两行孤字。
  2. 正文 `基期量 1–5 BBBBC` 里 `BBBBC/DCADB/CBCB` 被 Seg 拆词，跨行时空格被 `trim()` 丢，拼成「5BBBBC」判拆词。
- 修法（不靠加宽容器、不靠放宽核验）：
  1. `app.js` 周期格改**双真实 span**：`.cyc__full`（全文）+ `.cyc__short`（单字简称 `aria-hidden`）；CSS 默认隐藏 `.cyc__short`，仅 ≤620px 断点用 `display:none` 切全文/简称。`display:none` 的文本不进 innerText，脚本不再逐字误判，同时彻底移除 `data-s` + `::after` hack。
  2. `segParts()` 把「空白 + 纯大写答案串（`^[A-Z]{2,}$`）」用不换行空格 `\u00A0` 粘连，且不在大写串前插 `<wbr>`，整段不可断。
- 发版后四项官方核验全部 EXIT 0：`check-text-wrap`（三视口 0 问题）、`check-icons`、`check-copy --style-only`、`check-transitions`（4 触发器 0 瞬间切换）。
- 浏览器冒烟：90 格周期墙、3 档切换、6 目标/7 课程行、280 条痕迹、下一节点、倒计时 365 天（2027-11-28 国考），零 JS 错误。
- 发版：commit `ce12e7a7c5`，`remote_match=true`、`build=built`、Pages 首尾抽查通过；线上 MD5 与本地产物一致（`be23c66a...`，1,009,552 B）。

### 2026-11-29 · 课程总账随定时任务自动更新
- 需求：课程总账**形式不变**（6 门课汇总表），但每晚定时任务同步新痕迹时要自动判断「某门课又完成一讲」并更新已学讲数；资料分析已学完 20 讲（done 17→20）。
- 规则（用户口径）：精讲 / 精练 / 综合刷题各算 1 讲；讲次靠知识库痕迹**标题前缀**识别（如「资料精讲一」「资料综合刷题一」）。
- 实现（`sync_ima.py`）：
  - `parse_lesson(title, topic)`：标题含 精讲/精练/综合刷题/讲义/第N课 → 一讲；纯限时真题/模考/套卷/复盘/诊断基线不算讲（综合刷题优先算）。讲次 key = `板块|类型|序号`，序号取类型词后中文/阿拉伯数字，缺失则用标题去噪前 20 字。
  - `update_course_progress(fresh)`：新痕迹解析出的讲次，按 key 去重写入 `config.js` 的 `cycle.countedLessons`，对应 `courses[].done` +1，到 `total` 上限不再加；在 `add_traces()` 追加痕迹后自动调用，幂等（重复触发不再 +1）。
  - 只改 `config.js` 的 done/countedLessons 两处；考试日、周期排期、节点、语录不动。
- 任务指令 `.lsf/task-prompt.txt`：补充 above 规则 + 汇报里列出哪几门课 done 被 +1。
- 防回归：四项官方核验全绿（tw/icons/copy/transitions）；浏览器确认资料 20/20、合计 21/105；端到端测试新增讲次计数与幂等均通过。

### 2026-12-07 · 规划升级 v9 + 痕迹区分组折叠 + 顶栏分区导航
- **规划 v6 → v9**（IMA《个人备考规划 v9·90天全科收尾（数量收尾·判断提前启动）》）：
  - 周期改为 2026-12-07 → 2027-02-25（81 天）；块 A 12/07→12/31 22 课时、块 B 10 课时、块 C 37 课时，合计 69 课时。
  - 课程总账改 v9 实测：资料 20/20、数量 15/15（12/06 收尾）、判断 0/19（12/07 启动）、言语 0/16、申论 1/17、科学 0/18，合计 36/105 剩 69；新增「构成（精讲／精练／综合）」列（资料 10／8／2、数量 7／6／2，其余「待点清单」）。
  - 口径由「讲」统一改为「课时」：一节 = 一讲讲义 / 一场精练 / 一场综合练；时间账 ≈94h / 可用 ≈135h / 余量 ≈41h（30%）。
  - 今日清单新增判断启动日首个动作「图形推理入口 60 分钟（做完再开讲）」；三档、周节奏、6 条目标、13 个节点、锦囊（考核/止损线/课时/改方向/计时/每月）全部换 v9 原文。
- **痕迹区不再无限下滑**（用户反馈「下滑太多，后续一直增加会很难用」）：
  - 按月分组，默认只展开最近一个月，其余折叠成一行「2026 年 11 月 · 23 条 · 293 题」可点开；折叠用 `grid-template-rows: 0fr→1fr` 过渡，不重渲染。
  - 新增「展开 / 紧凑」密度切换（紧凑只留标题行，正文与批注收起），状态存 localStorage `gk:traceDensity`。
- **整站不再只能下滑**（用户反馈「只能下滑才能看，不够丝滑」）：
  - 顶栏新增分区导航（格历 / 今天 / 规划 / 痕迹），点击平滑跳转（Lenis），滚动时高亮当前分区；数字键 1–4 直达。
  - 窄屏（≤620px）导航改贴底固定条，避免挤顶栏导致逐字折行。
- 防回归：四项官方核验全绿（text-wrap 三视口 0 问题 / icons / copy / transitions 7 触发器 0 瞬间切换）；浏览器冒烟：81 格周期墙、3 个月份分组（默认展开 1）、总账 36/105、6 目标行、13 节点、导航跳转 scrollY 3900、密度切换生效、零 JS 错误。
