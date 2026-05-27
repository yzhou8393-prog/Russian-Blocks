"""
俄罗斯方块 (Tetris) - 经典俄罗斯方块游戏
操作说明:
  左右方向键: 移动方块
  上方向键: 旋转方块
  下方向键: 加速下落
  空格键: 直接落底
  P键: 暂停/继续
  R键: 重新开始
  ESC键: 退出游戏
"""

import pygame
import random
import sys
from typing import List, Tuple, Optional

# ── 常量配置 ──────────────────────────────────────────────
# 游戏区域: 10列 x 22行 (上方2行隐藏用于新方块生成)
COLS, ROWS = 10, 22
HIDDEN_ROWS = 2
VISIBLE_ROWS = ROWS - HIDDEN_ROWS

CELL_SIZE = 35                    # 每个小方格的像素大小
GRID_LINE_WIDTH = 1              # 网格线宽度
WALL_WIDTH = 3                   # 边界墙宽度

# 侧边栏
SIDEBAR_WIDTH = 200
PADDING = 25

# 窗口尺寸
WINDOW_WIDTH = COLS * CELL_SIZE + SIDEBAR_WIDTH + PADDING * 3
WINDOW_HEIGHT = VISIBLE_ROWS * CELL_SIZE + PADDING * 2

FPS = 60                         # 基础帧率
BASE_FALL_INTERVAL = 800         # 基础下落间隔(毫秒)
SPEEDUP_FACTOR = 0.75            # 每升一级速度提升比例

# 颜色定义 (RGB)
COLORS = {
    "bg":          (15, 15, 25),
    "grid":        (35, 35, 50),
    "grid_bright": (50, 50, 65),
    "wall":        (80, 80, 100),
    "text":        (220, 220, 230),
    "text_dim":    (130, 130, 150),
    "score_label": (160, 160, 180),
    "ghost":       (60, 60, 80),
    "panel_bg":    (25, 25, 40),
    "panel_border":(60, 60, 80),
    "game_over_bg":(0, 0, 0),
}

PIECE_COLORS = {
    "I": (0, 240, 240),    # 青色
    "O": (240, 240, 0),    # 黄色
    "T": (160, 0, 240),    # 紫色
    "S": (0, 240, 0),      # 绿色
    "Z": (240, 0, 0),      # 红色
    "J": (0, 0, 240),      # 蓝色
    "L": (240, 160, 0),    # 橙色
}

PIECE_HIGHLIGHT = {
    "I": (100, 255, 255),
    "O": (255, 255, 100),
    "T": (210, 80, 255),
    "S": (100, 255, 100),
    "Z": (255, 80, 80),
    "J": (80, 80, 255),
    "L": (255, 200, 80),
}

# 方块形状定义 (用旋转矩阵存放)
# 每个形状用 list of (y, x) 偏移表示，以 (0, 0) 为旋转中心
SHAPES = {
    "I": [[(0, -1), (0, 0), (0, 1), (0, 2)],
          [(-1, 0), (0, 0), (1, 0), (2, 0)],
          [(0, -1), (0, 0), (0, 1), (0, 2)],
          [(-1, 0), (0, 0), (1, 0), (2, 0)]],
    "O": [[(0, 0), (0, 1), (1, 0), (1, 1)],
          [(0, 0), (0, 1), (1, 0), (1, 1)],
          [(0, 0), (0, 1), (1, 0), (1, 1)],
          [(0, 0), (0, 1), (1, 0), (1, 1)]],
    "T": [[(0, -1), (0, 0), (0, 1), (1, 0)],
          [(-1, 0), (0, 0), (1, 0), (0, -1)],
          [(-1, 0), (0, -1), (0, 0), (0, 1)],
          [(-1, 0), (0, 0), (1, 0), (0, 1)]],
    "S": [[(0, 0), (0, 1), (1, -1), (1, 0)],
          [(-1, 0), (0, 0), (0, 1), (1, 1)],
          [(0, 0), (0, 1), (1, -1), (1, 0)],
          [(-1, 0), (0, 0), (0, 1), (1, 1)]],
    "Z": [[(0, -1), (0, 0), (1, 0), (1, 1)],
          [(-1, 1), (0, 0), (0, 1), (1, 0)],
          [(0, -1), (0, 0), (1, 0), (1, 1)],
          [(-1, 1), (0, 0), (0, 1), (1, 0)]],
    "J": [[(0, -1), (0, 0), (0, 1), (1, -1)],
          [(-1, -1), (-1, 0), (0, 0), (1, 0)],
          [(0, 1), (1, -1), (1, 0), (1, 1)],
          [(-1, 0), (0, 0), (1, 0), (1, 1)]],
    "L": [[(0, -1), (0, 0), (0, 1), (1, 1)],
          [(-1, 0), (0, 0), (1, 0), (1, -1)],
          [(1, -1), (0, -1), (0, 0), (0, 1)],
          [(-1, 1), (-1, 0), (0, 0), (1, 0)]],
}

