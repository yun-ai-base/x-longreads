# X 长读 · X LONGREADS

> 收录 X 上值得精读的长文

把 X 上质量过硬的长文与长帖搬下来，补上中文翻译、原始图表与结构化目录，做成可读、可检索、可收藏的静态长读页。每篇保留原文出处、作者与译者署名。

**在线访问：** https://yun-ai-base.github.io/x-longreads/

## 收录目录

- [2026 最后几天：不看完这 10+ 篇 X 爆文，2027 大概率只是复制粘贴](articles/2026-x-best-reads/) — 0xMushroom_ · 7 节 / 3,614 字
- [在没人认识你的时候，如何在 X 上成长](articles/grow-on-x-from-zero/) — Maxim Levoshin · Maxim Levoshin（作者自译） · 27 节 / 15 图 / 17,588 字
- [如何逃离老鼠赛跑：90 天破除收入天花板的完整地图](articles/escape-the-rat-race/) — Noah · 蛋黄堡 · 11 节 / 8 图 / 16,490 字
- [2027 年，AI 的 10 倍加速](articles/ai-10x-2027/) — Elad Gil · @hazelkahlil · 24 节 / 12 图 / 5,739 字
- [15 分钟吃透 10 年：顶层 1% 投资者的底层思维](articles/think-like-top-1-investors/) — The Kobeissi Letter · 蛋黄堡 · 8 节 / 11 图 / 4,984 字
- [大脑说明书：每天的重复，正在悄悄决定你会成为谁](articles/neuroplasticity/) — alexei · MarkBai｜鲸鱼娘的人类运营 · 19 节 / 1 图 / 7,523 字
- [我 30 岁了：如果 20 多岁感到迷茫，请读这篇](articles/lost-in-20s/) — Dan Koe · NathanWu AI 工作流 · 5 节 / 5 图 / 7,211 字
- [你这辈子，只需要富一次](articles/game-of-money/) — Noah · 蛋黄堡 · 8 节 / 7 图 / 10,259 字
- [快到别人以为开了挂的万能学习法](articles/learn-anything-fast/) — mscIzzz · momoai · 5 节 / 2 图 / 4,803 字
- [如何用 1 天时间，彻底重启你的人生](articles/fix-life-in-1-day/) — Dan Koe · @ChrisHKAI · 7 节 / 4 图 / 10,082 字
- [彻底改变我人生的深度工作法：每天清晨 1 小时](articles/deep-work-morning-hour/) — Dan Koe · 蛋黄堡 · 4 节 / 9 图 / 6,417 字
- [我赚钱一直靠抄。谁不抄谁啥比](articles/copy-to-make-money/) — 周小鸟开窍 · 9 图 / 440 字
- [大事正在发生](articles/something-big-is-happening/) — Matt Shumer · 8 节 / 27,061 字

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

1. 在 `content/articles/` 新建 `<slug>.json`，字段可参照 `content/articles/2026-x-best-reads.json`（`title / title_en / author / translator / source / tags / summary / cover / hero_stats / brief / source_rows / intro / sections / signature`）——`title_en`、`translator`、`sections`、`signature` 可为空。
2. 图片放到 `assets/img/`，正文图片 block 写 `{"type": "img", "mediaId": "...", "caption": "..."}`，生成器会引用 `assets/img/<mediaId>.jpg`。
3. 在仓库根目录执行：

```bash
python build_site.py
```

生成器会重建 `index.html`、全部 `articles/<slug>/index.html` 与 `sitemap.xml`。首页按原文日期倒序排列，最新一篇作为头条卡片，其后的进入两列卡片，并提供标签筛选与关键词搜索。

## 版权说明

- 原文版权归原作者所有，中文翻译版权归译者所有。
- 每篇文章在 `source_rows` 与页脚保留原文链接、作者、译者与「仅供学习交流」声明。
- 如需下架某篇，删除 `content/articles/<slug>.json`、对应 `articles/<slug>/` 与图片后重新生成并提交即可。
