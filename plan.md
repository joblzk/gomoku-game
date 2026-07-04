# 贪吃蛇 HTML 小游戏 — 需求与技术方案

## 一、产品定位

纯前端单文件 HTML 游戏，无需服务器，双击即玩。视觉风格延续项目已有的暗色科技感（参考 nexus-todo 的赛博朋克配色），让游戏有质感而不显廉价。

---

## 二、核心需求

### 2.1 游戏玩法

| 功能 | 说明 |
|------|------|
| 蛇的移动 | 上下左右四方向，默认向右，按键立即响应 |
| 食物生成 | 随机出现在空白格，不与蛇身重叠 |
| 吃食物 | 蛇身变长 1 格，分数 +10，食物重新生成 |
| 碰撞检测 | 撞墙 / 撞自身 → 游戏结束 |
| 开始 / 暂停 / 重新开始 | 键盘 Space 暂停，任意方向键开始，结束后按 Enter 重玩 |
| 移动端支持 | 触摸滑动识别方向，屏幕内显示虚拟方向键 |

### 2.2 进阶功能

| 功能 | 说明 |
|------|------|
| 难度分级 | 慢 / 普通 / 快，控制帧率（tick 间隔） |
| 分数系统 | 当局分数 + 最高分（localStorage 持久化） |
| 连击加速 | 连续吃到 3 个及以上时速度小幅提升，增加紧张感 |
| 特殊食物 | 每隔一定分数出现金色食物（限时 5 秒，分数 ×3） |
| 粒子爆炸效果 | 吃到食物时触发小型粒子动画 |
| 音效 | Web Audio API 生成简单音效（吃食、死亡），无需音频文件 |

### 2.3 界面需求

- 顶部信息栏：当前分数 / 最高分 / 难度
- 游戏画布居中，边框发光
- 开始/暂停/结束 各一个覆盖层，设计感强
- 底部虚拟方向键（移动端显示，PC 端可隐藏）

---

## 三、技术方案

### 3.1 整体架构

```
snake/
└── index.html   ← 全部代码在单一文件内
    ├── <style>   CSS 变量 + 布局 + 动画
    ├── <canvas>  游戏主画布
    └── <script>  游戏逻辑
```

无任何外部依赖（除 Google Fonts），localStorage 持久化最高分。

### 3.2 渲染方案

使用 **Canvas 2D API**，而非 DOM 格子布局。

原因：
- 粒子、发光效果、自定义渐变更容易实现
- 性能更好，动画更流畅
- 方便绘制网格线等装饰

画布尺寸：**560 × 560px**（PC），移动端响应式缩放（`max-width: 100vw`）。  
格子大小：**20 × 20px** → 28 × 28 = 784 格。

### 3.3 游戏循环

```
requestAnimationFrame 驱动主循环
  ↓
计算 delta time，累积到 tickAccum
  ↓
tickAccum >= tickInterval（由难度决定）时执行一次逻辑帧
  ↓
update() → 移动蛇、检测碰撞、检测吃食
  ↓
draw()   → 清空画布 → 画网格 → 画食物 → 画蛇 → 画粒子
```

tickInterval（ms）：
- 慢：200ms
- 普通：130ms
- 快：80ms

### 3.4 核心数据结构

```javascript
// 蛇：头在 [0]，尾在最后
snake = [
  { x: 14, y: 14 },  // 头
  { x: 13, y: 14 },
  { x: 12, y: 14 },  // 尾
]

// 当前移动方向
dir = { x: 1, y: 0 }

// 食物
food = { x: 5, y: 10, type: 'normal' | 'golden', expires: null }

// 粒子列表
particles = [{ x, y, vx, vy, life, color }, ...]

// 分数
score = 0
hiScore = localStorage.getItem('snake-hi') || 0
```

### 3.5 碰撞检测

```javascript
// 下一步蛇头位置
const nx = head.x + dir.x
const ny = head.y + dir.y

// 撞墙（环绕模式可选）
if (nx < 0 || nx >= COLS || ny < 0 || ny >= ROWS) → gameOver

// 撞自身（不含尾部，因为尾部即将移走）
if (snake.slice(0, -1).some(s => s.x === nx && s.y === ny)) → gameOver
```

### 3.6 渲染细节

**网格背景**
```
ctx.strokeStyle = 'rgba(99,179,237,.04)'
每格画细线，形成低对比度参考网格
```

