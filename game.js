/**
 * 五子棋游戏核心逻辑
 * 规则：15×15 棋盘，黑棋先行，五子连珠（横/竖/斜）即胜
 */

// ── 常量配置 ──────────────────────────────────────────────
const BOARD_SIZE = 15;       // 棋盘交叉点数
const CANVAS_SIZE = 600;     // 画布像素尺寸
const CELL = CANVAS_SIZE / (BOARD_SIZE + 1); // 每格像素间距
const STONE_R = CELL * 0.42; // 棋子半径

// 棋子颜色枚举
const BLACK = 1;
const WHITE = 2;

// ── 游戏状态 ──────────────────────────────────────────────
let board = [];       // 15×15 二维数组，0=空，1=黑，2=白
let currentPlayer;    // 当前落子方
let gameOver;         // 游戏是否结束
let history = [];     // 落子历史，用于悔棋 [{row, col, player}]
let blackWins = 0;    // 黑棋累计胜场
let whiteWins = 0;    // 白棋累计胜场

// ── DOM 获取 ──────────────────────────────────────────────
const canvas = document.getElementById('board');
const ctx = canvas.getContext('2d');
const statusEl = document.getElementById('status');
const blackWinsEl = document.getElementById('blackWins');
const whiteWinsEl = document.getElementById('whiteWins');
document.getElementById('restartBtn').addEventListener('click', initGame);
document.getElementById('undoBtn').addEventListener('click', undo);
canvas.addEventListener('click', onBoardClick);
// Bug3修复：支持移动端触屏落子
canvas.addEventListener('touchend', (e) => {
  e.preventDefault();
  const touch = e.changedTouches[0];
  onBoardClick(touch);
}, { passive: false });

// ── 初始化游戏 ────────────────────────────────────────────
function initGame() {
  // 清空棋盘数据
  board = Array.from({ length: BOARD_SIZE }, () => new Array(BOARD_SIZE).fill(0));
  currentPlayer = BLACK;
  gameOver = false;
  history = [];
  updateStatus('黑棋先行');
  drawBoard();
}

