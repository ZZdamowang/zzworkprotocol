# zzworkprotocol

Regularly updated zz work documents, laying the groundwork for super-agent work.

## 简介

`zzworkprotocol` 是一套面向 AI 协作与科研／工程项目的单项目工作日志与状态契约协议（Skill），旨在：
- 为每个项目维护唯一主日志、蓝图、关键决策、科研证据追溯与成果索引；
- 将所有协议产出的 `.md` 文件统一收口至 `<项目根目录>/工作日志/`，避免项目根目录散落；
- 通过顶部极简 YAML Frontmatter 向跨项目总管（`project-manager`）提供零模型成本的确定性全局感知接口。

## 目录结构

- `SKILL.md`：当前生效版本（v1.2）入口
- `references/work-log-standard.md`：2026-11-26 原版完整工作日志维护规范与模板
- `references/frontmatter-contract.md`：YAML Frontmatter 结构化契约定义
- `scripts/check_log.py`：纯标准库日志自检脚本（检查 Frontmatter、日期一致性、目录收口与本地相对链接）
- `history/`：历代版本快照与 [CHANGELOG.md](history/CHANGELOG.md)（同时对应 Git Tags `v1.0` / `v1.1` / `v1.2`）