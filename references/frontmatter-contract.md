# zz 工作日志结构化契约（v1）

为让 `project-manager` 以零模型成本确定性读取各项目线程状态，同时不增加执行 AI 的维护负担，在主日志（如 `工作日志.md`）顶部增加一段极简 YAML Frontmatter。

## 标准模板

```yaml
---
zz_protocol: 1
project_id: P01          # 可选；与 project-manager 登记 ID 对齐，未知可省略
status: active           # active | waiting | blocked | paused | done | archived
updated_at: 2026-12-06   # 本次实质更新的真实日期（YYYY-MM-DD，Asia/Shanghai）
blueprint: v0.1          # 当前蓝图版本，无蓝图可省略
summary: 一句话概括当前阶段与核心进展（供总管直出）
blockers: []             # 当前实质阻碍；无则写 []
pending_decisions: []    # 待用户拍板的事项；无则写 []
next_actions: []         # 下一步具体动作（最多 2-3 条）
deadlines: []            # 已确认的硬期限，如 ["2026-12-15 提交初稿"]；无则写 []
---
```

## 维护规则

1. **渐进采用，不批量改旧日志**：新建项目主日志时直接带 Frontmatter；已有项目（规范大同小异的老日志）**无需批量迁移**，仅在下次对该项目做实质工作、需要同步主日志时顺手补上顶部 Frontmatter，保留正文原有结构与历史。
2. **与正文一致**：`updated_at`、`status`、`pending_decisions`、`blockers` 必须与正文真实情况一致；不能只改末尾流水不更新顶部字段，也不能用检查日期冒充实质进展日期。
3. **只放事实与已确认项**：未知字段可省略或写 `[]`；不编造截止日期、百分比或负责人。AI 建议不得伪装成用户决定。
4. **不含敏感值**：不写密码、令牌、患者身份或禁读目录内容。

## 快速自检

实质编辑完主日志后，可运行确定性校验脚本检查格式、日期一致性与本地相对链接：

```powershell
python -X utf8 <zzworkprotocol_dir>/scripts/check_log.py "<项目主日志路径>"
```