// ── 绘制棋盘及所有棋子 ────────────────────────────────────
function drawBoard() {
  // 清空画布
  ctx.clearRect(0, 0, CANVAS_SIZE, CANVAS_SIZE);

  // 绘制棋盘背景
  ctx.fillStyle = '#dcb06a';
  ctx.fillRect(0, 0, CANVAS_SIZE, CANVAS_SIZE);

  // 绘制网格线
  ctx.strokeStyle = '#8b5e2a';
  ctx.lineWidth = 1;
  for (let i = 0; i < BOARD_SIZE; i++) {
    const pos = CELL * (i + 1);
    // 横线
    ctx.beginPath();
    ctx.moveTo(CELL, pos);
    ctx.lineTo(CELL * BOARD_SIZE, pos);
    ctx.stroke();
    // 竖线
    ctx.beginPath();
    ctx.moveTo(pos, CELL);
    ctx.lineTo(pos, CELL * BOARD_SIZE);
    ctx.stroke();
  }

  // 绘制天元和星位（标准五子棋位置）
  const starPoints = [3, 7, 11]; // 0-indexed
  ctx.fillStyle = '#8b5e2a';
  for (const r of starPoints) {
    for (const c of starPoints) {
      ctx.beginPath();
      ctx.arc(toPixel(c), toPixel(r), 4, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  // 绘制所有已落棋子
  for (let r = 0; r < BOARD_SIZE; r++) {
    for (let c = 0; c < BOARD_SIZE; c++) {
      if (board[r][c] !== 0) {
        drawStone(r, c, board[r][c]);
      }
    }
  }
}

/**
 * 绘制单颗棋子
 * @param {number} row - 行（0-indexed）
 * @param {number} col - 列（0-indexed）
 * @param {number} player - BLACK 或 WHITE
 */
function drawStone(row, col, player) {
  const x = toPixel(col);
  const y = toPixel(row);

  // 渐变效果，使棋子有立体感
  const gradient = ctx.createRadialGradient(
    x - STONE_R * 0.3, y - STONE_R * 0.3, STONE_R * 0.1,
    x, y, STONE_R
  );

  if (player === BLACK) {
    gradient.addColorStop(0, '#808080');
    gradient.addColorStop(1, '#111111');
  } else {
    gradient.addColorStop(0, '#ffffff');
    gradient.addColorStop(1, '#cccccc');
  }

  ctx.beginPath();
  ctx.arc(x, y, STONE_R, 0, Math.PI * 2);
  ctx.fillStyle = gradient;
  ctx.fill();

  // 棋子边框
  ctx.strokeStyle = player === BLACK ? '#000' : '#aaa';
  ctx.lineWidth = 1;
  ctx.stroke();
}

// ── 点击棋盘落子 ──────────────────────────────────────────
function onBoardClick(e) {
  if (gameOver) return;

  // 将鼠标坐标转换为最近的棋盘交叉点
  const rect = canvas.getBoundingClientRect();
  // 实际画布尺寸可能因 CSS 缩放而不同，需换算
  const scaleX = canvas.width / rect.width;
  const scaleY = canvas.height / rect.height;
  const x = (e.clientX - rect.left) * scaleX;
  const y = (e.clientY - rect.top) * scaleY;

  const col = Math.round(x / CELL) - 1;
  const row = Math.round(y / CELL) - 1;

  // 越界检查
  if (row < 0 || row >= BOARD_SIZE || col < 0 || col >= BOARD_SIZE) return;
  // 已有棋子
  if (board[row][col] !== 0) return;

  // 落子
  placeStone(row, col);
}

/**
 * 在指定位置落子，并判断胜负
 */
function placeStone(row, col) {
  board[row][col] = currentPlayer;
  history.push({ row, col, player: currentPlayer });
  drawBoard();

  // 判断当前落子是否获胜
  if (checkWin(row, col, currentPlayer)) {
    const winner = currentPlayer === BLACK ? '黑棋' : '白棋';
    updateStatus(`🎉 ${winner}获胜！`);
    gameOver = true;
    // 更新胜场计数
    if (currentPlayer === BLACK) {
      blackWins++;
      blackWinsEl.textContent = blackWins;
    } else {
      whiteWins++;
      whiteWinsEl.textContent = whiteWins;
    }
    // 高亮获胜连线
    highlightWin(row, col, currentPlayer);
    return;
  }

  // 判断平局（棋盘填满）
  if (history.length === BOARD_SIZE * BOARD_SIZE) {
    updateStatus('平局！');
    gameOver = true;
    return;
  }

  // 切换玩家
  currentPlayer = currentPlayer === BLACK ? WHITE : BLACK;
  updateStatus(currentPlayer === BLACK ? '黑棋落子' : '白棋落子');
}

// ── 悔棋 ─────────────────────────────────────────────────
function undo() {
  // Bug1修复：允许游戏结束后悔棋，撤回最后一步并恢复游戏
  if (history.length === 0) return;

  const last = history.pop();
  board[last.row][last.col] = 0;
  currentPlayer = last.player; // 回到上一位玩家
  gameOver = false;
  updateStatus(currentPlayer === BLACK ? '黑棋落子' : '白棋落子');
  drawBoard();
}

// ── 胜负判断 ──────────────────────────────────────────────
/**
 * 检查从 (row, col) 出发，player 是否形成五连
 * @returns {boolean}
 */
function checkWin(row, col, player) {
  // 四个方向：横、竖、主斜、副斜
  const directions = [
    [0, 1],
    [1, 0],
    [1, 1],
    [1, -1],
  ];

  for (const [dr, dc] of directions) {
    // Bug2修复：恰好5子才算获胜，长连（>=6子）不计
    const count = countDir(row, col, dr, dc, player);
    if (count === 5) return true;
  }
  return false;
}

/**
 * 统计某方向上（含反方向）连续相同棋子数
 */
function countDir(row, col, dr, dc, player) {
  let count = 1;
  count += countOne(row, col, dr, dc, player);
  count += countOne(row, col, -dr, -dc, player);
  return count;
}

/**
 * 从 (row, col) 沿 (dr, dc) 方向数连续同色棋子
 */
function countOne(row, col, dr, dc, player) {
  let count = 0;
  let r = row + dr;
  let c = col + dc;
  while (r >= 0 && r < BOARD_SIZE && c >= 0 && c < BOARD_SIZE && board[r][c] === player) {
    count++;
    r += dr;
    c += dc;
  }
  return count;
}

// ── 高亮获胜连线 ──────────────────────────────────────────
function highlightWin(row, col, player) {
  const directions = [
    [0, 1],
    [1, 0],
    [1, 1],
    [1, -1],
  ];

  for (const [dr, dc] of directions) {
    // 收集该方向所有连续棋子坐标
    const cells = getLine(row, col, dr, dc, player);
    if (cells.length >= 5) {
      // 在获胜棋子上画红圈标记
      ctx.strokeStyle = '#e74c3c';
      ctx.lineWidth = 3;
      for (const [r, c] of cells) {
        ctx.beginPath();
        ctx.arc(toPixel(c), toPixel(r), STONE_R * 0.6, 0, Math.PI * 2);
        ctx.stroke();
      }
      // Bug5修复：移除 break，继续检查其他方向，确保所有获胜连线都被高亮
    }
  }
}

/**
 * 收集某方向（含反方向）连续同色棋子坐标列表
 */
function getLine(row, col, dr, dc, player) {
  const cells = [[row, col]];

  let r = row + dr;
  let c = col + dc;
  while (r >= 0 && r < BOARD_SIZE && c >= 0 && c < BOARD_SIZE && board[r][c] === player) {
    cells.push([r, c]);
    r += dr; c += dc;
  }

  r = row - dr; c = col - dc;
  while (r >= 0 && r < BOARD_SIZE && c >= 0 && c < BOARD_SIZE && board[r][c] === player) {
    cells.push([r, c]);
    r -= dr; c -= dc;
  }

  return cells;
}

// ── 工具函数 ──────────────────────────────────────────────
/** 将 0-indexed 棋盘坐标转为画布像素坐标 */
function toPixel(index) {
  return CELL * (index + 1);
}

/** 更新状态提示文字 */
function updateStatus(text) {
  statusEl.textContent = text;
}

// ── 启动游戏 ──────────────────────────────────────────────
initGame();
