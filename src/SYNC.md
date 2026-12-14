# IMA 痕迹同步（本地）

本脚本只把调用方已整理并核对过的记录追加到 V8 数据源及首页数据槽。它不连接 IMA、不取令牌、不从知识库读取数据、不提交/推送、不发布；真实云端定时任务/知识库均不由本仓库管理。调用方在授权的云任务中完成数据读取、隐私过滤与逐日去重，确认后将 JSON 临时文件交给本地脚本。

## IMA 字段映射与 ID

建议映射：记录日期→`date`（严格 `YYYY-MM-DD`）；板块→`topic`；练习/学习类型→`kind`，旧兼容字段 `type` 同步填相同值；标题→`title`；正文→`body`；备注→`note`；时长分钟→`minutes`；题量→`questions`；分数→`score`；来源描述→`src`；来源标记→`by`（IMA 导入为 `ima`）。字段缺失不可伪造为 0：`note`、`minutes`、`questions`、`score` 可为 `null`；其余文本为非空字符串。

`id` 由调用方产生：`ima-YYYY-MM-DD-<stable-suffix>`，后缀 4–64 个 `[A-Za-z0-9_-]` 字符。推荐在私有任务侧对稳定文档标识作 SHA-256 并取前 12–16 位；不要把原始内部标识写入 Git、命令行历史或 JSON 以外可公开位置。仓库不负责访问或哈希 IMA 私有标识。新增前调用方须按同日标题、正文、来源比对；同日多篇可各有稳定 ID。相同 ID 同内容为幂等重复；同 ID 内容不同会拒绝。可能同日重复内容但 ID 不同也会拒绝，须先人工/调用方消歧，禁止重编号既有记录。

## 可用命令

从仓库根目录执行，依赖 Python 3 标准库，无第三方包、浏览器、私有源码或密钥：

```sh
python3 -m py_compile src/sync_ima.py
python3 src/sync_ima.py --check
python3 src/sync_ima.py --add /secure/path/batch.json --dry-run
python3 src/sync_ima.py --add /secure/path/batch.json
python3 src/sync_ima.py --verify-pages
```

Windows 可将 `python3` 换成 `python`。`--check` 是本地只读一致性检查；`--verify-pages` 以标准 TLS 请求对比公网原站与本地 `index.html` SHA-256/字节，严格不匹配时非零退出。`--add ... --dry-run` 只校验并输出计划，不写文件；去掉 `--dry-run` 才会写入。

输入是 JSON 数组，每项为对象，字段如下：

```json
[{"id":"ima-2026-12-15-0123456789ab","date":"2026-12-15","topic":"资料分析","kind":"专项练习","type":"专项练习","title":"标题","body":"记录正文","note":null,"minutes":35,"questions":20,"score":null,"src":"私有来源描述","by":"ima"}]
```

本地输出为一行 JSON：成功时 `ok:true`、`added`、新增 `ids`、`course_keys_added`、`dry_run`；写入模式中 `dry_run:false` 表示已写入；脚本不单独回报文件清单。无新增时输出 `added:0` 且不写文件。失败时 stderr 输出 `ok:false,error` 并以非零码退出。输入文件应置于云任务私有临时目录，不提交。

## 写入、课时与发版边界

只允许更新 `src/traces.js`、`src/config.js`（仅有确证的新增课程讲次时）、根 `index.html` 的 `script#trace-data` 与必要时 `script#course-data` JSON 数据槽。追加记录置于数组前端，既有记录和 ID 不改。JSON 序列化会转义 `<`，避免正文 `</script>` 提前闭合。写入前校验数据槽唯一、首页痕迹与源码一致；配置的课时只按已识别的“精讲/讲义/精练/综合刷题”讲次键幂等增加，不超过总课时；限时真题、模考、套卷、复盘、诊断基线和普通专项练习不增加课时。同步不改页面外壳、样式、脚本或 `memory-bank`。

脚本不会构建或发布。完成写入后，云任务必须先审查 `git diff` / 暂存清单、运行本地自检，再仅暂存上述必要文件，使用已授权的正常 Git 提交并推送 Pages 源分支；之后执行 `python3 src/sync_ima.py --check` 与 `python3 src/sync_ima.py --verify-pages`。公网未更新时区分 Git 提交成功与 Pages/CDN 生效延迟。回退应以正常反向提交恢复，不改写历史；不得提交私有任务提示、原始内部标识、凭据或临时文件。仓库 HEAD 的清理不抹除 Git 历史。
