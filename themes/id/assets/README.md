# 印度尼西亚主题 · PC 阅读器

对照版本为 6417f44 的 demo/EarthMate-Demo.html。独立目录只含印尼主题资源。请保留现有公共页面、题库、视频及其他主题。

- 在现有样式之后插入 indonesia.inline.css 的内容，在原脚本之后、body 结束前插入 indonesia.js 的内容。完整交付包的预览 HTML 已包含这两段，可直接离线打开。不要重复插入。
- indonesia.css 是引用相对路径的可读源文件，与内嵌图片的样式二选一。演示文件按原有内容安全策略使用内嵌版。
- 主对照语言选 Bahasa Indonesia 时启用。indonesia.js 添加问候、章节标题、双语关键词和整段提示，调用团队现有 suggestEdition 接口推荐印尼案例。已手动选择的案例优先，切换语言后移除印尼提示。不写入题库、书签、账号或其他个人数据。
- art/java.svg 为爪哇主插画。art/mate.svg 用于小桌头像，art/desk.svg 用于伴读形象。对应的 -still.svg 用于减少动态效果。art/campus.svg 是书架上的微观经济学封面。art/cloud*.svg、art/batik.svg 和 icons/flower.svg 用于云纹、织边和章节装饰。其余插画与图标供单独使用。
- time-overlap.svg 和 time-separate.svg 是自编时段的独立配图。软件的推演交互与判题沿用原版。
- tokens.json 记录色值和布局。copy.id.json 中 readingPrompts 对应整段提示。新增印尼语文案待母语者校读。

## 本地复核

Windows Edge 下逐段检查了 P01–P06 的双语提示、回到原段、局部查词、教材对照、条件推演，以及在主语言和教材之间的切换。1024、1280、1366、1440、1920 像素宽度下，六段印尼语译文和 P04 侧栏未发现横向溢出。仅记录界面结果，未进行学习效果测试。
