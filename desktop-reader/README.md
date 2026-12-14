# EarthMate 地球同桌 · PC 阅读界面

**先试 V2**　[下载校园全景与沉浸阅读](https://github.com/MrNucleus/earthmate/raw/refs/heads/codex/desktop-reader/desktop-reader/EarthMate-V2-Immersive.html)　·　[下载 V1 课程书架与双语伴读](https://github.com/MrNucleus/earthmate/raw/refs/heads/codex/desktop-reader/desktop-reader/EarthMate-V1-Bookshelf.html)

下载其中一个 HTML，用 Edge 或 Chrome 打开即可。每个版本都包含教材、样式、插图和交互脚本，无需安装或启动服务。若 GitHub 显示源代码，请点右上角的下载图标。建议在电脑上以 100% 缩放查看，关闭浏览器自动翻译以保留中外文对照。下图来自 1440 × 900 的浏览器窗口。

![V2 机会成本课程开场](v2-course.png)

## 两版布局

| V1 · 课程书架与双语伴读 | V2 · 校园全景与沉浸阅读 |
| --- | --- |
| [![V1 正文](v1-reader.png)](v1-reader.png) | [![V2 正文](v2-reader.png)](v2-reader.png) |
| 拼贴首页、卡片或列表书架、纸色阅读区。左侧按完整页标题定位，中间按段对照，右侧常驻小桌提示。 | 整幅校园开场，简化目录，白底原文下方可逐段收起译文。右侧插图让位给小桌，窄窗口改用浮层。 |
| [查看 V1 源码](EarthMate-V1-Bookshelf.html) | [查看 V2 源码](EarthMate-V2-Immersive.html) |

## 试读《机会成本》

1. 点「探索课程」，选微观经济学《机会成本》，点「开始阅读」。右上角选择英语、印尼语、越南语或只看中文。V2 的 Aa 菜单可调字号，切换连续与分页。
2. 在 P03 划选「机会成本」打开小桌。V2 也可以直接点这个词。切换英语和印尼语，核对中文原词和释义。展开下方概念图，依次点击三个节点，查看原文高亮。
3. 在 P04 划选「也无法同时做这两份工作」，展开解释，点 P02 核对两份工作的报酬，再回到 P04。两份工作时间重叠，不能合计为 130 元。
4. 在 P05 划选「机会成本相应变为 50 元」，在理解核对框输入「我觉得还是 80 元」。回查岗位取消的条件。P03 图指向助教的 80 元，P05 图指向整理图书的 50 元。
5. 在 P06 划选「又多出一份兼职」。新兼职的报酬和评价未知，此时无法确定金额。

![V2 原文与小桌联动](v2-term.png)

## 内容与联调

- [A 组教材材料](https://github.com/MrNucleus/earthmate/blob/sample-content/earthmate-opportunity-cost.md)的 P01–P06 是团队案例，T01 为核对用短引文，完整段落通过出版方链接查看。其余课程为界面示例。
- 小桌按词条和段落提供预设提示，理解核对框展示对应段落依据，尚未接入真实 AI 或自动评分。书签、辅助语言和进度保存在当前浏览器，两版分别记录。
- 每个 HTML 按样式、页面结构、courses.js（课程和提示）、art.js（插图）、app.js（交互）的顺序组织。后续对接可从 renderMate、jumpEvidence 和 highlight 入手，保留段落编号和选区。
