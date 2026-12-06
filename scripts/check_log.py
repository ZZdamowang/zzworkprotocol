"""Lightweight validator for zzworkprotocol work logs (stdlib only).

Checks:
1. Optional YAML frontmatter syntax and field values (status, updated_at).
2. Consistency between frontmatter updated_at and body '状态截至：' date.
3. Unreplaced template placeholders (<...>) in non-code-block sections.
4. Broken local relative Markdown links.
"""
from __future__ import annotations

import json
from pathlib import Path
import re
import sys

VALID_STATUSES = {"active", "waiting", "blocked", "paused", "done", "archived"}
_FM_RE = re.compile(r"\A(?:\ufeff)?---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", re.DOTALL)
_LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
_CODE_FENCE_RE = re.compile(r"```.*?```", re.DOTALL)


def _strip_quotes(v: str) -> str:
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in {"'", '"'}:
        return v[1:-1].strip()
    return v


def check_log(path: Path) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    if not path.is_file():
        return {"ok": False, "path": str(path), "errors": ["文件不存在"], "warnings": []}

    parent_name = path.parent.name
    if not re.search(r"(?:工作日志|日志|log|logs|journal)", parent_name, re.IGNORECASE):
        warnings.append(
            f"主日志当前位于 '{parent_name}/' 而非独立日志目录（如 '工作日志/'），建议统一收口以避免项目根目录 .md 文件散落"
        )

    text = path.read_text(encoding="utf-8-sig")
    fm_match = _FM_RE.match(text)
    fm_updated_at = None
    body = text

    if fm_match:
        body = text[fm_match.end():]
        fm_block = fm_match.group(1)
        fields: dict[str, str] = {}
        for line in fm_block.splitlines():
            s = line.strip()
            if not s or s.startswith("#") or s.startswith("-"):
                continue
            m = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*)\s*:\s*(.*)$", s)
            if m:
                val = re.sub(r"\s+#.*$", "", m.group(2)).strip()
                fields[m.group(1)] = _strip_quotes(val)
        status = fields.get("status", "").lower()
        if status and status not in VALID_STATUSES:
            errors.append(f"frontmatter status 无效: {status}（允许: {', '.join(sorted(VALID_STATUSES))}）")
        updated = fields.get("updated_at", "")
        if updated:
            if not re.match(r"^20\d{2}-\d{2}-\d{2}$", updated):
                warnings.append(f"frontmatter updated_at 建议使用 YYYY-MM-DD 格式: {updated}")
            else:
                fm_updated_at = updated
        if not fields.get("summary"):
            warnings.append("frontmatter 缺少 summary，总管驾驶舱将无法一句话直出进展")
    else:
        warnings.append("尚未包含顶部 YAML frontmatter（老日志合法，下次实质更新时建议顺手补齐）")

    # Check consistency with body '状态截至：YYYY-MM-DD'
    m_body_date = re.search(r"状态截至[：:]\s*([^\n。；]+)", body[:3000])
    if m_body_date and fm_updated_at:
        m_d = re.search(r"\b(20\d{2}-\d{2}-\d{2})\b", m_body_date.group(1))
        if m_d and m_d.group(1) != fm_updated_at:
            warnings.append(
                f"frontmatter updated_at ({fm_updated_at}) 与正文状态截至日期 ({m_d.group(1)}) 不一致"
            )

    # Strip fenced code blocks before checking placeholders and links
    clean_body = _CODE_FENCE_RE.sub("", body)

    # Check obvious unreplaced Chinese template placeholders like <项目名称>
    placeholders = re.findall(r"<[\u4e00-\u9fff][^<>\n]{0,20}>", clean_body)
    if placeholders:
        warnings.append(f"正文可能残留未替换的模板占位符: {', '.join(sorted(set(placeholders))[:5])}")

    # Check relative local links
    broken_links: list[str] = []
    for raw_target in _LINK_RE.findall(clean_body):
        target = raw_target.strip()
        if target.startswith("<") and target.endswith(">"):
            target = target[1:-1].strip()
        if not target or target.startswith(("#", "http://", "https://", "mailto:", "file://")):
            continue
        target_no_anchor = target.split("#", 1)[0].strip()
        if not target_no_anchor:
            continue
        # Skip absolute Windows paths or root-relative paths
        if re.match(r"^[A-Za-z]:[/\\]", target_no_anchor) or target_no_anchor.startswith("/"):
            continue
        resolved = (path.parent / target_no_anchor).resolve()
        if not resolved.exists():
            broken_links.append(target)
    if broken_links:
        errors.append(f"存在失效的本地相对链接: {', '.join(broken_links[:8])}")

    return {
        "ok": len(errors) == 0,
        "path": str(path),
        "has_frontmatter": bool(fm_match),
        "errors": errors,
        "warnings": warnings,
    }


def main() -> None:
    if len(sys.argv) < 2:
        print(json.dumps({"ok": False, "error": "用法: check_log.py <工作日志路径>"}, ensure_ascii=False))
        sys.exit(2)
    result = check_log(Path(sys.argv[1]))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
