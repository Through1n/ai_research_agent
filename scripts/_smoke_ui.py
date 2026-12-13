"""UI 渲染冒烟测试（进程内 AppTest，不启动 streamlit server）。

用法：
    python scripts/_smoke_ui.py            # 标准：渲染全部页面
    python scripts/_smoke_ui.py --heavy    # 额外触发本地重操作（建图/演示数据）

说明：
- 只验证「渲染不抛异常」（演示路径零崩溃），不校验视觉样式；
- 第 [4] 阶段故障注入验证降级提示：Round 19 后台化后，长任务按钮点击只是提交，
  必须轮询任务终态并手动 at.run() 驱动 bg_consume 交付，降级提示才会出现——
  不驱动 = 断言永真（假绿），见 _click_bg_and_deliver 注释；
- 网络相关按钮（arXiv/PubMed/DuckDuckGo）不在冒烟范围内，避免演示机断网时长时间阻塞；
- 用 streamlit.testing.v1.AppTest 捕获异常，异常会被 ui/common.py safe_render 兜底，
  因此 at.exception 为空 = 页面级错误边界生效。
"""
import os
import sys
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from streamlit.testing.v1 import AppTest  # noqa: E402

# 菜单常量以 ui/sidebar.py 为唯一真源，**不在本文件复制一份**。
# 背景：此前这里硬编码了 MENU 副本，Round 9「术语中文化」重命名菜单项后，
# 脚本的副本与线上长期不一致 → 导航定位失败 → 9 条按钮断言全部被"跳过" →
# 冒烟输出 ✅ 却是假绿。复制常量等于埋一颗必然引爆的雷。
from ui.sidebar import MENU  # noqa: E402
# 演示按钮文案以 config.DEMO_PAPERS 为唯一真源：语料篇数变化时脚本自动跟随，
# 不再硬编码「（6 篇）」——否则加语料后定位失败、断言静默跳过变假绿。
from config import DEMO_PAPERS as _DEMO_PAPERS  # noqa: E402
DEMO_BTN = f"一键加载演示数据（{len(_DEMO_PAPERS)} 篇）"

HEAVY = "--heavy" in sys.argv


def _app_route_keys():
    """静态解析 app.py 的 _PAGES 路由键（不执行 app.py，避免副作用）。"""
    import ast
    try:
        with open(os.path.join(ROOT, "app.py"), encoding="utf-8") as f:
            tree = ast.parse(f.read())
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Dict):
                for t in node.targets:
                    if isinstance(t, ast.Name) and t.id == "_PAGES":
                        return [k.value for k in node.value.keys
                                if isinstance(k, ast.Constant)]
    except Exception:
        pass
    return []


ROUTES = _app_route_keys()

# 页面别名的关键词表：本脚本的用例表沿用「图标当页面标识」（🤖=总助手 …），
# 但菜单文案已是纯中文，故按关键词把标识映射回 MENU 里的真实项。
# 这样菜单再改名也不会让用例静默跳过（旧版按 emoji 前缀匹配，改名即全绿假象）。
_ROUTE_KW = {"🤖": "总助手", "📁": "文献库", "💬": "问答", "📖": "阅读",
             "🔍": "检索", "🕸️": "图谱", "✍️": "写作", "🏗️": "架构", "💡": "创新"}


def _page_of(route):
    """把用例里的页面标识（图标或菜单文案）解析成 MENU 里的一项。"""
    if route in MENU:
        return route
    kw = _ROUTE_KW.get(route)
    if not kw:
        return None
    return next((m for m in MENU if kw in m), None)


MENU_BY_ROUTE = {r: _page_of(r) for r in _ROUTE_KW}


def _new():
    t0 = time.time()
    at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=180)
    at.run()
    return at, time.time() - t0


def _report(tag, at, dt, problems):
    errs = [str(e.value)[:200] for e in at.exception]
    print(f"  [{tag}] {dt:6.1f}s  exception={len(errs)}")
    for e in errs[:5]:
        print(f"      ✗ {e}")
        problems.append((tag, e))
    return errs


def _menu_radio(at, label):
    """定位「含有该菜单项」的 radio。

    不再假设导航只有唯一一个 radio：重构后导航拆成了主区 radio +
    「ℹ️ 关于本系统」折叠区里的第二个 radio，旧写法 `options == MENU` 恒不成立。
    按「选项包含目标项」匹配，后续再拆分组也不至于静默失效。
    """
    for r in at.radio:
        try:
            if label in list(r.options):
                return r
        except Exception:
            continue
    return None


