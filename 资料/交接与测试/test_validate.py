"""离线校验 _validate_prepared 的新语义（不导入整个应用、不触碰文献库）。

直接用 ast 从 services/library.py 抽出 _validate_prepared 源码执行，
避免冻结环境缺少 openai 等依赖。
"""
import ast

SRC = r"C:\Users\Administrator\AppData\Roaming\AI4SResearchAgent\app\services\library.py"

tree = ast.parse(open(SRC, encoding="utf-8").read())
fn = next(n for n in tree.body
          if isinstance(n, ast.FunctionDef) and n.name == "_validate_prepared")
ns = {}
exec(compile(ast.Module(body=[fn], type_ignores=[]), SRC, "exec"), ns)
validate = ns["_validate_prepared"]


def show(name, prepared, expected, extracted, chars, failed):
    res = validate(prepared, expected, extracted, chars, failed_pages=failed)
    print("---", name)
    print("  ret:", "None(放行)" if res is None else "ERROR: " + str(prepared.get("error"))[:80])
    print("  truncated=%s blank=%s failed=%s reason=%s" % (
        prepared.get("truncated"), prepared.get("blank_pages"),
        prepared.get("failed_count"), prepared.get("reason")))


# 1) 官方 541 页教材：537 页有文本、4 页空白、0 页失败 → 不应再报「不完整」
show("541 页教材（4 空白页）", {}, 541, 537, 800000, [])

# 2) 真实失败 3 页 → 应警示 truncated
show("3 页解析失败", {}, 100, 97, 50000, [{"page": 5, "error": "timeout"},
                                        {"page": 6, "error": "timeout"},
                                        {"page": 7, "error": "timeout"}])

# 3) 大面积失败（>30%）→ 应拒收
show("40% 页失败", {}, 100, 55, 30000, [{"page": i, "error": "x"} for i in range(40)])

# 4) 全空白（无文本）→ 应拒收
show("全部无文本", {}, 50, 0, 0, [])

# 5) 文本过少 → 应拒收
show("文本过少", {}, 50, 50, 80, [])
