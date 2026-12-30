# 免疫系统游戏合集 · 在线版

五款原创免疫题材单文件网页游戏的在线合集，GitHub Pages 自动部署。

合集主页：https://ycmastergit.github.io/immune-games/

| 游戏 | 固定直链 |
| --- | --- |
| 表位 · 免疫识别拼图塔防 | https://ycmastergit.github.io/immune-games/epitope/ |
| 炎症风暴 · 双轴资源策略 | https://ycmastergit.github.io/immune-games/inflammation/ |
| 生发中心 · 3 分钟免疫肉鸽 | https://ycmastergit.github.io/immune-games/germinal-center/ |
| 器官前线 · 六边形回合战棋 | https://ycmastergit.github.io/immune-games/organ-frontline/ |
| 免疫指挥 · 高还原度战略版 | https://ycmastergit.github.io/immune-games/immune-command/ |

## 约定

- 每个游戏目录里的 `index.html` 是游戏本体，`version.json` 是版本清单（版本号格式 `v大版本-修订号`，如 `v0.2-v3`）。
- `games.json` 是合集清单，记录五款游戏的当前版本、更新时间、说明与文件校验值。
- 根目录 `index.html` 是合集入口：版本清单内嵌首屏，打开后每 30 秒重新读取 `games.json`，游戏更新后版本号与入口自动刷新。
- 五个直链固定不变，新版直接覆盖旧版，旧链接持续可用。
- 单文件、零外链、离线可玩、手机 360–430 宽与桌面端适配。

## 自动更新链路

1. 本地修改 `D:\免疫系统游戏立项\<游戏名>\index.html`（并更新同目录 `version.json`）。
2. 项目根目录的 `发布五款游戏.ps1` 扫描五款游戏：读取版本号、同步 `version.json`、复制到本仓库、生成 `games.json` 与合集页、运行校验、提交并推送。
3. 推送到 `main` 后，`.github/workflows/pages.yml` 重新校验五款游戏与清单，再发布到 GitHub Pages。
4. 后台监视（`启动自动更新.cmd`）会盯住五个游戏目录，改动落盘并稳定后自动完成第 2–3 步。

## 手动命令

```powershell
# 同步并发布一次
pwsh -File ..\发布五款游戏.ps1

# 只本地同步预览，不提交推送
pwsh -File ..\发布五款游戏.ps1 -NoPush

# 常驻监视五个游戏目录
pwsh -File ..\发布五款游戏.ps1 -Watch
```