# SRS 墙踢数据 (Super Rotation System)
WALL_KICKS = {
    "0->1": [(0, 0), (0, -1), (-1, -1), (2, 0), (2, -1)],
    "1->0": [(0, 0), (0, 1), (1, 1), (-2, 0), (-2, 1)],
    "1->2": [(0, 0), (0, 1), (1, 1), (-2, 0), (-2, 1)],
    "2->1": [(0, 0), (0, -1), (-1, -1), (2, 0), (2, -1)],
    "2->3": [(0, 0), (0, 1), (-1, 1), (2, 0), (2, 1)],
    "3->2": [(0, 0), (0, -1), (1, -1), (-2, 0), (-2, -1)],
    "3->0": [(0, 0), (0, -1), (1, -1), (-2, 0), (-2, -1)],
    "0->3": [(0, 0), (0, 1), (-1, 1), (2, 0), (2, 1)],
}

WALL_KICKS_I = {
    "0->1": [(0, 0), (0, -2), (0, 1), (1, -2), (-2, 1)],
    "1->0": [(0, 0), (0, 2), (0, -1), (-1, 2), (2, -1)],
    "1->2": [(0, 0), (0, -1), (0, 2), (-2, -1), (1, 2)],
    "2->1": [(0, 0), (0, 1), (0, -2), (2, 1), (-1, -2)],
    "2->3": [(0, 0), (0, 2), (0, -1), (-1, 2), (2, -1)],
    "3->2": [(0, 0), (0, -2), (0, 1), (1, -2), (-2, 1)],
    "3->0": [(0, 0), (0, 1), (0, -2), (2, 1), (-1, -2)],
    "0->3": [(0, 0), (0, -1), (0, 2), (-2, -1), (1, 2)],
}

# 得分规则
SCORE_TABLE = {0: 0, 1: 100, 2: 300, 3: 500, 4: 800}
SOFT_DROP_SCORE = 1
HARD_DROP_SCORE = 2

# ── 游戏核心类 ────────────────────────────────────────────

