"""一次性修复：把 technical_doc.md 里因 12-14/12-20 代码改动而漂移的行号引用改回正确值。

策略：文档引用格式为 `符号@文件:行号` 或 `文件:行号 符号`。对每个引用：
  1. 找到紧跟其后的符号名（冒号行号后 0~40 字符内的标识符）；
  2. 在对应源文件里定位该符号的定义行（def/class/赋值），或首次引用行；
  3. 若新行号与旧行号不同，替换。
只改行号数字，不改符号名与其他文字。改完跑 _check_doc_refs.py 验证。
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "资料" / "technical_doc.md"

# 匹配 `路径:行号` （行号后可能跟 -行号）
REF = re.compile(r"((?:[\w./\\-]+/)?[\w.-]+\.py):(\d+)(?:-(\d+))?")

# 从引用之后的一段文本里取紧跟的符号名（优先 `` 包裹或直接空格后的标识符）
SYM_AFTER = re.compile(r"^\s*[`]?([A-Za-z_][A-Za-z0-9_]*)[`]?")

# 符号@文件:行号 前置形式
SYM_BEFORE = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)\s*@\s*$")


def find_symbol_line(src_lines, sym):
    """返回符号在源文件里的定义行号（1-based），找不到返回 None。"""
    pat = re.compile(r"\b%s\b" % re.escape(sym))
    # 定义优先
    defn = re.compile(r"\s*(?:def\s+%s\b|class\s+%s\b|%s\s*(?::[^=]+)?\s*=)" %
                      (re.escape(sym), re.escape(sym), re.escape(sym)))
    for j, line in enumerate(src_lines, 1):
        if pat.search(line) and defn.match(line):
            return j
    for j, line in enumerate(src_lines, 1):
        if pat.search(line):
            return j
    return None


def main():
    text = DOC.read_text(encoding="utf-8")
    cache = {}
    out_lines = []
    changed = 0
    for line in text.splitlines():
        # 逐行处理，逐个引用替换（从右往左替换避免偏移）
        edits = []
        for m in REF.finditer(line):
            path = m.group(1)
            a = int(m.group(2))
            b = int(m.group(3)) if m.group(3) else None
            target = ROOT / path
            if not target.exists():
                continue
            if path not in cache:
                cache[path] = target.read_text(encoding="utf-8", errors="replace").splitlines()
            src = cache[path]
            if a > len(src):
                continue
            # 取符号：优先引用之前 @ 前的符号，其次引用之后紧跟的符号
            pre = SYM_BEFORE.search(line[:m.start()])
            post = SYM_AFTER.match(line[m.end():])
            sym = None
            if pre:
                sym = pre.group(1)
            elif post:
                sym = post.group(1)
            if not sym:
                continue
            new_line = find_symbol_line(src, sym)
            if not new_line or new_line == a:
                continue
            # 单号引用：只替换行号；区间引用：整体平移
            if b is not None:
                span = b - a
                new_b = new_line + span
                edits.append((m.start(2), m.end(3), f"{new_line}-{new_b}"))
            else:
                edits.append((m.start(2), m.end(2), str(new_line)))
        # 从右往左应用
        for start, end, repl in sorted(edits, reverse=True):
            line = line[:start] + repl + line[end:]
            changed += 1
        out_lines.append(line)
    DOC.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    print(f"已修正 {changed} 处行号引用 -> {DOC}")


if __name__ == "__main__":
    main()