def _goto(at, label, problems=None):
    """切换到指定菜单项。定位失败必须记为问题——宁可报错，不可静默跳过。"""
    r = _menu_radio(at, label)
    if r is not None:
        r.set_value(label).run()
        # 结算回合：真实浏览器在"点击 → 重跑"之后还会完成一次渲染，中间态才对用户可见。
        # 少这一步，导航清理逻辑与下一次点击会被压进同一次 run，测出浏览器上不存在的假故障。
        at.run()
        return True
    # 折叠区「关于本系统」是按钮导航（radio 有选中态，与共享导航状态冲突）
    for b in at.button:
        if b.label.strip() == label.strip():
            try:
                b.click().run()
                at.run()      # 同上：补一次结算渲染回合
                return True
            except Exception as e:      # 例如正好停在当页被 disabled
                if problems is not None:
                    problems.append((label, "导航按钮不可点击：%s" % e))
                return False
    msg = "菜单项不可达（导航定位失败）：%s" % label
    print("  ✗ " + msg)
    if problems is not None:
        problems.append((label, msg))
    return False


def _click(at, label):
    """按 label 点击按钮，返回是否点中。"""
    for b in at.button:
        if b.label.strip() == label.strip():
            b.click().run()
            return True
    return False


def _miss(problems, tag, msg):
    """统一的「断言未执行」记账入口。"""
    print("  ✗ " + msg)
    problems.append((tag, msg))


def _drain_tasks(timeout=30):
    """等进程级任务池排空（各 case 共用 services/tasks.py 线程池，MAX_PARALLEL=2）。

    上一 case 的后台任务若仍在跑，会占住并发槽位并让下一 case 的提交去排队，
    闸门断言（按钮禁用）就会出现与时序相关的假失败。
    """
    from services import tasks as _tasks
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            if _tasks.active_count() == 0:
                return True
        except Exception:
            return False
        time.sleep(0.3)
    return False


def _collect(at):
    """收集当轮渲染的异常与友好提示（error/warning）。"""
    errs = [str(e.value)[:200] for e in at.exception]
    friend = [w.value[:70] for w in at.error] + [w.value[:70] for w in at.warning]
    return errs, friend


def _click_bg_and_deliver(at, btn, problems, timeout=60):
    """点击按钮并（若提交了后台任务）驱动到终态 + 交付，返回 (errs, friend)。

    Round 19 后台化后，多数长任务按钮点击只是**提交**：worker 在线程里跑，
    降级提示要等任务终态、下一轮渲染被 bg_consume 交付才出现。单轮 at.run()
    看不到任何提示——若不驱动交付，「验证降级提示」会退化成永真（假绿：
    打印「✗ 未降级」却因 friend 为空而不记账，总结仍是 ✅）。

    两个时序陷阱（都实测踩过，动这段代码前先读）：
    1. **内联路径不能补 at.run()**：点击那一轮就已渲染结果，再跑一轮会把瞬态的
       st.error/st.warning 冲掉（case 7「版本差异」因此从「友好提示=有」翻成「无」）。
       提交检测也不靠额外 run——bg_submit 在点击回调内同步落 _TASKS。
    2. **后台交付要逐轮取并集**：flash 是「渲染即 pop」，第一轮驱动 run 交付时
       出现，第二轮就被 render_flash 清空（探针实证）。只在最后一轮收集会两手空空。

    返回 (None, None) 表示按钮根本没找到（调用方记 _miss）。
    """
    from services import tasks as _tasks
    if not any(b.label.strip() == btn.strip() for b in at.button):
        return None, None
    try:
        before = {t["id"] for t in _tasks.snapshot(limit=100)}
    except Exception:
        before = set()
    try:
        _click(at, btn)
    except Exception as e:
        problems.append((btn, "点击失败：%s" % str(e)[:150]))
        return [str(e)[:150]], []
    try:
        new = [t for t in _tasks.snapshot(limit=100) if t["id"] not in before]
    except Exception:
        new = []
    if not new:
        return _collect(at)          # 内联路径：点击轮即结果，禁止补 run
    tid = new[-1]["id"]
    t0 = time.time()
    final = None
    while time.time() - t0 < timeout:
        try:
            final = _tasks.get(tid)
        except Exception:
            final = None
        if final and final.get("state") in ("done", "error"):
            break
        time.sleep(0.3)
    if not final or final.get("state") not in ("done", "error"):
        problems.append((btn, "后台任务 %ss 未进入终态：%s" % (timeout, (final or {}).get("state"))))
        return ["后台任务未终态"], []
    errs_all, friend_all = [], []
    for _ in range(3):
        at.run()                     # 驱动渲染回合：bg_consume 交付（flash 在此出现）
        e, f = _collect(at)
        for x in e:
            if x not in errs_all:
                errs_all.append(x)
        for x in f:
            if x not in friend_all:
                friend_all.append(x)
        if friend_all or errs_all:
            break
    return errs_all, friend_all