class Tetris:
    """俄罗斯方块游戏核心逻辑"""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("俄罗斯方块  Tetris")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 48)
        self.font_medium = pygame.font.Font(None, 32)
        self.font_small = pygame.font.Font(None, 22)
        self.font_cn = pygame.font.Font(None, 28)
        # 尝试加载中文字体
        self._init_fonts()
        self.reset_game()

    def _init_fonts(self):
        """尝试加载系统中文字体，失败则用默认字体"""
        font_candidates = [
            "simhei", "simsun", "microsoftyaheimicrosoftyahei",
            "microsoftyaheibold", "msyh", "fangsong", "kaiti",
            "notosanscjk", "wenquanyimicrohei",
        ]
        cn_font = None
        for name in font_candidates:
            try:
                cn_font = pygame.font.SysFont(name, 28)
                break
            except Exception:
                continue
        if cn_font is None:
            try:
                cn_font = pygame.font.Font(None, 28)
            except Exception:
                cn_font = pygame.font.Font(None, 28)
        self.font_cn = cn_font

    def reset_game(self):
        """重置游戏状态"""
        self.board = [[0] * COLS for _ in range(ROWS)]
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.game_over = False
        self.paused = False
        self.bag = []                    # 7-bag 随机系统
        self.current_piece: Optional[Piece] = None
        self.next_piece: Optional[Piece] = None
        self.fall_timer = 0
        self.lock_delay = 0             # 锁定延时计数器
        self.lock_move_count = 0        # 锁定期间的移动次数
        self.max_lock_moves = 15        # 最大锁定移动次数
        self.lock_delay_max = 500       # 最大锁定延时(ms)
        self._spawn_next()

    def _refill_bag(self):
        """7-bag 系统: 每袋包含7种方块各一个，打乱顺序"""
        self.bag = list("ITOZSZJL")
        random.shuffle(self.bag)

    def _next_bag_piece(self) -> str:
        """从bag中取下一个方块类型"""
        if not self.bag:
            self._refill_bag()
        return self.bag.pop()

    def _spawn_next(self):
        """生成下一个方块"""
        if self.next_piece is None:
            piece_type = self._next_bag_piece()
        else:
            piece_type = self.next_piece.piece_type
        next_type = self._next_bag_piece()
        self.next_piece = Piece(next_type, self)
        # 将刚才的“下一个”放到当前
        self.current_piece = Piece(piece_type, self)
        self.fall_timer = 0
        self.lock_delay = 0
        self.lock_move_count = 0
        if self.current_piece.collides():
            self.game_over = True

    def update(self, dt: int):
        """每帧更新(dt: 毫秒)"""
        if self.game_over or self.paused:
            return

        self.fall_timer += dt
        fall_interval = BASE_FALL_INTERVAL * (SPEEDUP_FACTOR ** (self.level - 1))

        if self.fall_timer >= fall_interval:
            self.fall_timer = 0
            if not self.current_piece.move(0, 1):
                self._start_lock(dt)
            else:
                self.lock_delay = 0

        # 锁定延时处理
        if self.lock_delay > 0:
            self.lock_delay += dt
            if self.current_piece.is_on_ground():
                if self.lock_delay >= self.lock_delay_max or self.lock_move_count >= self.max_lock_moves:
                    self._lock_piece()
            else:
                self.lock_delay = 0

    def _start_lock(self, dt: int):
        """开始锁定延时"""
        if self.lock_delay == 0:
            self.lock_delay = 1
        self.lock_delay += dt
        if self.lock_delay >= self.lock_delay_max:
            self._lock_piece()

    def _lock_piece(self):
        """锁定当前方块到棋盘"""
        piece = self.current_piece
        for dy, dx in piece.get_cells():
            y, x = piece.y + dy, piece.x + dx
            if 0 <= y < ROWS and 0 <= x < COLS:
                self.board[y][x] = piece.piece_type
        self._clear_lines()
        self._spawn_next()

    def _clear_lines(self):
        """消除满行"""
        cleared = 0
        new_board = []
        for row in self.board:
            if all(cell != 0 for cell in row):
                cleared += 1
            else:
                new_board.append(row)
        for _ in range(cleared):
            new_board.insert(0, [0] * COLS)
        self.board = new_board
        if cleared > 0:
            self.score += SCORE_TABLE[cleared] * self.level
            self.lines_cleared += cleared
            self.level = self.lines_cleared // 10 + 1

    def handle_input(self, event: pygame.event.Event):
        """处理键盘输入"""
        if event.type != pygame.KEYDOWN:
            return

        key = event.key

        # 全局操作
        if key == pygame.K_ESCAPE:
            pygame.quit()
            sys.exit()
        if key == pygame.K_r:
            self.reset_game()
            return
        if key == pygame.K_p:
            self.paused = not self.paused
            return

        if self.game_over or self.paused:
            return

        piece = self.current_piece

        if key == pygame.K_LEFT:
            if piece.move(-1, 0):
                self._on_successful_move()
        elif key == pygame.K_RIGHT:
            if piece.move(1, 0):
                self._on_successful_move()
        elif key == pygame.K_DOWN:
            if piece.move(0, 1):
                self.score += SOFT_DROP_SCORE
                self.fall_timer = 0
            else:
                self.lock_delay = 1
        elif key == pygame.K_UP:
            if piece.rotate(1):
                self._on_successful_move()
        elif key == pygame.K_z:
            piece.rotate(-1)
            self._on_successful_move()
        elif key == pygame.K_SPACE:
            drop_dist = piece.hard_drop()
            self.score += drop_dist * HARD_DROP_SCORE
            self._lock_piece()

    def _on_successful_move(self):
        """移动成功后的回调：重置锁定延时"""
        if self.lock_delay > 0:
            self.lock_move_count += 1

    def draw(self):
        """绘制整个画面"""
        self.screen.fill(COLORS["bg"])
        self._draw_board()
        self._draw_ghost()
        self._draw_current_piece()
        self._draw_sidebar()
        self._draw_overlay()
        pygame.display.flip()

    def _draw_board(self):
        """绘制游戏板"""
        board_x = PADDING
        board_y = PADDING
        board_width = COLS * CELL_SIZE
        board_height = VISIBLE_ROWS * CELL_SIZE

        # 面板背景
        pygame.draw.rect(self.screen, COLORS["panel_bg"],
                         (board_x - WALL_WIDTH, board_y - WALL_WIDTH,
                          board_width + WALL_WIDTH * 2, board_height + WALL_WIDTH * 2))
        pygame.draw.rect(self.screen, COLORS["panel_border"],
                         (board_x - WALL_WIDTH, board_y - WALL_WIDTH,
                          board_width + WALL_WIDTH * 2, board_height + WALL_WIDTH * 2),
                         WALL_WIDTH)

        # 网格
        for r in range(VISIBLE_ROWS):
            for c in range(COLS):
                rect = (board_x + c * CELL_SIZE, board_y + r * CELL_SIZE,
                        CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(self.screen, COLORS["grid"], rect, GRID_LINE_WIDTH)

        # 已落定的方块
        for r in range(HIDDEN_ROWS, ROWS):
            for c in range(COLS):
                cell = self.board[r][c]
                if cell != 0:
                    self._draw_cell(board_x + c * CELL_SIZE,
                                    board_y + (r - HIDDEN_ROWS) * CELL_SIZE, cell)

    def _draw_cell(self, x: int, y: int, piece_type: str, alpha: int = 255):
        """绘制一个小方格"""
        color = PIECE_COLORS.get(piece_type, (200, 200, 200))
        highlight = PIECE_HIGHLIGHT.get(piece_type, (255, 255, 255))

        inner_rect = (x + 2, y + 2, CELL_SIZE - 4, CELL_SIZE - 4)
        # 主体
        surf = pygame.Surface((CELL_SIZE - 4, CELL_SIZE - 4), pygame.SRCALPHA)
        surf.fill((*color, alpha))
        self.screen.blit(surf, (x + 2, y + 2))
        # 高光边
        pygame.draw.rect(self.screen, highlight, inner_rect, 2)
        # 内部光泽
        inner_rect2 = (x + 5, y + 5, CELL_SIZE - 10, CELL_SIZE - 10)
        pygame.draw.rect(self.screen, highlight, inner_rect2, 1)

    def _draw_ghost(self):
        """绘制投影（虚线预览落点）"""
        if self.game_over or self.current_piece is None:
            return
        ghost_y = self.current_piece.get_ghost_y()
        board_x = PADDING
        board_y = PADDING
        for dy, dx in self.current_piece.get_cells():
            y = ghost_y + dy - HIDDEN_ROWS
            x = self.current_piece.x + dx
            if y >= 0:
                px = board_x + x * CELL_SIZE
                py = board_y + y * CELL_SIZE
                color = PIECE_COLORS.get(self.current_piece.piece_type, (200, 200, 200))
                inner_rect = (px + 2, py + 2, CELL_SIZE - 4, CELL_SIZE - 4)
                pygame.draw.rect(self.screen, color, inner_rect, 1)

    def _draw_current_piece(self):
        """绘制当前下落的方块"""
        if self.game_over or self.current_piece is None:
            return
        board_x = PADDING
        board_y = PADDING
        for dy, dx in self.current_piece.get_cells():
            y = self.current_piece.y + dy - HIDDEN_ROWS
            x = self.current_piece.x + dx
            if y >= 0:
                self._draw_cell(board_x + x * CELL_SIZE,
                                board_y + y * CELL_SIZE,
                                self.current_piece.piece_type)

    def _draw_sidebar(self):
        """绘制侧边栏: 分数、等级、下一方块"""
        sx = PADDING * 2 + COLS * CELL_SIZE

        # 下一方块预览框
        nx_title = self.font_small.render("NEXT", True, COLORS["score_label"])
        self.screen.blit(nx_title, (sx + 5, PADDING + 5))

        preview_box = pygame.Rect(sx, PADDING + 30, SIDEBAR_WIDTH - PADDING, 110)
        pygame.draw.rect(self.screen, COLORS["panel_bg"], preview_box)
        pygame.draw.rect(self.screen, COLORS["panel_border"], preview_box, 2)

        if self.next_piece:
            piece = self.next_piece
            cells = SHAPES[piece.piece_type][0]
            min_cx = min(c[1] for c in cells)
            max_cx = max(c[1] for c in cells)
            min_cy = min(c[0] for c in cells)
            max_cy = max(c[0] for c in cells)
            pw = (max_cx - min_cx + 1) * (CELL_SIZE - 6)
            ph = (max_cy - min_cy + 1) * (CELL_SIZE - 6)
            pox = preview_box.centerx - pw // 2
            poy = preview_box.centery - ph // 2
            for dy, dx in cells:
                self._draw_cell(
                    pox + (dx - min_cx) * (CELL_SIZE - 6),
                    poy + (dy - min_cy) * (CELL_SIZE - 6),
                    piece.piece_type)

        # 得分
        sy = preview_box.bottom + 25
        for label, value in [("SCORE", self.score), ("LEVEL", self.level),
                              ("LINES", self.lines_cleared)]:
            lbl = self.font_small.render(label, True, COLORS["score_label"])
            self.screen.blit(lbl, (sx + 5, sy))
            sy += 22
            val = self.font_medium.render(str(value), True, COLORS["text"])
            self.screen.blit(val, (sx + 10, sy))
            sy += 40

        # 操作提示
        sy += 10
        controls_title = self.font_small.render("CONTROLS", True, COLORS["score_label"])
        self.screen.blit(controls_title, (sx + 5, sy))
        sy += 25
        tips = [
            ("← →", "Move"),
            ("↑", "Rotate"),
            ("↓", "Soft Drop"),
            ("Space", "Hard Drop"),
            ("P", "Pause"),
            ("R", "Restart"),
            ("Z", "Rotate CCW"),
        ]
        for key_tip, desc in tips:
            kt = self.font_small.render(key_tip, True, COLORS["text"])
            self.screen.blit(kt, (sx + 5, sy))
            ds = self.font_small.render(desc, True, COLORS["text_dim"])
            self.screen.blit(ds, (sx + 65, sy))
            sy += 22

    def _draw_overlay(self):
        """绘制覆盖层：暂停/游戏结束"""
        if self.game_over:
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(COLORS["game_over_bg"])
            self.screen.blit(overlay, (0, 0))
            go_text = self.font_large.render("GAME OVER", True, (255, 80, 80))
            go_rect = go_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 40))
            self.screen.blit(go_text, go_rect)
            score_text = self.font_medium.render(
                f"Score: {self.score}   Level: {self.level}", True, COLORS["text"])
            score_rect = score_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 15))
            self.screen.blit(score_text, score_rect)
            restart_text = self.font_small.render("Press R to restart or ESC to quit",
                                                  True, COLORS["text_dim"])
            restart_rect = restart_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 50))
            self.screen.blit(restart_text, restart_rect)

        elif self.paused:
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay.set_alpha(160)
            overlay.fill(COLORS["game_over_bg"])
            self.screen.blit(overlay, (0, 0))
            pause_text = self.font_large.render("PAUSED", True, COLORS["text"])
            pause_rect = pause_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            self.screen.blit(pause_text, pause_rect)

    def run(self):
        """主游戏循环"""
        running = True
        while running:
            dt = self.clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                else:
                    self.handle_input(event)
            self.update(dt)
            self.draw()
        pygame.quit()
        sys.exit()


