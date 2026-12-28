# EarthMate 教材伴读接口

## 本次改动

- 接入 V2 小桌，保留原版菜单和语言选择。划词和划句只显示文字帮助，段落解读展示整段主旨、推理与原文回查。
- 为 P01–P06 提供中文、英语、印尼语和越南语解读。DeepSeek 可按选区解释和核对学生理解，引用从本地教材提取。
- P03 和 P05 共用百炼生成的校园视频，字幕按段落切换。播放器优先使用本地缓存，缺少缓存时播放随附的 campus-demo.mp4。播放不会调用模型。

## 小桌学习室

Qt 和 Web 启动时由 render.py 将同一套课程数据和活动嵌入阅读器。当前范围为《机会成本》P01–P06。三项活动都可离线使用，外部教材原文需要联网打开。

- 教材对照。curriculum.json 保存通用、印度 NCERT、印尼 Pengantar Ekonomi 和泰国 Suan Dusit 教材案例、原文链接和自编变式。每个知识点有先修关系、关联段落和四条对照说明。curriculum.py 按段落编号遍历先修关系，按学生自选案例检索材料。通用模式为默认值，未根据国籍、位置或系统语言推断学习经历。案例只说明一种教材路径。
- 双项自测。practice.json 包含六对中文理解题和概念迁移题。辅助语言为中、英、印尼、泰、越五种，泰语仅用于学习室。作答界面打乱选项顺序，原数据下标 0 为正确选项。每题仅记录首次选择。切换语言不会重复计分。右下角「重置本轮」经确认后清空本课作答。教材变式不计入自测。
- 条件推演。learning-core.js 按整数金额与可行性直接计算最优放弃价值。时间冲突取最大值，能在原时间内做完两份工作才求和，取消的岗位排除，新增兼职价值未知时返回 null。概念题作答后可点「带入本题条件推演」，将题目条件映射到相同的校园岗位，再调整一个条件比较结果。

知识追踪按中文理解和经济学概念分别计算。两组初始掌握概率均为 0.5，失误率 0.1，猜对率 1/3，学习率 0.12。每次按首答做贝叶斯更新，再加上未掌握概率乘学习率。两组都有记录后，按各自估计值是否达到 65% 选择练习建议。参数为演示设定，尚未用真实学习样本校准，估计仅供练习参考。

本地存储键为 edition、practiceLang、econ.practice.v1，沿用阅读器的命名空间。可在仓库根目录执行以下测试。

    python -m unittest discover -s reading-assist
    node --test reading-assist/test_learning.cjs

第一条需要安装 Web 依赖。Qt 端到端测试见下节，覆盖三地教材链接、变式、返回原文、条件推演、辅助语言、12 题作答、刷新和清除记录。

## Qt 6 桌面版

桌面版通过 PySide6 的 QWebEngineView 加载本地 V2 阅读器，通过 QWebChannel 调用与网页版共用的 service.answer。无需启动 Uvicorn。应用仅提供固定的本地资源，发布方试读页和指定的教材来源由系统浏览器打开。阅读偏好、进度和书签由独立的 Qt 用户配置保存。

在仓库根目录使用 Python 3.11+，已有 PySide6（含 QtWebEngineWidgets、QtWebChannel）和 Pydantic 2 时可直接执行最后两行。

    python -m venv .venv-qt
    .\.venv-qt\Scripts\python.exe -m pip install -r reading-assist/requirements-qt.txt
    .\.venv-qt\Scripts\python.exe reading-assist/smoke_qt.py
    .\.venv-qt\Scripts\python.exe reading-assist/desktop.py

离线测试使用临时浏览配置，不访问付费接口。实际使用时在「小桌设置」填写 DeepSeek 模型名和密钥，或沿用下方三个环境变量。设置只在本次运行中有效。界面显示「已配置 AI」表示已填入配置，调用结果以小桌回答标记为准。

桌面版使用随附的 campus-demo.webm，使缺少 H.264 解码器的 Qt 也能播放。它由原版 10 秒 MP4 转码得到。更换视频后需同步更新 WebM，再打包。网页版继续使用 MP4 和百炼缓存。

### Windows x64 本机打包

本项目的打包脚本针对 Windows Anaconda 的目录结构，已在 Python 3.13、PySide6 6.9.2、Pydantic 2.12.4 下测试。需要 psutil、MinGW 的 gcc 和 windres。使用干净的输出目录，避免将旧文件放入新包。重新打包前先关闭应用。

    python packaging/build_windows.py
    $process = Start-Process -FilePath .\dist\EarthMate\EarthMate.exe -ArgumentList '--self-test' -Wait -PassThru -WindowStyle Hidden
    $process.ExitCode
    Compress-Archive -Path .\dist\EarthMate -DestinationPath .\dist\EarthMate-P0-Windows-x64.zip

