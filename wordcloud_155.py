# -*- coding: utf-8 -*-
"""
实验B · 用词云读懂"十五五"规划建议
=====================================
流程：
  1. 读取 data/作业.txt（模拟语料，含 HTML 残留）
  2. 清洗 HTML 标签 / 实体 / 空白
  3. jieba 分词 + 自定义停用词过滤
  4. wordcloud 生成三种形状词云：
       - 矩形词云（基础款）
       - 圆形蒙版词云
       - "十五五"文字蒙版词云
  5. 统计前 18 个高频词，绘制柱状图
  6. 输出 summary.json + 运行日志

运行：python wordcloud_155.py
"""
import os
import re
import json
from collections import Counter

import jieba
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(BASE, "data", "作业.txt")
OUT = os.path.join(BASE, "output")
FONT = r"C:\Windows\Fonts\msyh.ttc"
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"

# 针对规划文本的领域停用词（在通用停用词基础上补充）
EXTRA_STOP = set("""
的 了 和 是 在 要 要 坚持 加快 推进 推动 全面 建设 发展 实现 促进 完善 加强 深化 健全
提高 提升 增强 优化 构建 加快 更 高 水平 重要 基本 更加 必须 坚持 不断 进一步 加快
以及 有关 进行 具有 通过 对于 关于 其中 其他 各类 各项 相关 有力 有效 充分 切实
我们 我国 国家 中国 方面 领域 工作 任务 要求 目标 举措 政策 措施 机制 体系 格局
坚持 保持 形成 发挥 保障 支持 鼓励 引导 规范 强化 着力 突出 统筹 协调 实施 落实
""".split())

STOP = EXTRA_STOP
DUP_WS = re.compile(r"\s+")
TAG = re.compile(r"<[^>]+>")
ENTITY = re.compile(r"&[a-zA-Z]+;|&#\d+;")


def load_stopwords():
    """通用停用词（与实验A共享一份精简集）"""
    common = set("""
的 了 和 是 在 我 有 就 不 人 都 一 上 也 很 到 说 要 去 你 会 着 没有 看 好 自己
这 那 他 她 它 我们 你们 他们 这个 那个 可以 因为 所以 但是 如果 虽然 然后 而且
并且 或者 还是 就是 不是 这样 那样 什么 怎么 为什么 如何 一些 一下 已经 能够
需要 进行 通过 对于 关于 以及 其中 其他 这种 那种 时候 问题 方面 情况 过程
方式 方法 内容 部分 非常 比较 更加 特别 主要 重要 真正 确实 其实 可能 应该
必须 一定 总是 经常 往往 只是 不能 不会 不要 还有 因此 然而 不过 另外 例如
比如 等等 之后 之前 以后 以前 现在 目前 同时 一样 这么 那么 为了 由于 根据
按照 无论 不管 即使 只要 只有 除了 而是 就是 这是 那是 一种 一些 有些 每个
各个 所有 全部 整个 之间 之中 第一 第二 第三 首先 其次 最后 总结 来说 而言
的话 东西 事情 地方 时间 今天 明天 昨天 大家 本身 觉得 认为 知道 看到 想到
""".split())
    return common | STOP


def clean(raw: str):
    t = TAG.sub("", raw)
    t = ENTITY.sub(" ", t)
    t = DUP_WS.sub("", t)
    return t


def tokenize(text: str, stop):
    words = []
    for w in jieba.cut(text):
        w = w.strip()
        if len(w) < 2:
            continue
        if w in stop:
            continue
        if not re.search(r"[\u4e00-\u9fff]", w):
            continue
        words.append(w)
    return words


def make_mask_circle(size=1000):
    """圆形蒙版：黑=可绘制(会被填词)，白=留空。
    留出足够边距，圆形才明显。"""
    img = Image.new("L", (size, size), 255)   # 白底
    d = ImageDraw.Draw(img)
    m = int(size * 0.12)                       # 12% 边距
    d.ellipse([m, m, size - m, size - m], fill=0)  # 圆内涂黑
    return np.array(img)


