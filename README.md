# X 长读 · X LONGREADS

> 收录 X 上值得精读的长文

把 X 上质量过硬的长文与长帖搬下来，补上中文翻译、原始图表与结构化目录，做成可读、可检索、可收藏的静态长读页。每篇保留原文出处、作者与译者署名。

**在线访问：** https://yun-ai-base.github.io/ai-10x-2027/

## 收录目录

- [2027 年，AI 的 10 倍加速](articles/ai-10x-2027/) — Elad Gil · @hazelkahlil · 24 节 / 12 图 / 5,739 字

## 目录结构

```
index.html                      收录目录首页（由生成器输出）
articles/<slug>/index.html      每篇文章的长读页（由生成器输出）
assets/site.css                 全站样式（暖纸 / 朱红 / 深浅主题）
assets/site.js                  全站脚本（主题、进度、目录高亮、灯箱、首页筛选）
assets/img/                     文章图表与封面（本地化，避免外链失效）
content/site.json               站点信息
content/articles/<slug>.json    每篇文章数据（元信息 + 正文 blocks + 图片 + 速览）
build_site.py                   生成器
```

## 新增一篇收录

1. 在 `content/articles/` 新建 `<slug>.json`，字段可参照 `content/articles/ai-10x-2027.json`（`title / title_en / author / translator / source / tags / summary / cover / hero_stats / brief / source_rows / intro / sections / signature`）。
2. 图片放到 `assets/img/`，正文图片 block 写 `{"type": "img", "mediaId": "...", "caption": "..."}`，生成器会引用 `assets/img/<mediaId>.jpg`。
3. 在仓库根目录执行：

```bash
python build_site.py
```

生成器会重建 `index.html`、全部 `articles/<slug>/index.html` 与 `sitemap.xml`。首页按原文日期倒序排列，最新一篇作为头条卡片，其后的进入两列卡片；收录满 2 篇后自动出现标签筛选与关键词搜索。

## 版权说明

- 原文版权归原作者所有，中文翻译版权归译者所有。
- 每篇文章在 `source_rows` 与页脚保留原文链接、作者、译者与「仅供学习交流」声明。
- 如需下架某篇，删除 `content/articles/<slug>.json`、对应 `articles/<slug>/` 与图片后重新生成并提交即可。