class Piece:
    """表示一个可操作的方块"""

    def __init__(self, piece_type: str, game: Tetris):
        self.piece_type = piece_type
        self.game = game
        self.rotation = 0
        # 初始位置: 顶部中间
        self.y = HIDDEN_ROWS - 1
        self.x = COLS // 2

    def get_cells(self) -> List[Tuple[int, int]]:
        """返回当前旋转状态下的方块格(相对于piece坐标的偏移)"""
        return SHAPES[self.piece_type][self.rotation]

    def collides(self, offset_y: int = 0, offset_x: int = 0, rot: int = 0) -> bool:
        """检测是否与墙壁/已落地方块碰撞"""
        test_rot = (self.rotation + rot) % 4
        for dy, dx in SHAPES[self.piece_type][test_rot]:
            y = self.y + dy + offset_y
            x = self.x + dx + offset_x
            if x < 0 or x >= COLS or y >= ROWS:
                return True
            if y >= 0 and self.game.board[y][x] != 0:
                return True
        return False

    def move(self, dx: int, dy: int) -> bool:
        """尝试移动方块, 成功返回True"""
        if not self.collides(offset_y=dy, offset_x=dx):
            self.x += dx
            self.y += dy
            return True
        return False

    def rotate(self, direction: int) -> bool:
        """旋转方块 (1: 顺时针, -1: 逆时针), 支持SRS墙踢"""
        old_rot = self.rotation
        new_rot = (self.rotation + direction) % 4
        key = f"{old_rot}->{new_rot}"
        kicks = WALL_KICKS_I if self.piece_type == "I" else WALL_KICKS
        for dy, dx in kicks.get(key, [(0, 0)]):
            self.rotation = new_rot
            if not self.collides(offset_y=dy, offset_x=dx):
                self.y += dy
                self.x += dx
                return True
            self.rotation = old_rot
        return False

    def is_on_ground(self) -> bool:
        """检测方块是否已经着地"""
        return self.collides(offset_y=1)

    def get_ghost_y(self) -> int:
        """计算hard drop的目标Y坐标"""
        ghost_y = self.y
        while not self.collides(offset_y=(ghost_y - self.y + 1)):
            ghost_y += 1
        return ghost_y

    def hard_drop(self) -> int:
        """直接落底，返回下落的距离"""
        ghost_y = self.get_ghost_y()
        drop_dist = ghost_y - self.y
        self.y = ghost_y
        return drop_dist


# ── 入口 ──────────────────────────────────────────────────

if __name__ == "__main__":
    game = Tetris()
    game.run()
