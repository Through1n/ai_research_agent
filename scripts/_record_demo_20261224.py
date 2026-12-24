# -*- coding: utf-8 -*-
"""MoreHand 演示视频分段录制（Playwright，1920x1080）。

用法：
    python scripts/_record_demo_20261224.py --seg 3      只录第 3 段
    python scripts/_record_demo_20261224.py --seg 1-3    录 1..3 段
    python scripts/_record_demo_20261224.py --all        全部 9 段

录制纪律（录制工程化脚本 R1-R14）：
    R10  全片不得出现终端 / Key 输入框 / .env —— 脚本内不点击、不聚焦 Key 输入框。
    R7   正片禁点「🎭 演示模式示意图谱」。
    R6   双栏判定必须用 BERT 1810.04805v2.pdf 第 3 页。
输出：资料/_构建/rec_20261224/video/seg_N.webm
"""
import argparse
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = "http://localhost:8501"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "资料" / "_构建" / "rec_20261224" / "video"
PDF_DIR = ROOT / "论文样本"

VIEW = {"width": 1920, "height": 1080}


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def shot(page, name):
    try:
        p = OUT / "shots" / f"{name}.png"
        p.parent.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(p))
    except Exception as e:
        log(f"  shot fail {name}: {e}")


def click_tab(page, text, timeout=8000):
    """点 st.tabs 页签（role=tab），避免匹配到页内同名文字。"""
    page.get_by_role("tab", name=text).first.click(timeout=timeout)
    log(f"  click(页签) 「{text}」")


def click_text(page, text, timeout=8000, exact=False):
    """优先按按钮角色定位（避免匹配到说明文案），失败再退回文本定位。"""
    try:
        page.get_by_role("button", name=text).first.click(timeout=timeout)
        log(f"  click(按钮) 「{text}」")
        return
    except Exception:
        pass
    loc = page.get_by_text(text, exact=exact).first
    loc.click(timeout=timeout)
    log(f"  click(文本) 「{text}」")


def hover_text(page, text, timeout=8000):
    try:
        page.get_by_text(text, exact=False).first.hover(timeout=timeout)
        log(f"  hover 「{text}」")
    except Exception as e:
        log(f"  hover fail 「{text}」: {e}")


def wait_text(page, text, timeout=25000):
    page.get_by_text(text, exact=False).first.wait_for(timeout=timeout)
    log(f"  wait ok 「{text}」")


ABOUT_PAGES = {"系统架构设计", "技术创新亮点"}


def go_page(page, menu_name, anchor, timeout=30000):
    """切侧边栏导航页，并等目标页主标题/锚点出现。"""
    if menu_name in ABOUT_PAGES:
        # 「关于」expander 是开关：仅当目标菜单不可见时才展开，避免把已展开的收起
        try:
            page.get_by_text(menu_name, exact=True).first.wait_for(state="visible", timeout=1500)
        except Exception:
            try:
                page.get_by_text("关于", exact=True).first.click()
                page.wait_for_timeout(800)
                log("  展开「关于」折叠区")
            except Exception:
                pass
    page.get_by_text(menu_name, exact=True).first.click()
    log(f"  → 导航「{menu_name}」")
    try:
        page.get_by_text(anchor, exact=False).first.wait_for(timeout=timeout)
        log(f"  页面锚点出现「{anchor}」")
    except Exception:
        log(f"  ⚠️ 锚点未出现「{anchor}」，继续录制")


def slow_scroll(page, times=6, step=420):
    for _ in range(times):
        page.mouse.wheel(0, step)
        page.wait_for_timeout(700)


# ---------------- 各段操作 ----------------