def make_mask_text(text="十五五", size=(1200, 800)):
    """文字蒙版：白底黑字 -> 只在字的笔画里填词。
    字号按画布宽度自动缩放，保证三个字完整放下且留边距。"""
    img = Image.new("L", size, 255)
    d = ImageDraw.Draw(img)
    # 目标：整行文字占据画布宽度约 80%
    target_w = int(size[0] * 0.80)
    font_size = 100
    font = ImageFont.truetype(FONT_BOLD, font_size)
    # 二分找合适字号
    lo, hi = 60, 700
    while lo < hi:
        mid = (lo + hi + 1) // 2
        f = ImageFont.truetype(FONT_BOLD, mid)
        bb = d.textbbox((0, 0), text, font=f)
        if (bb[2] - bb[0]) <= target_w:
            lo = mid
            font_size = mid
        else:
            hi = mid - 1
    font = ImageFont.truetype(FONT_BOLD, font_size)
    bbox = d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((size[0] - tw) / 2 - bbox[0], (size[1] - th) / 2 - bbox[1]),
           text, font=font, fill=0)
    return np.array(img)


def gen_wc(freq, out_path, mask=None, title=""):
    from wordcloud import WordCloud
    if mask is not None:
        h, w = mask.shape
    else:
        h, w = 640, 1000
    wc = WordCloud(
        font_path=FONT,
        width=w, height=h,
        background_color="white",
        max_words=200,
        mask=mask,
        colormap="tab10",
        prefer_horizontal=0.9,
        contour_width=0,
    ).generate_from_frequencies(freq)
    wc.to_file(out_path)
    return out_path


def crop_to_circle(path, size, margin_ratio=0.12):
    """把词云图片圆外区域涂白，保证词不溢出圆形边界。
    wordcloud 只校验词的锚点，边缘词会越界，这里做一次干净裁剪。"""
    img = Image.open(path).convert("RGB")
    w, h = img.size
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    m = int(min(w, h) * margin_ratio)
    d.ellipse([m, m, w - m, h - m], fill=255)
    white = Image.new("RGB", (w, h), (255, 255, 255))
    img = Image.composite(img, white, mask)
    img.save(path)


def bar_chart(top18, out_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
    plt.rcParams["axes.unicode_minus"] = False

    words = [w for w, _ in top18][::-1]
    counts = [c for _, c in top18][::-1]
    fig, ax = plt.subplots(figsize=(10, 7), dpi=120)
    bars = ax.barh(words, counts, color="#3b7dd8")
    ax.set_xlabel("出现次数", fontsize=13)
    ax.set_title("“十五五”规划建议 · 前 18 个高频词", fontsize=16, pad=12)
    for b, c in zip(bars, counts):
        ax.text(b.get_width() + 0.3, b.get_y() + b.get_height() / 2,
                str(c), va="center", fontsize=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out_path


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 60)
    print("实验B · 用词云读懂“十五五”规划建议")
    print("=" * 60)

    with open(CORPUS, "r", encoding="utf-8") as f:
        raw = f.read()
    print(f"\n[1] 读取语料：{len(raw)} 字符")

    text = clean(raw)
    print(f"[2] 清洗 HTML 后：{len(text)} 字符（去除 {len(raw)-len(text)} 字符噪声）")

    stop = load_stopwords()
    words = tokenize(text, stop)
    freq = Counter(words)
    print(f"[3] 分词完成：总词数 {len(words)}，不同词 {len(freq)}")
    print("    Top10:", freq.most_common(10))

    # 三种形状词云
    fdict = dict(freq.most_common(200))
    p1 = gen_wc(fdict, os.path.join(OUT, "wordcloud_rect.png"))
    print(f"[4] 矩形词云 -> {p1}")
    p2 = gen_wc(fdict, os.path.join(OUT, "wordcloud_circle.png"), mask=make_mask_circle())
    crop_to_circle(p2, 1000)
    print(f"[5] 圆形蒙版词云 -> {p2}")
    p3 = gen_wc(fdict, os.path.join(OUT, "wordcloud_text155.png"), mask=make_mask_text())
    print(f"[6] “十五五”文字蒙版词云 -> {p3}")

    # 前18柱状图
    top18 = freq.most_common(18)
    p4 = bar_chart(top18, os.path.join(OUT, "top18_bar.png"))
    print(f"[7] 前18高频词柱状图 -> {p4}")

    # 输出
    result = {
        "原始字符": len(raw),
        "清洗后字符": len(text),
        "总词数": len(words),
        "不同词数": len(freq),
        "Top18": [{"词": w, "次数": c} for w, c in top18],
        "Top50": [{"词": w, "次数": c} for w, c in freq.most_common(50)],
        "产物": {
            "矩形词云": "output/wordcloud_rect.png",
            "圆形词云": "output/wordcloud_circle.png",
            "文字蒙版词云": "output/wordcloud_text155.png",
            "前18柱状图": "output/top18_bar.png",
        },
    }
    with open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"\n[8] 完成，产物在：{OUT}")


if __name__ == "__main__":
    main()
