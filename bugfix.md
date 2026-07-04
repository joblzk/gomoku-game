# 五子棋游戏 Bug 修复记录

本文档记录 `gomoku-game` 项目中发现并修复的全部问题。

---

## Bug 1：游戏结束后无法悔棋

**文件：** `game.js` — `undo()` 函数

**问题描述：**
原始实现中，`undo()` 函数在执行前未检查 `gameOver` 状态，导致游戏结束后点击"悔棋"按钮无任何反应，玩家只能重新开始，无法撤回最后一步棋。

**修复方案：**
在 `undo()` 中移除对 `gameOver` 的提前返回判断，并在撤棋后将 `gameOver` 重置为 `false`，使游戏恢复到可落子状态。

```js
// 修复后：允许游戏结束后悔棋
function undo() {
  if (history.length === 0) return;
  const last = history.pop();
  board[last.row][last.col] = 0;
  currentPlayer = last.player;
  gameOver = false; // 恢复游戏状态
  updateStatus(currentPlayer === BLACK ? '黑棋落子' : '白棋落子');
  drawBoard();
}
```

---

## Bug 2：长连（≥6 子）被误判为获胜

**文件：** `game.js` — `checkWin()` 函数

**问题描述：**
标准五子棋规则要求恰好 5 子连珠才算获胜，6 子及以上的长连不计胜。原始代码使用 `count >= 5` 判断，导致长连也会触发获胜判定，不符合规则。

**修复方案：**
将判断条件从 `>= 5` 改为 `=== 5`，严格要求恰好 5 子。

```js
// 修复后：恰好 5 子才算获胜
for (const [dr, dc] of directions) {
  const count = countDir(row, col, dr, dc, player);
  if (count === 5) return true; // 不允许长连
}
```

---

## Bug 3：移动端触屏无法落子

**文件：** `game.js` — 事件监听部分

**问题描述：**
原始代码只绑定了鼠标 `click` 事件，在手机或平板等触屏设备上无法落子，导致移动端体验完全不可用。

**修复方案：**
新增 `touchend` 事件监听，从 `changedTouches[0]` 获取触点坐标，复用 `onBoardClick` 逻辑处理落子。同时设置 `passive: false` 并调用 `preventDefault()` 阻止默认滚动行为。

```js
// 修复后：支持移动端触屏落子
canvas.addEventListener('touchend', (e) => {
  e.preventDefault();
  const touch = e.changedTouches[0];
  onBoardClick(touch);
}, { passive: false });
```

---

## Bug 4：小屏幕下棋盘溢出视口

**文件：** `style.css` — `#board` 样式

**问题描述：**
棋盘 Canvas 固定为 600×600 像素，在宽度不足 600px 的设备（如手机）上会溢出屏幕，出现横向滚动条，布局破坏。

**修复方案：**
为 `#board` 添加 `max-width: 100%; height: auto;` 响应式约束，使棋盘自适应容器宽度缩放。

```css
/* 修复后：响应式约束，防止小屏幕溢出 */
#board {
  max-width: 100%;
  height: auto;
  display: block;
  margin: 0 auto;
}
```

---

## Bug 5：多方向获胜时连线高亮不完整

**文件：** `game.js` — `highlightWin()` 函数

**问题描述：**
原始 `highlightWin()` 在找到第一条满足条件的获胜连线后立即执行 `break` 跳出循环，导致若某步棋同时在横、竖、斜多个方向形成五连，只有第一个方向被高亮标红，其余方向漏标。

**修复方案：**
移除 `break` 语句，让循环继续检查所有四个方向，确保每条获胜连线都被标注红圈。

```js
// 修复后：移除 break，检查所有方向
for (const [dr, dc] of directions) {
  const cells = getLine(row, col, dr, dc, player);
  if (cells.length >= 5) {
    ctx.strokeStyle = '#e74c3c';
    ctx.lineWidth = 3;
    for (const [r, c] of cells) {
      ctx.beginPath();
      ctx.arc(toPixel(c), toPixel(r), STONE_R * 0.6, 0, Math.PI * 2);
      ctx.stroke();
    }
    // 不再 break，继续检查其他方向
  }
}
```

---

## 修复汇总

| # | 问题 | 涉及文件 | 严重程度 |
|---|------|----------|----------|
| Bug 1 | 游戏结束后无法悔棋 | `game.js` | 中 |
| Bug 2 | 长连误判为获胜 | `game.js` | 高 |
| Bug 3 | 移动端触屏无法落子 | `game.js` | 高 |
| Bug 4 | 小屏幕棋盘溢出视口 | `style.css` | 中 |
| Bug 5 | 多方向获胜高亮不完整 | `game.js` | 低 |