def seg1(page):
    """开场：视线引导，不点击。"""
    log("SEG1 开场：主界面浏览")
    page.wait_for_timeout(4000)
    shot(page, "seg1_main")
    for name in ["智能总助手", "文献库管理", "跨文献问答与溯源", "版式阅读与智能翻译",
                 "论文检索与追踪", "引用图谱与综述", "写作辅助与可视化"]:
        hover_text(page, name)
        page.wait_for_timeout(600)
    shot(page, "seg1_nav")
    # 展开模型接入区（仅浏览平台列表，不碰 Key 输入框）
    try:
        page.get_by_text("模型接入与账号", exact=False).first.click()
        page.wait_for_timeout(1500)
        log("  展开「模型接入与账号」")
        for p in ["智谱", "深度求索", "通义千问"]:
            hover_text(page, p)
            page.wait_for_timeout(400)
        shot(page, "seg1_provider")
    except Exception as e:
        log(f"  模型区展开失败（不阻断）: {e}")
    page.wait_for_timeout(3000)


def seg2(page):
    """文献库：22 篇演示库 + 上传查重 + 版本差异。"""
    log("SEG2 文献库：查重与版本差异")
    go_page(page, "文献库管理", "文献库", timeout=30000)
    page.wait_for_timeout(2500)
    slow_scroll(page, times=2, step=380)
    shot(page, "seg2_library")

    # 上传 v1（库里已有同篇，命中语义查重）
    pdf = PDF_DIR / "1706.03762v1.pdf"
    try:
        inputs = page.locator("input[type=file]")
        n = inputs.count()
        log(f"  file input ×{n}")
        if n:
            inputs.first.set_input_files(str(pdf))
            page.wait_for_timeout(1200)
            # 点「解析并查重」
            for label in ["解析并查重", "🔍 解析并查重", "解析"]:
                try:
                    click_text(page, label, timeout=5000)
                    break
                except Exception:
                    continue
            page.wait_for_timeout(12000)
            shot(page, "seg2_dup")
            # 展示查重判定依据后取消（不改库数据）
            for label in ["取消本次上传", "❌ 取消本次上传", "取消"]:
                try:
                    click_text(page, label, timeout=5000)
                    page.wait_for_timeout(1200)
                    break
                except Exception:
                    continue
            shot(page, "seg2_cancel")
    except Exception as e:
        log(f"  上传/查重步骤异常（不阻断）: {e}")

    # 版本差异
    try:
        for label in ["版本差异", "🔍 对比"]:
            try:
                click_text(page, label, timeout=6000)
                break
            except Exception:
                continue
        page.wait_for_timeout(1500)
        for label in ["对比 1706.03762", "🔍 对比 1706.03762 版本差异"]:
            try:
                click_text(page, label, timeout=6000)
                break
            except Exception:
                continue
        page.wait_for_timeout(18000)
        slow_scroll(page, times=3, step=360)
        shot(page, "seg2_diff")
    except Exception as e:
        log(f"  版本差异异常（不阻断）: {e}")
    page.wait_for_timeout(2500)


def seg3(page):
    """跨文献问答：示例问题、溯源、拒答。"""
    log("SEG3 跨文献问答")
    go_page(page, "跨文献问答与溯源", "问答", timeout=30000)
    page.wait_for_timeout(2500)
    shot(page, "seg3_qa")

    # 示例问题胶囊
    try:
        for label in ["GPU", "训练用了什么 GPU", "注意力机制"]:
            try:
                click_text(page, label, timeout=5000)
                page.wait_for_timeout(800)
                break
            except Exception:
                continue
        click_text(page, "提问", timeout=8000)
        log("  提问已提交，等待答案…")
        got = False
        for i in range(25):
            page.wait_for_timeout(2500)
            try:
                body = page.inner_text("body")
            except Exception:
                continue
            if ("【" in body and "来源" in body) or "引用校验" in body or "拒答" in body:
                got = True
                log(f"  答案已出现（第 {(i+1)*2.5:.0f} 秒）")
                break
        if not got:
            log("  ⚠️ 等待超时，按当前画面继续")
        page.wait_for_timeout(4000)
        shot(page, "seg3_answer")
        slow_scroll(page, times=3, step=340)
        shot(page, "seg3_sources")
        # 展开源/调试折叠区
        for label in ["答案来源", "📚 答案来源", "检索调试"]:
            try:
                click_text(page, label, timeout=4000)
                page.wait_for_timeout(1200)
            except Exception:
                continue
        shot(page, "seg3_expand")
    except Exception as e:
        log(f"  问答步骤异常（不阻断）: {e}")

    # 库外问题拒答
    try:
        box = page.get_by_label("请输入问题").first
        box.fill("今天北京的天气如何？")
        page.wait_for_timeout(500)
        click_text(page, "提问", timeout=8000)
        page.wait_for_timeout(18000)
        shot(page, "seg3_refuse")
    except Exception as e:
        log(f"  拒答镜头异常（不阻断）: {e}")
        shot(page, "seg3_refuse_fail")
    page.wait_for_timeout(2500)


