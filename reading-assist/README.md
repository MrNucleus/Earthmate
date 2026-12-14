# EarthMate 教材伴读接口

## 本次改动

- 接入 V2 小桌，保留原版菜单和语言选择。划词和划句只显示文字帮助，段落解读展示整段主旨、推理与原文回查。
- 为 P01–P06 提供中文、英语、印尼语和越南语解读。DeepSeek 可按选区解释和核对学生理解，引用从本地教材提取。
- P03 和 P05 共用百炼生成的校园视频，字幕按段落切换。播放器优先使用本地缓存，缺少缓存时播放随附的 campus-demo.mp4。播放不会调用模型。

## 启动与验收

使用 Python 3.11+ 和 Git。阅读器优先使用仓库中的 desktop-reader/EarthMate-V2-Immersive.html，否则读取队友分支的 9d65d8a 提交。仅下载本分支 ZIP 不包含该页面。请用 Git 克隆仓库，在仓库根目录执行以下 PowerShell 命令。已有 .venv 时跳过首行。

    git fetch origin codex/desktop-reader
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

启用后会向指定服务商发送选区、截至当前段落的教材和学生输入。只使用获准发送的材料。source 为 ai 表示模型返回通过格式及段落编号检查，引用由本地正文填充，解释仍需人工核对。配置不全或调用失败时 source 为 mock，前端应显示预设说明。模拟核对返回 evaluated=false，不能作为学生评分。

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
