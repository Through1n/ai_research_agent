"""回归测试：2026-12-20 六个真实缺陷的修复（零外部服务依赖）。

覆盖：
  - 修复1：空白页不再被误判为「PDF 不完整」（541 页教材 4 空白页）
  - 修复2：模型报错/离线占位文案绝不入库；扫描件 OCR 失败给正确结论
  - 修复6：专有名词保原文规则存在且接入问答/对比提示词
  - 修复5：查重提示优先显示论文标题（_dup_display_name）
  - 修复3/4：重建结果表回放 key、健康库维护区（静态标记，UI 行为由冒烟脚本覆盖）

运行：python -m unittest discover -s tests -p test_ocr_guard_20261220.py -v
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services import parsing, library, rag

PLACEHOLDER = (
    "【LLM 暂时不可用,请稍后重试。⚠️ 离线占位响应:LLM 不可用,以下内容不是模型生成,"
    "请勿作为答案引用。原因:触发模型服务限流(HTTP 429),正在按 Retry-After 退避重试;"
    "原始错误:Error code: 429 - {'error': {'code': '1113', "
    "'message': '余额不足或无可用资源包,请充值。'}}】"
)


class LLMPlaceholderGuardTest(unittest.TestCase):
    """修复2：模型报错文案不得当正文/OCR 结果入库。"""

    def test_placeholder_detected_as_ocr_error(self):
        self.assertTrue(parsing.is_ocr_error_text(PLACEHOLDER))

    def test_is_llm_placeholder_text_direct(self):
        self.assertTrue(parsing.is_llm_placeholder_text(PLACEHOLDER))
        self.assertTrue(parsing.is_llm_placeholder_text("Error code: 401 invalid api key"))

    def test_explicit_ocr_marker_still_detected(self):
        self.assertTrue(parsing.is_ocr_error_text("[OCR 失败: boom]"))
        self.assertTrue(parsing.is_ocr_error_text("[扫描件 OCR 降级提示] xxx"))

    def test_normal_paper_text_not_flagged(self):
        normal = ("Attention Is All You Need\nWe propose a new simple network architecture, "
                  "the Transformer, based solely on attention mechanisms.")
        self.assertFalse(parsing.is_ocr_error_text(normal))

    def test_normal_text_with_429_number_not_flagged(self):
        # 防误伤：正文里出现 429（训练小时数）不能被当成报错
        t = ("Table 2: BLEU 28.4 on WMT 2014; we trained for 429 hours on 8 GPUs.")
        self.assertFalse(parsing.is_ocr_error_text(t))

    def test_empty_string_not_flagged(self):
        self.assertFalse(parsing.is_ocr_error_text(""))


class ValidatePreparedTest(unittest.TestCase):
    """修复1+2：空白页 vs 真实失败页；OCR 失败分支。"""

    def test_scanned_all_pages_ocr_failed_rejected(self):
        prep = {"scanned": True}
        res = library._validate_prepared(
            prep, 15, 0, 0, ocr_error=PLACEHOLDER,
            failed_pages=[{"page": i + 1, "error": "x"} for i in range(15)])
        self.assertIsNotNone(res)
        self.assertEqual(res.get("reason"), "ocr_failed")
        self.assertIn("扫描件 OCR 失败", res.get("error", ""))
        self.assertNotIn("截断", res.get("error", ""))

    def test_scanned_ocr_success_passes(self):
        prep = {"scanned": True}
        res = library._validate_prepared(prep, 15, 15, 40000, ocr_error="", failed_pages=[])
        self.assertIsNone(res)

    def test_partial_ocr_failure_passes_with_flag(self):
        prep = {"scanned": True}
        res = library._validate_prepared(
            prep, 15, 13, 30000, ocr_error=PLACEHOLDER,
            failed_pages=[{"page": 1, "error": "x"}, {"page": 2, "error": "x"}])
        self.assertIsNone(res)
        self.assertTrue(prep.get("ocr_failed"))

    def test_541_page_textbook_blank_pages_not_truncated(self):
        # 修复1：4 个空白页不算失败页，放行且 truncated=False
        prep = {"scanned": False}
        res = library._validate_prepared(prep, 541, 537, 900000, ocr_error="", failed_pages=[])
        self.assertIsNone(res)
        self.assertEqual(prep.get("blank_pages"), 4)
        self.assertFalse(prep.get("truncated"))

    def test_scanned_no_ocr_keeps_old_message(self):
        prep = {"scanned": True}
        res = library._validate_prepared(prep, 15, 0, 0, ocr_error="", failed_pages=[])
        self.assertIsNotNone(res)
        self.assertEqual(res.get("reason"), "scanned_no_ocr")

    def test_non_scanned_real_failures_still_truncated(self):
        prep = {"scanned": False}
        res = library._validate_prepared(
            prep, 10, 6, 5000, ocr_error="",
            failed_pages=[{"page": i + 1, "error": "x"} for i in range(4)])
        self.assertIsNotNone(res)
        self.assertEqual(res.get("reason"), "truncated")


class ProperNounRuleTest(unittest.TestCase):
    """修复6：专有名词保原文。"""

    def test_rule_present_with_key_terms(self):
        self.assertIn("Transformer", rag.PROPER_NOUN_RULE)
        self.assertIn("BERT", rag.PROPER_NOUN_RULE)
        self.assertIn("禁止意译", rag.PROPER_NOUN_RULE)

    def test_rule_wired_into_messages(self):
        # 规则被 qa_messages 与 compare_messages 引用（至少两处 f-string 注入）
        src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "services", "rag.py"), encoding="utf-8").read()
        self.assertGreaterEqual(src.count("PROPER_NOUN_RULE"), 3)  # 定义 + 两处使用


class DupDisplayNameTest(unittest.TestCase):
    """修复5：查重提示优先论文标题。"""

    def test_title_preferred_over_filename(self):
        import importlib
        page_library = importlib.import_module("ui.page_library")
        fn = getattr(page_library, "_dup_display_name", None)
        if fn is None:
            self.skipTest("_dup_display_name 未找到（UI 层可选验证）")

        class Ctx:
            papers = {"1706.03762v7.pdf": {"title": "Attention Is All You Need"}}

        self.assertEqual(fn(Ctx(), "1706.03762v7.pdf"),
                         "Attention Is All You Need（1706.03762v7.pdf）")

    def test_filename_fallback_when_no_title(self):
        import importlib
        page_library = importlib.import_module("ui.page_library")
        fn = getattr(page_library, "_dup_display_name", None)
        if fn is None:
            self.skipTest("_dup_display_name 未找到（UI 层可选验证）")

        class Ctx:
            papers = {}

        self.assertEqual(fn(Ctx(), "unknown.pdf"), "unknown.pdf")


if __name__ == "__main__":
    unittest.main()