def seg4(page):
    """版式阅读：BERT 第 3 页双栏 + 翻译。"""
    log("SEG4 版式阅读与翻译（BERT p3 双栏）")
    go_page(page, "版式阅读与智能翻译", "阅读", timeout=30000)
    page.wait_for_timeout(2500)

    try:
        # 选择 BERT（Streamlit selectbox 渲染为 combobox，不是原生 select）
        combo = page.get_by_label("从文献库选择").first
        combo.click()
        page.wait_for_timeout(900)
        page.get_by_text("1810.04805v2.pdf", exact=True).first.click()
        page.wait_for_timeout(1500)
        log("  已选 1810.04805v2.pdf")
        # 页码 = 3
        num = page.get_by_label("页码").first
        num.fill("3")
        page.wait_for_timeout(600)
        click_text(page, "渲染该页", timeout=8000)
        page.wait_for_timeout(9000)
        shot(page, "seg4_render")
        # 栏数检测在「解析与版式诊断」折叠区内，先展开
        try:
            click_text(page, "解析与版式诊断", timeout=6000)
            page.wait_for_timeout(1000)
        except Exception:
            pass
        click_text(page, "检测本页栏数", timeout=8000)
        page.wait_for_timeout(6000)
        shot(page, "seg4_columns")
    except Exception as e:
        log(f"  渲染/判栏异常（不阻断）: {e}")
        shot(page, "seg4_columns_fail")

    # 中英同步滚动
    try:
        for label in ["中英同步滚动", "🌐 中英同步滚动"]:
            try:
                click_text(page, label, timeout=6000)
                break
            except Exception:
                continue
        page.wait_for_timeout(1500)
        for label in ["加载并逐段翻译", "📥 加载并逐段翻译"]:
            try:
                click_text(page, label, timeout=6000)
                break
            except Exception:
                continue
        page.wait_for_timeout(25000)
        slow_scroll(page, times=4, step=300)
        shot(page, "seg4_bilingual")
    except Exception as e:
        log(f"  双语滚动异常（不阻断）: {e}")

    # 划词翻译
    try:
        for label in ["划词翻译", "🖱️ 划词翻译"]:
            try:
                click_text(page, label, timeout=5000)
                break
            except Exception:
                continue
        page.wait_for_timeout(1500)
        for label in ["加载该页", "📥 加载该页"]:
            try:
                click_text(page, label, timeout=5000)
                break
            except Exception:
                continue
        page.wait_for_timeout(6000)
        shot(page, "seg4_word")
    except Exception as e:
        log(f"  划词翻译异常（不阻断）: {e}")
    page.wait_for_timeout(2500)


def seg5(page):
    """引用图谱：真实图谱（18 节点/58 边），禁演示模式。"""
    log("SEG5 引用图谱（真实引用边）")
    go_page(page, "引用图谱与综述", "图谱", timeout=30000)
    page.wait_for_timeout(2500)
    try:
        click_text(page, "构建引用图谱", timeout=8000)
        log("  构建中…")
        page.wait_for_timeout(35000)
        shot(page, "seg5_graph")
        slow_scroll(page, times=3, step=340)
        shot(page, "seg5_metrics")
        # 展开引用关系
        for label in ["引用关系", "🔗 引用关系"]:
            try:
                click_text(page, label, timeout=5000)
                page.wait_for_timeout(1500)
            except Exception:
                continue
        shot(page, "seg5_edges")
        page.wait_for_timeout(3000)
    except Exception as e:
        log(f"  图谱异常（不阻断）: {e}")
    page.wait_for_timeout(2500)


