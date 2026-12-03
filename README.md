# 中外电视直播实测 · CN World IPTV

中国大陆、港澳台、美国和国际电视直播。通用 M3U 可导入支持 **远程 M3U 播放列表和 HLS** 的电视、手机、盒子和电脑播放器。

```text
https://raw.githubusercontent.com/patshin/cn-world-iptv/main/docs/live.m3u
```

[复制或下载订阅](https://raw.githubusercontent.com/patshin/cn-world-iptv/main/docs/live.m3u) · [按节目类型分组](https://raw.githubusercontent.com/patshin/cn-world-iptv/main/docs/by-genre.m3u) · [搜索频道](https://patshin.github.io/cn-world-iptv/#catalog) · [English](README.en.md)

[![中外电视直播实测，频道目录与开放 M3U 订阅](assets/cover.png)](https://patshin.github.io/cn-world-iptv/)

## 导入订阅

| 设备或软件 | 如何打开 |
| --- | --- |
| Android TV、Google TV 的 IPTV 播放器 | 在新建播放列表时选择 M3U URL，粘贴上面的 GitHub Raw 地址 |
| VLC（电脑或手机） | 打开网络串流，粘贴地址。也可下载 M3U 后直接打开 |
| Kodi | 启用 [IPTV Simple Client](https://kodi.wiki/view/Add-on%3APVR_IPTV_Simple_Client)，将 M3U 播放列表设为远程地址 |
| APTV、Marco Movie 等 IPTV 应用 | 添加 M3U 订阅地址，或按应用支持情况导入本地文件 |

遇到 GitHub Raw 域名无法连接时，可以用 [GitHub Pages 订阅地址](https://patshin.github.io/cn-world-iptv/live.m3u)，或者下载同一个 M3U 文件后本地导入。节目能否播放还取决于上游和观众所在地区。

## 频道覆盖

频道目录涵盖央视与 CGTN、31 个省级主卫视、湖南和广东地面频道、苏州、港澳台、美国及国际频道。可叠加地区、频道分组、节目类型和 **仅 M3U** 筛选，或直接搜索频道名和发行方。

<!-- lineup:start -->
2026 年 12 月 3 日首发版收录 **212 个频道条目**，包含本机原频道库的 **204 台**和 8 个补充入口。公开 M3U 有 **84 台**通过 45 秒音画检测，其余 **128 台**保留来源入口。复测共检查 96 条候选线路，起播中位数为 3.67 秒。
<!-- lineup:end -->

主订阅按电视来源组织。体育、新闻、财经、纪录片、电影剧集、综艺、少儿和美食旅行等类型可用 [节目分类版 M3U](https://raw.githubusercontent.com/patshin/cn-world-iptv/main/docs/by-genre.m3u) 直接浏览，两份订阅的频道相同。

在目录里可找到 CCTV-5 体育、CCTV-9 纪录、CCTV-13 新闻、NBC News NOW 和 Bloomberg 等频道的来源。网页入口可能是直播页、节目表或平台指南，部分内容需要账号或受地区限制。Food Network 收录品牌观看入口，免费整台线路仍缺。

## 45 秒音画实测

FFmpeg 按实际播放速率解码至少 45 秒，同时确认视频帧和音频样本。记录首个解码进度、分辨率、帧率、解码时长和最长进度间隔。检测日期和网络方式随 [公开检测记录](docs/verification.json) 一起发布。

M3U 收录能追溯到电视台或发行平台的公共 HLS 地址。列表只提供上游地址。所有频道及访问状态可在 [JSON 目录](docs/catalog.json) 查到。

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