**蛇身渲染**
- 头部：圆角矩形，渐变色（青→蓝紫），带双眼
- 身体：带圆角的矩形，颜色从头到尾渐变淡化
- 尾节：半透明，圆角更大
- 转向处：自动填充拐角防止锯齿

**食物**
- 普通：红色圆形，边缘发光（shadowBlur）
- 金色：黄色圆形，旋转光芒动画（通过 `Date.now()` 驱动旋转角度）

**粒子系统**
- 吃食物时生成 8~12 个粒子
- 每帧更新位置（vx/vy）、缩减生命值
- 用 canvas globalAlpha 实现淡出

### 3.7 音效（Web Audio API）

```javascript
const ac = new AudioContext()

function playEat() {
  const osc = ac.createOscillator()
  osc.frequency.setValueAtTime(440, ac.currentTime)
  osc.frequency.exponentialRampToValueAtTime(880, ac.currentTime + 0.1)
  // ... 简单包络
}

function playDie() {
  // 下行音调，模拟"game over"感
}
```

不依赖任何音频文件，纯合成音效。

### 3.8 移动端适配

```javascript
// 触摸滑动识别
let touchStart = null
canvas.addEventListener('touchstart', e => { touchStart = e.touches[0] })
canvas.addEventListener('touchend', e => {
  const dx = e.changedTouches[0].clientX - touchStart.clientX
  const dy = e.changedTouches[0].clientY - touchStart.clientY
  // 取绝对值较大的轴作为方向
  if (Math.abs(dx) > Math.abs(dy)) {
    setDir(dx > 0 ? RIGHT : LEFT)
  } else {
    setDir(dy > 0 ? DOWN : UP)
  }
})
```

屏幕上常驻虚拟方向键（D-Pad），PC 端通过媒体查询隐藏。

---

## 四、配色方案

沿用项目已有的暗色科技风（与 nexus-todo 保持一致）：

```css
:root {
  --bg:      #050508;      /* 页面背景 */
  --canvas:  #0a0b10;      /* 画布背景 */
  --grid:    rgba(99,179,237,.04); /* 网格线 */
  --snake-h: #63b3ed;      /* 蛇头颜色 */
  --snake-b: #4a7fa8;      /* 蛇身颜色 */
  --food:    #fc8181;      /* 普通食物 */
  --gold:    #f6e05e;      /* 金色食物 */
  --ui:      #00f5ff;      /* 分数/UI 高亮 */
  --danger:  #ff2d78;      /* 死亡/碰撞 */
}
```

画布外框：1px 渐变边框 + `box-shadow` 发光，与 nexus-todo 的卡片风格一致。

---

## 五、文件结构与模块划分

```
snake/index.html
├── <style>
│   ├── CSS 变量 & Reset
│   ├── 页面布局（居中、顶栏、底部方向键）
│   ├── 覆盖层样式（开始/暂停/结束）
│   └── 移动端媒体查询
│
└── <script>
    ├── CONFIG          常量（格子大小、画布尺寸、速度配置）
    ├── State           游戏状态变量
    ├── Input           键盘/触摸事件处理
    ├── Game Logic      init / update / spawnFood / checkCollision
    ├── Particles       spawn / update / draw
    ├── Audio           playEat / playDie
    ├── Renderer        draw / drawGrid / drawSnake / drawFood / drawUI
    └── Loop            requestAnimationFrame 主循环
```

---

## 六、开发阶段计划

| 阶段 | 内容 | 预计代码量 |
|------|------|-----------|
| P1 核心玩法 | Canvas 初始化、蛇移动、食物、碰撞、分数 | ~150 行 |
| P2 界面 | 覆盖层、顶栏、发光效果、网格 | ~100 行 CSS + 50 行 JS |
| P3 进阶 | 粒子、音效、金色食物、连击加速 | ~100 行 |
| P4 移动端 | 触摸识别、虚拟方向键 | ~50 行 |

总代码量预估：**500~650 行**，保持单文件可读性。

---

## 七、关键风险与取舍

| 风险 | 解决方案 |
|------|---------|
| 移动端帧率抖动 | 用 delta time 累积，与 rAF 解耦，帧率稳定 |
| 蛇转向时帧内反向（BUG）| 缓冲输入队列，每 tick 只消费一次 |
| 画布在高 DPI 屏幕模糊 | `devicePixelRatio` 缩放画布，CSS 保持显示尺寸 |
| 音频首次需要用户交互才能播放 | 在第一次按键时 resume AudioContext |
| 单文件体积 | 全部手写，不引入任何库，目标 < 30KB |