随包的 EarthMate-Demo.html 可独立打开。只需离线演示时，可单独执行 python packaging/build_offline.py 生成。它复用同一份课程数据、学习室和 WebM 视频，不连接模型。浏览器的本地记录与 Qt 分开保存。

自测退出码 0 表示通过。分发时请保留整个 EarthMate 目录。不要将密钥、.env 或个人阅读记录放入打包目录。

## 浏览器版启动与验收

仓库附带 desktop-reader/EarthMate-V2-Immersive.html，来自队友 codex/desktop-reader 分支的 9d65d8a 提交。网页后端在缺少该文件时也可从本地 Git 历史读取这个版本。以下命令从仓库根目录运行，已有 .venv 时跳过第一行。

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r reading-assist/requirements.txt
    .\.venv\Scripts\python.exe -m uvicorn main:app --app-dir reading-assist --port 18001

打开 http://127.0.0.1:18001/#read/econ ，点击 P03 的机会成本检查词义，再点击段落解读检查视频及 80 元结论。P05 应改为 50 元。P06 信息不足，无法确定金额。

打开 http://127.0.0.1:18001/docs 测试 POST /api/v1/reading/assist。

    {"courseId":"microeconomics","chapterId":"opportunity-cost","paragraphId":"P04","selectedText":"也无法同时做这两份工作","language":"en","task":"explain"}

    {"courseId":"microeconomics","chapterId":"opportunity-cost","paragraphId":"P05","selectedText":"机会成本相应变为 50 元","language":"en","task":"check","studentInput":"我觉得还是 80 元"}

语言支持 zh、en、id、vi。选区须属于对应中文段落。GET /health 显示配置模式，不能证明模型可用。

## 可选模型配置

在启动服务的同一终端设置三个环境变量。EARTHMATE_BASE_URL 为受信任的 HTTPS 接口根地址（含服务商要求的版本路径，程序追加 /chat/completions），EARTHMATE_MODEL 为模型 ID，EARTHMATE_API_KEY 为密钥。程序不会自动加载 .env。请勿提交密钥。

启用后会向指定服务商发送选区、截至当前段落的教材和学生输入。接口新增可选字段 edition，取值为 base（默认）、in、id、th。整段请求且选用地区案例时，服务端追加 teaching_example，包含先修路径、术语、案例和对照关系。该案例供类比使用，引用仍限教材原文。答题记录和掌握度不进入模型请求。只使用获准发送的材料。source 为 ai 表示模型返回通过格式及段落编号检查，引用由本地正文填充，解释仍需人工核对。配置不全或调用失败时 source 为 mock，前端应显示预设说明。模拟核对返回 evaluated=false，不能作为学生评分。

sample.json 采用 sample-content 的 c7a3e8c 团队原创 P01–P06 和 desktop-reader 的 9d65d8a 四语预设回答，供组内开发、验收及比赛演示。

本地测试运行 .\.venv\Scripts\python.exe -m unittest discover -s reading-assist。

## DeepSeek 本机启动

在仓库根目录运行以下命令，在隐藏输入提示中粘贴新密钥，回车确认。

    .\.venv\Scripts\python.exe .\reading-assist\start_deepseek.py

脚本仅在当前进程配置密钥。默认不调用模型。需要测试时追加 --probe，发送一次按用量计费的 P05 整段请求。启动时优先绑定 8001，失败时尝试 18001，再由系统分配。打开终端 Reader 行显示的地址。按 Ctrl+C 退出。

## 机会成本校园动画

如需重新生成视频，默认使用北京公共端点。可用环境变量 BAILIAN_WORKSPACE_ID 指定自己的北京业务空间。在仓库根目录运行以下命令。第一行仅预览，第二行才允许提交或恢复任务。

    .\.venv\Scripts\python.exe .\reading-assist\bailian.py
    .\.venv\Scripts\python.exe .\reading-assist\bailian.py --run

首次提交需输入 YES 和北京工作空间的百炼密钥。仅上传 campus.png 和固定校园场景描述，10 秒 720P 无声，预计 1.5 元，实际以控制台为准。每 10 秒查询一次，约 20 分钟后暂停。PAUSED 可再次运行第二行续查，请在 24 小时内完成下载。READY 或 CACHED 表示视频已保存。

如遇 UNCONFIRMED、FAILED、UNKNOWN 或 CANCELED，先核对百炼控制台。任务记录在 reading-assist/.animation-cache 中。确认没有可恢复的任务后才将对应 JSON 移出目录，下一次提交会重新计费。缓存目录已忽略。

重启 start_deepseek.py 并刷新阅读器。点击 P03 或 P05 下方的段落解读，在小桌面板中播放动画。两段共用画面，字幕采用教材预设回答。
