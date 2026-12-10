# 用词云读懂"十五五"规划建议

把一份规划建议文本，清洗 → 分词 → 停用词过滤 → 生成**三种形状**的词云，再统计**前 18 个高频词**画成柱状图，直观看出文本在强调什么。

## 功能

1. **读取语料**：`data/作业.txt`（含 HTML 残留，模拟从网页复制正文的真实场景）
2. **清洗**：去 `<p>` 等 HTML 标签、实体、多余空白
3. **分词**：jieba 分词 + 领域停用词（规划文本高频套话如"坚持/加快/推进"单独过滤）+ 通用停用词
4. **三种形状词云**：
   - 矩形词云（基础款）
   - 圆形蒙版词云
   - "十五五"文字蒙版词云（词只填在三个字的笔画里）
5. **前 18 高频词柱状图**

## 目录结构

```
wordcloud-155-plan/
├── wordcloud_155.py      # 主程序
├── generate_corpus.py    # 生成模拟语料
├── requirements.txt
├── data/
│   └── 作业.txt          # 模拟规划建议文本
├── output/               # 运行产物
│   ├── wordcloud_rect.png
│   ├── wordcloud_circle.png
│   ├── wordcloud_text155.png
│   ├── top18_bar.png
│   └── summary.json
└── docs/
    └── 实验报告.docx
```

## 快速开始

```bash
pip install -r requirements.txt

# 1) 生成模拟语料
python generate_corpus.py

# 2) 生成词云与柱状图
python wordcloud_155.py
```

> 中文字体默认使用 `C:\Windows\Fonts\msyh.ttc`（微软雅黑）。其他系统请修改 `wordcloud_155.py` 顶部的 `FONT` 路径。

## 成果预览

| 产物 | 说明 |
|---|---|
| `wordcloud_rect.png` | 矩形词云 |
| `wordcloud_circle.png` | 圆形蒙版词云 |
| `wordcloud_text155.png` | "十五五"文字蒙版词云 |
| `top18_bar.png` | 前 18 高频词横向柱状图 |
| `summary.json` | 词频统计与产物路径 |

## 说明

- 语料为课程实验自造的模拟文本，**不代表任何官方文件**，仅用于演示词云分析流程。
- 词云字号大小 = 词频高低；停用词过滤掉套话后，保留下来的词更能反映文本关注点。
