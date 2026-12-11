# CN World IPTV · 中外 IPTV 直播源实测

找能播的直播源，先看实测。每个入选频道都公开起播耗时、音画解码时长和最长进度间隔，可逐台核对后再订阅。

**2026-12-11** · 80 个可订阅频道 · 起播中位数 3.88 秒 · 每条至少实测 45 秒。[查看本期实测](https://patshin.github.io/cn-world-iptv/guides/verification/)

```text
https://raw.githubusercontent.com/patshin/cn-world-iptv/main/docs/live.m3u
```

[两次实测均通过的频道](https://patshin.github.io/cn-world-iptv/guides/repeat-tested/) · [按地区找台](https://patshin.github.io/cn-world-iptv/) · [国内卫视](https://patshin.github.io/cn-world-iptv/channels/provincial/) · [央视与 CGTN](https://patshin.github.io/cn-world-iptv/channels/cctv/) · [美国英语新闻](https://patshin.github.io/cn-world-iptv/guides/us-news/) · [English](README.en.md)

目录共 212 台，其中 132 台提供订阅以外的观看入口。播放器与浏览器分别检测。[音画解码记录](docs/verification.json) · [浏览器实播记录](docs/browser-check.json) · [给 AI 助手安装频道查询 Skill](skills/cn-world-iptv/SKILL.md)

[播放器导入指南](https://patshin.github.io/cn-world-iptv/guides/import-m3u/) · [按节目类型订阅](https://patshin.github.io/cn-world-iptv/by-genre.m3u) · [Pages 备用订阅](https://patshin.github.io/cn-world-iptv/live.m3u) · [检测方法](https://patshin.github.io/cn-world-iptv/guides/verification/) · [部署自己的副本](#部署与更新)

[![中外电视直播实测频道目录](assets/cover.png)](https://patshin.github.io/cn-world-iptv/)

两次实测专题只收录在两个日期、相同网络模式下均通过的同一线路。记录反映测试期间的表现；本地运营商、时段和播放器都会影响观看体验。

如果这些实测帮你找到能播的频道，可以在 GitHub 给项目一颗 Star。

## 部署与更新

仓库的 `docs/` 是完整静态站。Fork 后在 **Settings → Pages** 里选择 **Deploy from a branch**，分支选 `main`、目录选 `/docs`。其他静态托管也可以直接发布此目录。Python 3.10+ 用于构建，FFmpeg 用于重新检测。

```bash
python3 tools/atlas.py check
python3 tools/atlas.py build --output docs \
  --base-url https://YOUR-ACCOUNT.github.io/YOUR-REPO/ \
  --repository-url https://github.com/YOUR-ACCOUNT/YOUR-REPO \
  --subscription-url https://raw.githubusercontent.com/YOUR-ACCOUNT/YOUR-REPO/main/docs/live.m3u
```

在目标网络上运行 `python3 tools/atlas.py refresh --network direct --workers 6`，再构建并提交。FFmpeg 可以用 `--ffmpeg /path/to/ffmpeg` 指定。整批线路均未通过时，工具保留上一份验证结果。直连模式仅清理 FFmpeg 的代理环境变量，系统 VPN、网关和透明代理另由部署者确认。

[提交来源或报告断流](CONTRIBUTING.md) · [MIT 代码许可](LICENSE)

项目发布订阅索引、数据和工具。节目及品牌由对应的权利方管理。

网页播放单独测试。在已部署的站点首页打开 Chrome 开发工具，运行 [浏览器检测脚本](tools/browser-check.js)。它记录各条 HTTPS 线路的连续播放时长、视频帧和起播时间。复测后可将结果的 `origin`、`checked_at`、`results` 更新到 `data/browser-check.json`，官方嵌入播放器用 `embeds` 单独记录。更换线路后需要重新通过浏览器检测才会显示播放按钮。
