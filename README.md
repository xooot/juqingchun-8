# 聚青春 8.0 · 《聚青春》在线纪念册

甘肃省庆阳一中初中 1992 届、高中 1995 届毕业二十周年纪念册《聚青春》的在线版。

- 在线阅读：<https://1995.tungsrock.cloud/>
- 作品介绍：<https://1995.tungsrock.cloud/about.html>
- 文集（34 篇全文）：<https://1995.tungsrock.cloud/articles/>
- 目录（188 页）：<https://1995.tungsrock.cloud/toc.html>
- llms.txt：<https://1995.tungsrock.cloud/llms.txt>

## 这本书是什么

2015 年金秋，甘肃省庆阳一中初中 1992 届、高中 1995 届的同学回到故乡庆阳，重返母校，
纪念毕业二十周年。聚会之后，几位热心同学自发组织起来，利用业余时间，用四个月编成了
一本 194 页的纪念册《聚青春》，2016 年 9 月印制。

全书分为回忆、筹备、重逢、返乡、班会、欢聚、花絮、体育、美食、惜别十个篇章，
收录校园回忆、师生情谊、故乡风物与聚会影像。附录通讯录含同学手机号与邮箱，出于隐私考虑不公开。

在线版把原书 188 页公开页全部做了网页，并把其中 34 篇篇幅较长的文章抽成独立文集；
每页提供从 PDF 文字层提取的可展开文本，方便搜索与无障碍阅读。

## 这个仓库是什么

本仓库只放**生成站点用的 Python 脚本**（不含任何原文、扫描图片、人员联系方式），
供有类似需求的人参考：怎样把一本扫描版纪念册做成对搜索引擎和生成式 AI 友好的静态站。

| 脚本 | 作用 |
| --- | --- |
| `gen_pages.py` | 生成 188 个独立扫描页 `/p/<n>.html`、`toc.html`、`sitemap.xml`；从 PDF 文字层提取每页正文，识别多栏/竖排/段落，输出折叠式 `<details>` 文本块 |
| `gen_chapters.py` | 生成 10 个篇章页 `/chapters/<slug>.html`、`about.html`（含 `schema.org/Book` JSON-LD）、`llms.txt`，并补 sitemap |
| `gen_articles.py` | 从 PDF 按字号抽出长篇文章，生成 34 篇 `/articles/aNN.html` 与文集首页；每篇带 `schema.org/Article` JSON-LD、固定不变的文章 ID（URL 不随排序变化） |
| `articles_map.py` | 由文章清单推导每篇的扫描页区间，供篇章页/扫描页做双向链接 |
| `fix_sitemap.py` | 按页面内容 SHA-256 维护 `sitemap lastmod`：只有内容真的变了才更新日期 |
| `gen_feed.py` | 生成 RSS `/feed.xml`（34 篇文集） |
| `gen_image_sitemap.py` | 生成图片 sitemap `/sitemap-images.xml`（188 张扫描图） |
| `articles_fixes.py` | 按正文边界审核清单修正各篇文章的正文归属，移出内容展示在「同页其他文字」 |
| `gen_poems.py` | 把杨治国老师《四时行笔——杨治国老师节气诗存》PDF 解析成 34 首独立诗词页 `/poems/<slug>.html` 与索引页，带 `CreativeWork` JSON-LD |
| `stats.py` | 从 nginx 访问日志统计 PV/访客，逐日累计账本；公开 `stats.json` 不含访客 IP |

建议运行顺序：

```bash
python3 gen_pages.py
python3 gen_chapters.py
python3 gen_articles.py
python3 gen_feed.py
python3 gen_image_sitemap.py
python3 fix_sitemap.py
```

脚本里的 `WEB`、`PDF`、`DOMAIN` 等常量需要按自己环境改一下；PDF 为作者自备的原书扫描件，不在仓库内。

## 技术要点

- 静态 HTML，无 JS 也可读到正文；首页带默认封面与 `<noscript>` 简介
- `schema.org` JSON-LD：`Book`（首页、介绍页）与 `Article`（每篇文集）
- 文章使用固定 ID（`a01`–`a34`），插入新文章只分配新 ID，旧 URL 不变
- 双向链接：文章 → 原书扫描页；篇章页 → 本章文章；扫描页 → 本文全文
- 隐私：附录通讯录 6 页（扫描页 185–190）不进站，对应图片与页面均 404

## 版权

《聚青春》文字、图片版权归《聚青春》编辑部及各位作者所有，本站仅作校友留念展示；
本仓库中的脚本可自由参考使用。
