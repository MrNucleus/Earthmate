# 小桌头像与状态文案（D 交互视觉）

## 一、头像定位

- 名称：地球同桌「小桌」，面向在华留学生的学习伴读助手。
- 气质：友好、克制、可靠；不做拟人夸张形象，首周用图标化头像。
- 主色：蓝 `#2563eb`（主）+ 绿 `#16a34a`（辅助）；背景浅白 `#f8fafc`。
- 规格：旁栏小头像 32×32 / 40×40；欢迎位大头像 96×96；圆形裁切，留 2px 浅色描边。

## 二、头像占位（SVG，可直接交 B 切图）

```svg
<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 96 96">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#2563eb"/>
      <stop offset="1" stop-color="#16a34a"/>
    </linearGradient>
  </defs>
  <circle cx="48" cy="48" r="44" fill="url(#g)"/>
  <circle cx="48" cy="48" r="30" fill="none" stroke="#ffffff" stroke-opacity=".55" stroke-width="1.5"/>
  <ellipse cx="48" cy="48" rx="14" ry="30" fill="none" stroke="#ffffff" stroke-opacity=".55" stroke-width="1.5"/>
  <line x1="20" y1="48" x2="76" y2="48" stroke="#ffffff" stroke-opacity=".55" stroke-width="1.5"/>
  <circle cx="39" cy="44" r="3.2" fill="#fff"/>
  <circle cx="57" cy="44" r="3.2" fill="#fff"/>
  <path d="M39 55 Q48 62 57 55" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>
</svg>
```

## 三、状态文案清单

| 场景 | 文案 | 说明 / 边界 |
|---|---|---|
| 未划选（默认） | 「划选一个术语或句子，我来帮你解释。」 | 旁栏初始态，引导操作 |
| 加载中 | 「正在查找对应的教材依据…」 | 提示等待，不提前给结论 |
| 正常展示 | 术语/句子解释 + 原文出处段落号 | 必须带依据；无依据不出解释 |
| 材料不足 / 无法确认 | 「这段暂时没有可核对的依据，无法确认。」 | 不硬凑解释、不臆测数值（对应 P06） |
| 视频/概念图入口 | 「查看校园案例演示」 | 标明为辅助示例，链接教材定义 |
| 出错（网络/服务异常） | 「网络或服务暂时不可用，请稍后再试。」 | 不暴露密钥、堆栈等技术信息 |
| 语言切换 | 「已切换为 English / Bahasa Indonesia / Tiếng Việt」 | 切换后原文保持可见 |
| 回到原段 | 「返回原段」 | 退出帮助面板后回到划选段落，恢复阅读位置 |
| 无搜索结果 | 「没有在本教材中找到相关表述。」 | 仅限当前材料范围，不外推 |

## 四、文案语气原则

1. 简短优先，一句话说清；术语解释先给结论再给依据。
2. 材料不足时明确说「无法确认」，不编造金额、出处或释义。
3. 示例类内容标注「辅助示例」，与教材原文区分开。
4. 中英印尼越四语文案后续由 C 对齐，首周先定中文口径。