def _inject():
    """故障注入：把外部依赖替换成必崩函数，验证页面是否给出友好提示而非 Traceback。"""
    def boom(msg):
        def _f(*a, **k):
            raise RuntimeError(msg)
        return _f

    import core.agent as _agent
    import services.extern as _extern
    import services.graph as _graph
    import services.library as _library
    import services.track as _track
    import tools.definitions as _defs

    _extern.search_arxiv = boom("模拟断网：arXiv 不可达")
    _extern.latest_arxiv = boom("模拟断网：arXiv 不可达")
    _extern.search_pubmed = boom("模拟断网：PubMed 不可达")
    _extern.web_search = boom("模拟断网：DuckDuckGo 不可达")
    _track.fetch_track = boom("模拟断网：追踪抓取失败")
    _defs._ingest_arxiv_paper = boom("模拟断网：PDF 下载失败")
    _defs.t_batch_download = boom("模拟断网：批量下载失败")
    _library.version_diff = boom("模拟大模型不可用：额度耗尽")
    _graph.build_graph = boom("模拟 embedding 服务异常")
    _agent.run = boom("模拟大模型调用超时")


def _seed_inputs(at, seeds):
    """给文本框/文本域填值（不填会因为空值守卫而绕开待验证的失败路径）。"""
    filled = set()
    for w in list(at.text_input) + list(at.text_area):
        try:
            k = getattr(w, "key", None)
            if k in seeds and k not in filled:
                w.set_value(seeds[k]).run()
                filled.add(k)
        except Exception:
            continue


def phase_fault(problems):
    print("\n[4] 故障注入：验证降级提示而非 Traceback")
    import time
    _inject()
    _search, _lib, _graph = "🔍", "📁", "🕸️"
    cases = [
        (_search, "搜索 arXiv"),
        (_search, "🔍 PubMed"),
        (_search, "🔍 DuckDuckGo"),
        (_search, "✨ 刷新并推荐"),
        (_search, "🔄 运行一次追踪"),
        (_search, "🚀 批量下载入库"),
        (_lib, "🔍 对比 1706.03762 版本差异"),
        (_graph, "构建引用图谱"),
        (_graph, "📝 一键生成领域综述"),
    ]
    input_seed = {
        "aq": "transformer",            # arXiv 检索关键词
        "pq": "protein",                # PubMed 关键词
        "wq": "large language model",   # 网页搜索关键词
        "bt": "Attention Is All You Need\nBERT",   # 批量下载标题
        "qrefs": "[1] Vaswani et al. Attention is all you need.",  # 引用含金量
        "trk_topics": "cs.AI, cs.CL",   # 订阅话题
    }
    for i, (route, btn) in enumerate(cases):
        page = _page_of(route)
        if page is None:
            _miss(problems, route, "路由键 %s 无对应菜单项" % route)
            continue
        try:
            if not _drain_tasks():
                problems.append((btn, "上一 case 的后台任务 30s 未排空，闸门断言可能假失败"))
            at, _ = _new()
            _click(at, DEMO_BTN)
            if not _goto(at, page, problems):
                continue
            _seed_inputs(at, input_seed)
            t0 = time.time()
            errs, friend = _click_bg_and_deliver(at, btn, problems)
            if errs is None:
                _miss(problems, btn, "按钮未找到（断言未执行）：%s @ %s" % (btn, page))
                continue
            dt = time.time() - t0
            ok = (not errs) and bool(friend)
            print(f"  [{i+1}/{len(cases)}] {btn[:24]:<26} {dt:5.1f}s  exception={len(errs)} "
                  f"友好提示={'有' if friend else '无'}  {'OK' if ok else '✗ 未降级'}")
            for e in errs[:3]:
                print(f"      ✗ {e}")
                problems.append((btn, e))
            # 记账条件修正（Round 19 假绿事故）：此前写的是 `if not ok and friend`，
            # 导致「无异常也无友好提示」——恰恰是降级失效最典型的形态——反而不记账，
            # 打印「✗ 未降级」的同时总结仍输出 ✅。现在只要未通过就记。
            if not ok:
                problems.append((btn, "未给出友好提示（降级验证未通过）"
                                       if not friend else "降级验证未通过（有提示但有异常）"))
        except Exception as e:
            print(f"  [{btn}] 注入阶段异常：{str(e)[:200]}")
            problems.append((btn, str(e)))


