"""离线单测：OCR 占位/报错文案拦截 + 扫描件 OCR 失败判定（2026-12-20）。

冻结环境缺 openai/fitz，无法直接 import services.*，因此用 ast 抽取目标函数源码单独 exec。
"""
import ast
import os

APP = os.path.join(os.environ["APPDATA"], "AI4SResearchAgent", "app")


def load(path, names):
    src = open(path, encoding="utf-8").read()
    tree = ast.parse(src)
    ns = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            exec(compile(ast.Module(body=[node], type_ignores=[]), path, "exec"), ns)
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id in names:
                    exec(compile(ast.Module(body=[node], type_ignores=[]), path, "exec"), ns)
    return ns


p = load(os.path.join(APP, "services", "parsing.py"),
         {"_LLM_PLACEHOLDER_MARKS", "is_llm_placeholder_text", "is_ocr_error_text"})
l = load(os.path.join(APP, "services", "library.py"), {"_validate_prepared"})

PLACEHOLDER = ("【LLM 暂时不可用,请稍后重试。⚠️ 离线占位响应:LLM 不可用,以下内容不是模型生成,"
               "请勿作为答案引用。原因:触发模型服务限流(HTTP 429),正在按 Retry-After 退避重试;"
               "原始错误:Error code: 429 - {'error': {'code': '1113', "
               "'message': '余额不足或无可用资源包,请充值。'}}】")

fails = []


def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(extra)) if extra else ""))
    if not cond:
        fails.append(name)


check("占位文案被识别为 OCR 错误", p["is_ocr_error_text"](PLACEHOLDER) is True)
check("显式 [OCR 失败] 仍被识别", p["is_ocr_error_text"]("[OCR 失败: boom]") is True)
check("降级提示仍被识别", p["is_ocr_error_text"]("[扫描件 OCR 降级提示] xxx") is True)
check("正常论文正文不被误判",
      p["is_ocr_error_text"]("Attention Is All You Need\nWe propose a new simple network "
                             "architecture, the Transformer, based solely on attention mechanisms.") is False)
check("含 429 字样的正常正文不被误判",
      p["is_ocr_error_text"]("Table 2: BLEU 28.4 on WMT 2014 English-to-German; "
                             "we trained for 429 hours on 8 GPUs.") is False)
check("空串不误判", p["is_ocr_error_text"]("") is False)

V = l["_validate_prepared"]

# 场景 A：扫描件 15 页 OCR 全部返回占位文案 → 15 页失败 → 必须判 ocr_failed
prep = {"scanned": True}
res = V(prep, 15, 0, 0, ocr_error=PLACEHOLDER,
        failed_pages=[{"page": i + 1, "error": "x"} for i in range(15)])
check("A 扫描件全页 OCR 失败 → 拒收", res is not None and res.get("reason") == "ocr_failed",
      res and res.get("reason"))
check("A 报错文案指向 OCR 而非截断",
      res is not None and "扫描件 OCR 失败" in res.get("error", "")
      and "截断" not in res.get("error", ""), res and res.get("error", "")[:80])

# 场景 B：扫描件 OCR 正常（15/15 页有文本）→ 放行
prep = {"scanned": True}
res = V(prep, 15, 15, 40000, ocr_error="", failed_pages=[])
check("B 扫描件 OCR 成功 → 放行", res is None, res and res.get("error"))

# 场景 C：扫描件部分页 OCR 失败但可用页 ≥70% → 放行 + ocr_failed 标记
prep = {"scanned": True}
res = V(prep, 15, 13, 30000, ocr_error=PLACEHOLDER,
        failed_pages=[{"page": 1, "error": "x"}, {"page": 2, "error": "x"}])
check("C 部分 OCR 失败仍放行", res is None, res and res.get("error"))
check("C 带 ocr_failed 标记", prep.get("ocr_failed") is True and prep.get("truncated") is True)

# 场景 D：非扫描件 + 真实失败页（回归：旧修复不能被破坏）
prep = {"scanned": False}
res = V(prep, 541, 537, 900000, ocr_error="", failed_pages=[])
check("D 541 页教材（含 4 空白页）→ 放行", res is None, res and res.get("error"))
check("D blank_pages=4 且 truncated=False",
      prep.get("blank_pages") == 4 and prep.get("truncated") is False, prep)

# 场景 E：扫描件但未启用 OCR（无 ocr_error）→ 保持原 scanned_no_ocr 话术
prep = {"scanned": True}
res = V(prep, 15, 0, 0, ocr_error="", failed_pages=[])
check("E 无 OCR 能力 → scanned_no_ocr", res is not None and res.get("reason") == "scanned_no_ocr",
      res and res.get("reason"))

# 场景 F：非扫描件 40% 页解析失败 → 仍判 truncated（回归）
prep = {"scanned": False}
res = V(prep, 10, 6, 5000, ocr_error="",
        failed_pages=[{"page": i + 1, "error": "x"} for i in range(4)])
check("F 非扫描件 40% 失败 → truncated", res is not None and res.get("reason") == "truncated",
      res and res.get("reason"))

print("\n结果：%d 项失败" % len(fails), fails)
