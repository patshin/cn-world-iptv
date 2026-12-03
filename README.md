# 中外电视直播实测 · CN World IPTV

查一台电视有没有可订阅的公开线路、上次什么时候测过，以及去哪里看电视台的官方说明。把下方 M3U 粘贴到支持远程播放列表和 HLS 的播放器即可订阅。

点频道名称即可观看。行末的「播放」或「官方播放」会打开站内播放器，「去官网」会打开电视台或发行方网站。[浏览器实播记录](docs/browser-check.json)

```text
https://raw.githubusercontent.com/patshin/cn-world-iptv/main/docs/live.m3u
```

[按地区找台](https://patshin.github.io/cn-world-iptv/) · [国内卫视](https://patshin.github.io/cn-world-iptv/channels/provincial/) · [央视与 CGTN](https://patshin.github.io/cn-world-iptv/channels/cctv/) · [美国英语新闻](https://patshin.github.io/cn-world-iptv/guides/us-news/) · [English](README.en.md)

**2026-12-03 音画检测**。目录收录 212 台，公开订阅中有 84 台，另有 128 台提供来源入口。FFmpeg 检查了 96 条候选线路，每条入选线路通过至少 45 秒音画解码。[逐台实测记录](docs/verification.json)可核对网络模式、起播耗时和解码时长。

[播放器导入指南](https://patshin.github.io/cn-world-iptv/guides/import-m3u/) · [按节目类型订阅](https://patshin.github.io/cn-world-iptv/by-genre.m3u) · [Pages 备用订阅](https://patshin.github.io/cn-world-iptv/live.m3u) · [检测方法](https://patshin.github.io/cn-world-iptv/guides/verification/) · [部署自己的副本](#部署与更新)

[![中外电视直播实测频道目录](assets/cover.png)](https://patshin.github.io/cn-world-iptv/)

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