def main():
    problems = []
    print("=" * 72)
    print("AI4S UI 冒烟测试 (AppTest in-process)　heavy=%s" % HEAVY)
    print("=" * 72)

    # ---------- 0. 覆盖检查：每个菜单项都必须有对应页面路由 ----------
    print("\n[0] 覆盖检查")
    orphan = [m for m in MENU if not any(m.startswith(r) for r in ROUTES)]
    if orphan:
        _miss(problems, "覆盖检查", "菜单项无页面路由（点了会落到空路由页）：%s" % orphan)
    else:
        print(f"  ✅ {len(MENU)} 个菜单项全部有路由；解析到 {len(ROUTES)} 条 _PAGES 键")

    # ---------- 0b. 导航回归：落地页正确 + 每项都能真正切换到位 ----------
    # 曾经的教训：「逐个 radio 能不能找到」和「页面有没有真的切过去」是两回事。
    # 渲染异常为 0 不代表路由正确 —— 首渲染跳错页、点了导航不切换，at.exception
    # 都是空的。这里直接断言 session_state["menu"] 落到预期值。
    print("\n[0b] 导航回归")
    try:
        at, _ = _new()

        def _cur_menu(at_):
            try:
                return at_.session_state["menu"]
            except Exception:
                return None

        landed = _cur_menu(at)
        if landed != MENU[0]:
            _miss(problems, "落地页", "首次渲染落在 %r，应为 %r" % (landed, MENU[0]))
        else:
            print("  ✅ 首次渲染落地页 = %s" % MENU[0])
        for label in MENU:
            if not _goto(at, label, problems):
                continue
            got = _cur_menu(at)
            if got != label:
                _miss(problems, "导航切换", "选中 %r 但 menu=%r" % (label, got))
        if not [p for p in problems if p[0] == "导航切换"]:
            print("  ✅ %d 项导航均真正切换到位" % len(MENU))
    except Exception as e:
        _miss(problems, "导航回归", str(e)[:200])

    # ---------- 1. 各页面独立渲染 ----------
    print("\n[1] 逐页渲染（空库状态）")
    for i, label in enumerate(MENU):
        try:
            at, dt = _new()
            if _goto(at, label, problems):
                _report(label, at, dt, problems)
        except Exception as e:
            print(f"  [{label}] 冒烟脚本自身异常：{str(e)[:200]}")
            problems.append((label, str(e)))

    # ---------- 2. 加载演示数据后全量渲染 ----------
    print("\n[2] 加载演示数据后逐页渲染")
    try:
        at, dt = _new()
        if not _click(at, DEMO_BTN):
            _miss(problems, "sidebar", "未找到「一键加载演示数据」按钮")
        else:
            print(f"  加载耗时 {dt:.1f}s")
        for label in MENU:
            at.run()
            t0 = time.time()
            if _goto(at, label, problems):
                _report(label, at, time.time() - t0, problems)
    except Exception as e:
        print("  演示数据阶段异常：" + str(e)[:200])
        traceback.print_exc()
        problems.append(("demo-load", str(e)))

    # ---------- 3. 本地重操作（可选） ----------
    if HEAVY:
        print("\n[3] 本地重操作（无外网依赖，先加载演示数据）")
        heavy_ops = [
            ("🕸️", "构建引用图谱"),
            ("🕸️", "🎭 演示模式示意图谱"),
            ("🕸️", "📝 一键生成领域综述"),
            ("📁", "全方位解析（标题树/表格/图表）"),
        ]
        for route, btn in heavy_ops:
            page = _page_of(route)
            if page is None:
                _miss(problems, route, "路由键 %s 无对应菜单项" % route)
                continue
            try:
                at, _ = _new()
                if not _click(at, DEMO_BTN):
                    _miss(problems, "sidebar", "演示数据按钮未找到")
                    continue
                if not _goto(at, page, problems):
                    continue
                t0 = time.time()
                if not _click(at, btn):
                    _miss(problems, btn, "按钮未找到（断言未执行）：%s @ %s" % (btn, page))
                    continue
                dt = time.time() - t0
                at.run()                      # 再跑一轮，检查结果渲染是否稳定
                _report(f"{page} / {btn}", at, dt, problems)
                print(f"      success={len(at.success)} warning={len(at.warning)} "
                      f"error={len(at.error)} info={len(at.info)}")
            except Exception as e:
                print(f"  [{page}/{btn}] 异常：{str(e)[:200]}")
                problems.append((btn, str(e)))
    else:
        print("\n[3] 本地重操作：已跳过（加 --heavy 启用）")

    phase_fault(problems)

    # ---------- 汇总 ----------
    print("\n" + "=" * 72)
    if problems:
        print(f"❌ 冒烟未全绿：{len(problems)} 处问题")
        for tag, msg in problems[:20]:
            print(f"   - {tag}: {msg[:160]}")
        return 1
    print("✅ 冒烟通过：全部页面 0 未捕获异常")
    return 0


if __name__ == "__main__":
    sys.exit(main())