def seg6(page):
    """写作：示例数据图表 + 图注 + 架构图 + 无幻觉框架。"""
    log("SEG6 写作辅助与可视化")
    go_page(page, "写作辅助与可视化", "写作", timeout=30000)
    page.wait_for_timeout(2500)
    try:
        click_text(page, "载入示例数据", timeout=8000)
        page.wait_for_timeout(9000)
        slow_scroll(page, times=3, step=340)
        shot(page, "seg6_charts")
        for label in ["生成该图 Figure Caption", "Figure Caption", "🤖 生成该图"]:
            try:
                click_text(page, label, timeout=6000)
                break
            except Exception:
                continue
        page.wait_for_timeout(18000)
        shot(page, "seg6_caption")
        slow_scroll(page, times=3, step=340)
        # 架构拓扑图
        for label in ["架构拓扑图", "🏗️ 架构拓扑图"]:
            try:
                click_text(page, label, timeout=5000)
                break
            except Exception:
                continue
        page.wait_for_timeout(2000)
        for label in ["生成代码", "🎨 生成代码"]:
            try:
                click_text(page, label, timeout=6000)
                break
            except Exception:
                continue
        page.wait_for_timeout(14000)
        shot(page, "seg6_topo")
        slow_scroll(page, times=3, step=340)
        # 无幻觉框架
        for label in ["无幻觉论文框架", "无幻觉", "生成框架"]:
            try:
                click_text(page, label, timeout=6000)
                break
            except Exception:
                continue
        page.wait_for_timeout(30000)
        slow_scroll(page, times=3, step=320)
        shot(page, "seg6_frame")
    except Exception as e:
        log(f"  写作异常（不阻断）: {e}")
    page.wait_for_timeout(2500)


def seg7(page):
    """检索追踪：arXiv / 订阅 / 引用含金量。"""
    log("SEG7 论文检索与追踪")
    go_page(page, "论文检索与追踪", "检索", timeout=30000)
    page.wait_for_timeout(2500)
    shot(page, "seg7_home")
    try:
        click_tab(page, "检索与下载")
        page.wait_for_timeout(1500)
        box = page.get_by_label("标题 / 关键词 / ID").first
        box.fill("sparse attention")
        page.wait_for_timeout(500)
        for label in ["搜索 arXiv", "搜索"]:
            try:
                click_text(page, label, timeout=5000)
                break
            except Exception:
                continue
        page.wait_for_timeout(15000)
        shot(page, "seg7_arxiv")
    except Exception as e:
        log(f"  arXiv 检索异常（不阻断，可能无外网）: {e}")
        shot(page, "seg7_arxiv_fail")

    try:
        click_tab(page, "订阅与推荐")
        page.wait_for_timeout(1500)
        for label in ["运行一次追踪", "🔄 运行一次追踪"]:
            try:
                click_text(page, label, timeout=6000)
                break
            except Exception:
                continue
        page.wait_for_timeout(12000)
        shot(page, "seg7_track")
    except Exception as e:
        log(f"  订阅追踪异常（不阻断）: {e}")

    try:
        click_tab(page, "引用含金量")
        page.wait_for_timeout(1500)
        box = page.locator('textarea[aria-label*="粘贴参考文献"]').first
        box.wait_for(state="visible", timeout=8000)
        box.fill("Vaswani A, et al. Attention Is All You Need. NeurIPS 2017.\n"
                 "Devlin J, et al. BERT. NAACL 2019.\n"
                 "Smith J. A survey of nothing. 2024.")
        page.wait_for_timeout(500)
        for label in ["分析并剔除应付式引用", "分析并剔除"]:
            try:
                click_text(page, label, timeout=6000)
                break
            except Exception:
                continue
        page.wait_for_timeout(15000)
        shot(page, "seg7_gold")
    except Exception as e:
        log(f"  引用含金量异常（不阻断）: {e}")
    page.wait_for_timeout(2500)


