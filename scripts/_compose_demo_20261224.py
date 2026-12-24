# -*- coding: utf-8 -*-
"""合成 MoreHand 演示视频：标题卡 + 9 段操作（配 TTS 旁白）+ 片尾卡 → 1080p MP4。

每段时长 = 旁白时长 + HOLD 秒（尾部消化时间）：
  视频更长 -> trim 前 target 秒（开头是操作主体，尾部多为等待）
  视频更短 -> 最后一帧延长（tpad）
输出：资料/_构建/rec_20261224/MoreHand-演示视频.mp4
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent.parent if False else Path(r"C:\Users\Administrator\ai_research_agent")
BASE = ROOT / "资料" / "_构建" / "rec_20261224"
VIDEO = BASE / "video"
AUDIO = BASE / "audio"
WORK = BASE / "work"
FINAL = BASE / "MoreHand-演示视频.mp4"

FF = Path(r"C:\Users\Administrator\anaconda3\envs\ai_research\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe")
HOLD = 5.0
W, H = 1920, 1080


def run(cmd):
    r = subprocess.run([str(FF), "-y", *cmd], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-1500:])
        raise SystemExit(f"ffmpeg 失败: {' '.join(cmd[:6])}…")
    return r


def dur(path):
    r = subprocess.run([str(FF), "-i", str(path)], capture_output=True, text=True)
    for line in r.stderr.splitlines():
        if "Duration:" in line:
            t = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = t.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    raise SystemExit(f"读不到时长: {path}")


def make_card(path, title, sub, footer):
    img = Image.new("RGB", (W, H), (15, 32, 56))
    d = ImageDraw.Draw(img)
    f1 = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 92)
    f2 = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 40)
    f3 = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 30)
    for font, text, y, fill in [
        (f1, title, 420, (240, 246, 252)),
        (f2, sub, 560, (156, 186, 214)),
        (f3, footer, 950, (120, 148, 176)),
    ]:
        bb = d.textbbox((0, 0), text, font=font)
        d.text(((W - (bb[2] - bb[0])) / 2, y), text, font=font, fill=fill)
    img.save(path)


def compose_seg(i):
    v = VIDEO / f"seg_{i}.webm"
    a = AUDIO / f"seg_{i}.mp3"
    out = WORK / f"part_{i}.mp4"
    vd, ad = dur(v), dur(a)
    target = max(ad + 5, min(vd, ad * 1.8))
    print(f"seg_{i}: video={vd:.1f}s audio={ad:.1f}s -> target={target:.1f}s")
    if vd > target + 0.3:
        # 快进保全内容（不裁剪），等价于 setpts 缩放
        k = target / vd
        run(["-i", str(v), "-i", str(a),
             "-filter_complex",
             f"[0:v]setpts={k:.5f}*PTS,scale={W}:{H},fps=30,format=yuv420p[v];"
             f"[1:a]apad=whole_dur={target:.3f},aresample=48000[a]",
             "-map", "[v]", "-map", "[a]", "-t", f"{target:.3f}",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
             "-c:a", "aac", "-b:a", "128k", str(out)])
    else:
        # 最后一帧延长到 target
        run(["-i", str(v), "-i", str(a),
             "-filter_complex",
             f"[0:v]scale={W}:{H},fps=30,tpad=stop_mode=clone:stop_duration={target - vd:.3f},format=yuv420p[v];"
             f"[1:a]apad=whole_dur={target:.3f},aresample=48000[a]",
             "-map", "[v]", "-map", "[a]", "-t", f"{target:.3f}",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
             "-c:a", "aac", "-b:a", "128k", str(out)])
    return out, target


def card_clip(png, seconds, out):
    run(["-loop", "1", "-i", str(png), "-f", "lavfi",
         "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
         "-t", f"{seconds:.3f}",
         "-vf", f"scale={W}:{H},fps=30,format=yuv420p",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
         "-c:a", "aac", "-shortest", str(out)])
    return out


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    title_png = WORK / "title.png"
    end_png = WORK / "end.png"
    make_card(title_png, "MoreHand", "意图驱动 · 抗幻觉 · 全流程", "面向科研全流程的智能体系统")
    make_card(end_png, "谢谢各位评委老师", "MoreHand —— 让科研全流程可信、可核查、可复现", "演示完毕")

    parts = []
    parts.append(card_clip(title_png, 4.0, WORK / "part_0_title.mp4"))
    for i in range(1, 10):
        p, t = compose_seg(i)
        parts.append(p)
    parts.append(card_clip(end_png, 6.0, WORK / "part_10_end.mp4"))

    lst = WORK / "concat.txt"
    lst.write_text("\n".join(f"file '{p.as_posix()}'" for p in parts), encoding="utf-8")
    print("拼接", len(parts), "段…")
    run(["-f", "concat", "-safe", "0", "-i", str(lst),
         "-c:v", "libx264", "-preset", "medium", "-crf", "20",
         "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
         str(FINAL)])
    total = dur(FINAL)
    print(f"\n✅ 成品: {FINAL}")
    print(f"总时长: {int(total//60)} 分 {total%60:.1f} 秒")


if __name__ == "__main__":
    main()
