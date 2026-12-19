# 地球同桌 EarthMate

面向在华印度、印度尼西亚及其他东南亚留学生的中文专业教材伴读原型。Qt 桌面应用和浏览器版共用「划选教材 → 打开小桌 → 查看双语提示及图或视频 → 返回原文」。

四人按[分工明细](docs/team-plan-v0.md)认领任务，按 [GitHub 协作指南](docs/github-collaboration.md)开分支、提 PR 和联调。

## Windows 桌面版

完整解压 `EarthMate-Windows-x64.zip`，在 EarthMate 目录双击 `EarthMate.exe`，保留同级 runtime 目录。打包产物在本机 dist 目录，Git 只跟踪源码及素材。

按 Ctrl+1 进入《机会成本》。划词后点「问小桌」，或在 P03、P05 点击「段落解读 → 播放讲解」。点击菜单栏「小桌设置」可在教材示例和 DeepSeek 之间切换。按 Ctrl+B 打开书架，Ctrl+K 搜索，F11 切换全屏。

详见[运行、测试和打包](reading-assist/README.md)。