def seg8(page):
    """架构 + 创新 + 智能总助手轨迹。"""
    log("SEG8 架构/创新/Agent 轨迹")
    go_page(page, "系统架构设计", "架构", timeout=30000)
    page.wait_for_timeout(2500)
    slow_scroll(page, times=5, step=380)
    shot(page, "seg8_arch")
    try:
        for label in ["分层与数据流", "完整版"]:
            try:
                click_text(page, label, timeout=5000)
                page.wait_for_timeout(1500)
            except Exception:
                continue
        shot(page, "seg8_arch2")
    except Exception:
        pass

    go_page(page, "技术创新亮点", "创新", timeout=30000)
    page.wait_for_timeout(2500)
    slow_scroll(page, times=5, step=380)
    shot(page, "seg8_innov")

    go_page(page, "智能总助手", "助手", timeout=30000)
    page.wait_for_timeout(3000)
    try:
        for label in ["计划 / 路由 / 思考过程", "查看 Agent 执行轨迹", "执行轨迹", "思考过程"]:
            try:
                click_text(page, label, timeout=5000)
                page.wait_for_timeout(1500)
            except Exception:
                continue
        slow_scroll(page, times=3, step=320)
        shot(page, "seg8_agent")
    except Exception as e:
        log(f"  Agent 轨迹展开异常（不阻断）: {e}")
    page.wait_for_timeout(3000)


def seg9(page):
    """收尾：巡览回主界面。不重访图谱页（新会话会显示未构建状态，与 seg5 成果矛盾）。"""
    log("SEG9 收尾巡览")
    for name, anchor in [("文献库管理", "文献库"),
                         ("版式阅读与智能翻译", "阅读"),
                         ("写作辅助与可视化", "写作"),
                         ("智能总助手", "助手")]:
        go_page(page, name, anchor, timeout=20000)
        page.wait_for_timeout(4000)  # 放慢，避免加载空白帧
    slow_scroll(page, times=3, step=320)
    shot(page, "seg9_end")
    page.wait_for_timeout(3000)


SEGS = {1: seg1, 2: seg2, 3: seg3, 4: seg4, 5: seg5, 6: seg6, 7: seg7, 8: seg8, 9: seg9}


def record(seg_idx, browser):
    OUT.mkdir(parents=True, exist_ok=True)
    ctx = browser.new_context(
        viewport=VIEW,
        record_video_dir=str(OUT),
        record_video_size=VIEW,
    )
    page = ctx.new_page()
    log(f"===== SEG {seg_idx} 开始录制 =====")
    try:
        page.goto(URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(6000)
        SEGS[seg_idx](page)
    except Exception as e:
        log(f"SEG {seg_idx} 异常: {e}")
        shot(page, f"seg{seg_idx}_error")
    finally:
        video_path = page.video.path() if page.video else None
        ctx.close()  # close 后 video 才落盘完整
        log(f"SEG {seg_idx} 完成，video={video_path}")
        if video_path:
            final = OUT / f"seg_{seg_idx}.webm"
            Path(video_path).replace(final)
            log(f"  → {final}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seg", default="", help="N 或 A-B")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()
    if args.all:
        idxs = list(range(1, 10))
    elif "-" in args.seg:
        a, b = args.seg.split("-")
        idxs = list(range(int(a), int(b) + 1))
    elif args.seg:
        idxs = [int(args.seg)]
    else:
        sys.exit("需要 --seg N / --seg A-B / --all")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        for i in idxs:
            record(i, browser)
        browser.close()
    log("全部录制任务结束")


if __name__ == "__main__":
    main()
