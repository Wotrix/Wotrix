from pathlib import Path
from PIL import Image

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"

# 严格取色自用户上传的新小猫参考图（柔和灰紫描边 + 薰衣草紫毛 + 柔粉内耳/腮红）
PALETTE = {
    ".": (0, 0, 0, 0),            # 透明
    "O": (132, 118, 162, 255),    # 柔灰紫像素描边（原图灵魂色调，深浅背景皆温柔清晰）
    "E": (106, 94, 134, 255),     # 眼睛 / w 嘴深灰紫
    "W": (253, 252, 255, 255),    # 纯白蓬松毛色
    "V": (207, 194, 244, 255),    # 薰衣草紫耳朵 / 背毛 / 大尾巴
    "U": (184, 168, 232, 255),    # 薰衣草紫微阴影
    "P": (253, 206, 222, 255),    # 软粉内耳 / 腮红
    "H": (244, 132, 184, 255),    # 软粉小爱心 / 屏幕亮点
    "C": (132, 94, 247, 255),     # 紫色点缀（咖啡杯套 / 屏幕代码）
    "N": (208, 191, 255, 255),    # 淡紫高光 / 热气 / 按键光
    "D": (52, 42, 82, 255),       # 笔记本屏幕深紫底
    "M": (94, 80, 136, 255),      # 笔记本键盘灰紫
    "T": (118, 102, 160, 255),    # 桌面边条
}

H_PX = 34
SCALE = 3


def blank(w_px, h_px=H_PX):
    return [["." for _ in range(w_px)] for _ in range(h_px)]


def put(grid, x, y, ch):
    if 0 <= y < len(grid) and 0 <= x < len(grid[0]):
        grid[y][x] = ch


def fill_rect(grid, x0, y0, x1, y1, ch):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(grid, x, y, ch)


def draw_heart(grid, ox, oy):
    pts = [
        (1, 0), (3, 0),
        (0, 1), (1, 1), (2, 1), (3, 1), (4, 1),
        (1, 2), (2, 2), (3, 2),
        (2, 3),
    ]
    for dx, dy in pts:
        put(grid, ox + dx, oy + dy, "H")


def auto_outline(grid, body_chars=("W", "V", "U", "P"), outline_char="O"):
    """为角色主体自动补齐柔和 1px 像素描边，轮廓干净圆润无锯齿断口"""
    h, w = len(grid), len(grid[0])
    to_mark = []
    for y in range(h):
        for x in range(w):
            if grid[y][x] == ".":
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= ny < h and 0 <= nx < w and grid[ny][nx] in body_chars:
                        to_mark.append((x, y))
                        break
    for x, y in to_mark:
        grid[y][x] = outline_char


def draw_fluffy_head(grid, ox, oy, blink=False):
    """
    绘制神还原参考图的毛茸茸紫耳小白猫头部（宽约 24px，高 18px）
    特征：左高右微倾大紫耳 + 粉内耳 + 左侧炸毛脸颊 + 右侧薰衣草紫长毛 + 竖椭圆眼 + 粉腮红 + w 嘴
    """
    # 1. 大大的圆润薰衣草紫耳朵（左耳 x=3..9, 右耳 x=14..21）
    ear_rows = [
        (0, [(5, 7)]),
        (1, [(4, 8)]),
        (2, [(3, 9), (16, 20)]),
        (3, [(3, 10), (14, 21)]),
        (4, [(3, 11), (13, 21)]),
        (5, [(2, 21)]),
        (6, [(2, 21)]),
    ]
    for dy, spans in ear_rows:
        for x0, x1 in spans:
            fill_rect(grid, ox + x0, oy + dy, ox + x1, oy + dy, "V")

    # 软粉内耳（左耳稍高，右耳柔美倾斜，还原原图俏皮感）
    fill_rect(grid, ox + 5, oy + 3, ox + 7, oy + 5, "P")
    put(grid, ox + 6, oy + 2, "P")
    fill_rect(grid, ox + 16, oy + 4, ox + 19, oy + 6, "P")
    put(grid, ox + 18, oy + 3, "P")

    # 2. 毛茸茸白脸主体 + 两侧炸毛尖角 + 右侧薰衣草紫背毛
    face_rows = [
        # (dy, white_spans, violet_spans)
        (4,  [(9, 13)], []),
        (5,  [(7, 15)], [(4, 6), (16, 20)]),
        (6,  [(5, 16)], [(3, 4), (17, 21)]),
        (7,  [(3, 17)], [(2, 2), (18, 21)]),
        (8,  [(1, 17)], [(18, 21)]),            # 左脸第一撮炸毛！
        (9,  [(0, 17)], [(18, 22)]),            # 左脸炸毛尖 + 右侧蓬松紫毛
        (10, [(2, 17)], [(18, 22)]),
        (11, [(1, 17)], [(18, 21)]),            # 左脸第二撮炸毛！
        (12, [(3, 16)], [(17, 22)]),            # 右侧蓬松紫毛外扩
        (13, [(4, 15)], [(16, 21)]),
        (14, [(5, 14)], [(15, 20)]),
    ]
    for dy, w_spans, v_spans in face_rows:
        for x0, x1 in v_spans:
            fill_rect(grid, ox + x0, oy + dy, ox + x1, oy + dy, "V")
        for x0, x1 in w_spans:
            fill_rect(grid, ox + x0, oy + dy, ox + x1, oy + dy, "W")

    # 3. 表情（竖椭圆呆萌眼 / 开心弯眼 + 软粉椭圆腮红 + w 嘴）
    if blink:
        fill_rect(grid, ox + 6, oy + 9, ox + 8, oy + 9, "E")
        fill_rect(grid, ox + 13, oy + 9, ox + 15, oy + 9, "E")
    else:
        # 标志性竖直小椭圆眼（2×3 像素，上移 1px 与 w 嘴拉开呼吸间距）
        fill_rect(grid, ox + 6, oy + 8, ox + 7, oy + 10, "E")
        fill_rect(grid, ox + 13, oy + 8, ox + 14, oy + 10, "E")

    # 软粉椭圆腮红（在眼下方偏外）
    fill_rect(grid, ox + 3, oy + 11, ox + 5, oy + 12, "P")
    fill_rect(grid, ox + 15, oy + 11, ox + 17, oy + 12, "P")

    # 标志性软萌 w 小嘴（居中在眼之间下方，留出 1px 洁白间距）
    put(grid, ox + 8, oy + 12, "E")
    put(grid, ox + 9, oy + 13, "E")
    put(grid, ox + 10, oy + 12, "E")
    put(grid, ox + 11, oy + 13, "E")
    put(grid, ox + 12, oy + 12, "E")


def draw_fluffy_tail(grid, bx, by, pose=0):
    """胖嘟嘟、毛茸茸的大薰衣草紫尾巴（随 pose 轻轻上下摇摆！）"""
    # 相对尾根 (bx, by) 的胖弧形点集
    if pose == 0:
        spans = [
            (0,  0, 2),
            (-1, 1, 4),
            (-2, 2, 5),
            (-3, 2, 6),
            (-4, 3, 7),
            (-5, 4, 8),
            (-6, 5, 8),
            (-7, 6, 8),
        ]
    elif pose == 1:
        spans = [
            (0,  0, 2),
            (-1, 1, 4),
            (-2, 2, 6),
            (-3, 3, 7),
            (-4, 4, 8),
            (-5, 5, 9),
            (-6, 6, 9),
            (-7, 7, 9),
        ]
    elif pose == 2:
        spans = [
            (0,  0, 2),
            (-1, 1, 5),
            (-2, 3, 7),
            (-3, 4, 8),
            (-4, 5, 9),
            (-5, 6, 9),
            (-6, 7, 9),
        ]
    else:
        spans = [
            (0,  0, 2),
            (-1, 1, 4),
            (-2, 2, 5),
            (-3, 2, 6),
            (-4, 3, 7),
            (-5, 3, 7),
            (-6, 4, 7),
            (-7, 5, 7),
        ]

    for dy, x0, x1 in spans:
        fill_rect(grid, bx + x0, by + dy, bx + x1, by + dy, "V")
    # 尾根微阴影层次
    put(grid, bx + 1, by, "U")
    put(grid, bx + 2, by - 1, "U")


def grid_to_img(grid, scale=SCALE):
    h, w = len(grid), len(grid[0])
    img = Image.new("RGBA", (w * scale, h * scale), (0, 0, 0, 0))
    px = img.load()
    for y in range(h):
        for x in range(w):
            color = PALETTE[grid[y][x]]
            if color[3] == 0:
                continue
            for dy in range(scale):
                for dx in range(scale):
                    px[x * scale + dx, y * scale + dy] = color
    return img


# 1. 新小猫原版坐姿摇尾巴动图（宽 36px，高 34px，脚底基线 y=31）
def build_cute_cat():
    w_px = 36
    specs = [
        (0, False, 0, None, 250),
        (0, False, 1, None, 230),
        (1, False, 2, 3,    220),
        (1, False, 1, 2,    220),
        (0, True,  0, 1,    270),
        (0, False, 3, None, 230),
        (0, False, 0, None, 250),
        (1, False, 1, None, 210),
        (0, False, 2, None, 230),
        (0, False, 1, None, 230),
    ]
    frames, durations = [], []
    for bounce, blink, tail_pose, hy, dur in specs:
        grid = blank(w_px, H_PX)
        ox = 3
        oy = 10 - bounce

        # 胖嘟嘟大紫尾巴先画
        draw_fluffy_tail(grid, bx=ox + 20, by=oy + 19, pose=tail_pose)

        # 坐姿白身子 + 右侧紫毛长背 + 软萌三段小短腿（严格还原原图坐姿！）
        body_rows = [
            (15, [(5, 16)], [(17, 20)]),
            (16, [(4, 16)], [(17, 20)]),
            (17, [(4, 17)], [(18, 21)]),
            (18, [(4, 17)], [(18, 21)]),
            (19, [(4, 18)], [(19, 21)]),
            (20, [(4, 18)], [(19, 20)]),
        ]
        for dy, w_spans, v_spans in body_rows:
            for x0, x1 in v_spans:
                fill_rect(grid, ox + x0, oy + dy, ox + x1, oy + dy, "V")
            for x0, x1 in w_spans:
                fill_rect(grid, ox + x0, oy + dy, ox + x1, oy + dy, "W")

        # 头部压在身体上
        draw_fluffy_head(grid, ox=ox, oy=oy, blink=blink)

        # 自动补全温柔的 1px 灰紫像素描边
        auto_outline(grid)

        # 还原原图可爱的小短腿分叉描边细节
        put(grid, ox + 9, oy + 19, "O")
        put(grid, ox + 9, oy + 20, "O")
        put(grid, ox + 14, oy + 19, "O")
        put(grid, ox + 14, oy + 20, "O")

        if hy is not None:
            draw_heart(grid, ox + 10, hy)

        frames.append(grid_to_img(grid))
        durations.append(dur)

    out_gif = ASSETS_DIR / "cute-cat.gif"
    frames[0].save(
        out_gif,
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
        disposal=2,
        transparency=0,
    )
    print(f"Generated {out_gif} ({out_gif.stat().st_size} bytes)")


# 2. 同款毛茸茸紫耳小白猫敲代码动图（宽 44px，高 34px，桌底基线 y=31）
def build_coding_cat():
    w_px = 44
    specs = [
        # head_dy, blink, tail, left_up, right_up, flash, code_p, spark, heart_y, dur
        (0, False, 0, True,  False, 2, 0, 1, None, 145),
        (0, False, 1, False, True,  1, 1, 2, None, 145),
        (1, False, 2, True,  False, 2, 2, 3, None, 145),
        (0, False, 1, False, True,  1, 0, 1, None, 145),
        (0, False, 0, True,  False, 2, 1, 2, 2,    155),
        (1, True,  3, False, False, 3, 2, 3, 1,    220),
        (0, False, 0, False, True,  1, 0, 1, 1,    155),
        (0, False, 1, True,  False, 2, 1, 2, None, 145),
        (1, False, 2, False, True,  1, 2, 3, None, 145),
        (0, False, 1, True,  False, 2, 0, 0, None, 145),
    ]
    frames, durations = [], []
    for head_dy, blink, tail_pose, left_up, right_up, flash, code_p, spark, hy, dur in specs:
        grid = blank(w_px, H_PX)
        ox = 11
        oy = 6 + head_dy

        # 胖大紫尾巴在右侧跟着节奏摇摆
        draw_fluffy_tail(grid, bx=ox + 20, by=26, pose=tail_pose)

        # 上半身坐在桌子后面
        for dy in range(15, 22):
            fill_rect(grid, ox + 5, oy + dy, ox + 17, oy + dy, "W")
            fill_rect(grid, ox + 18, oy + dy, ox + 20, oy + dy, "V")

        draw_fluffy_head(grid, ox=ox, oy=oy, blink=blink)
        auto_outline(grid)

        # 桌面与柔和紫笔记本电脑（桌底稳稳落在 y=31，与 cute-cat 完美齐平！）
        fill_rect(grid, 2, 29, 41, 29, "O")
        fill_rect(grid, 3, 30, 40, 30, "T")
        fill_rect(grid, 2, 31, 41, 31, "O")

        # 左侧微发光紫色笔记本屏幕（x=3..12, y=18..28）
        fill_rect(grid, 3, 18, 12, 28, "O")
        fill_rect(grid, 4, 19, 11, 27, "D")
        if code_p % 3 == 0:
            fill_rect(grid, 5, 20, 10, 20, "N")
            fill_rect(grid, 5, 22, 8, 22, "H")
            fill_rect(grid, 5, 24, 10, 24, "V")
        elif code_p % 3 == 1:
            fill_rect(grid, 5, 20, 8, 20, "V")
            fill_rect(grid, 5, 22, 10, 22, "N")
            fill_rect(grid, 5, 24, 7, 24, "H")
        else:
            fill_rect(grid, 5, 20, 10, 20, "H")
            fill_rect(grid, 5, 22, 7, 22, "V")
            fill_rect(grid, 5, 24, 10, 24, "N")

        # 机械键盘（小猫正前方，x=13..31, y=26..28）
        fill_rect(grid, 13, 26, 31, 28, "O")
        fill_rect(grid, 14, 27, 30, 27, "M")
        for kx in (15, 17, 19, 21, 23, 25, 27, 29):
            put(grid, kx, 27, "D")
        if flash == 1:
            put(grid, 16, 27, "N")
            put(grid, 18, 27, "H")
        elif flash == 2:
            put(grid, 26, 27, "N")
            put(grid, 28, 27, "H")
        elif flash == 3:
            put(grid, 16, 27, "H")
            put(grid, 22, 27, "N")
            put(grid, 28, 27, "H")

        # 左右软萌小白爪交替敲键盘
        if left_up:
            fill_rect(grid, 17, 22, 20, 24, "O")
            fill_rect(grid, 18, 23, 19, 23, "W")
            put(grid, 18, 24, "P")
        else:
            fill_rect(grid, 17, 25, 20, 27, "O")
            fill_rect(grid, 18, 26, 19, 26, "W")

        if right_up:
            fill_rect(grid, 24, 22, 27, 24, "O")
            fill_rect(grid, 25, 23, 26, 23, "W")
            put(grid, 26, 24, "P")
        else:
            fill_rect(grid, 24, 25, 27, 27, "O")
            fill_rect(grid, 25, 26, 26, 26, "W")

        # 屏幕上方飘动的小代码火花
        if spark == 1:
            put(grid, 6, 15, "N")
            put(grid, 9, 14, "H")
        elif spark == 2:
            put(grid, 5, 13, "V")
            put(grid, 8, 12, "N")
            put(grid, 7, 15, "H")
        elif spark == 3:
            put(grid, 6, 11, "H")
            put(grid, 9, 13, "V")

        if hy is not None:
            draw_heart(grid, ox + 9, hy)

        frames.append(grid_to_img(grid))
        durations.append(dur)

    out_gif = ASSETS_DIR / "coding-cat.gif"
    frames[0].save(
        out_gif,
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
        disposal=2,
        transparency=0,
    )
    print(f"Generated {out_gif} ({out_gif.stat().st_size} bytes)")


# 3. 同像素比例、同柔和描边、同基线（y=31）的冒紫气热咖啡杯
def build_pixel_coffee():
    w_px = 18
    steam_phases = [
        [(6, 16), (7, 14), (6, 12), (11, 17), (10, 15), (11, 13)],
        [(7, 15), (6, 13), (7, 11), (10, 16), (11, 14), (10, 12)],
        [(6, 14), (7, 12), (6, 10), (11, 15), (10, 13), (11, 11)],
        [(7, 16), (6, 14), (7, 12), (10, 17), (11, 15), (10, 13)],
        [(6, 15), (7, 13), (6, 11), (11, 16), (10, 14), (11, 12)],
        [(7, 14), (6, 12), (7, 10), (10, 15), (11, 13), (10, 11)],
        [(6, 16), (7, 14), (6, 12), (11, 17), (10, 15), (11, 13)],
        [(7, 15), (6, 13), (7, 11), (10, 16), (11, 14), (10, 12)],
    ]
    frames, durations = [], []
    for steam in steam_phases:
        grid = blank(w_px, H_PX)
        for idx, (sx, sy) in enumerate(steam):
            put(grid, sx, sy, "N" if idx % 3 == 0 else ("V" if idx % 3 == 1 else "P"))

        # 杯口 y=20，杯底托盘 y=31（与两只新小猫完美齐平）
        fill_rect(grid, 4, 20, 12, 20, "O")
        fill_rect(grid, 5, 21, 11, 21, "D")
        put(grid, 6, 21, "M")
        put(grid, 7, 21, "M")

        fill_rect(grid, 4, 21, 4, 29, "O")
        fill_rect(grid, 12, 21, 12, 29, "O")
        fill_rect(grid, 5, 22, 11, 29, "W")
        fill_rect(grid, 10, 22, 11, 29, "V")
        fill_rect(grid, 5, 24, 11, 27, "V")
        fill_rect(grid, 10, 24, 11, 27, "U")
        # 杯身小粉心
        put(grid, 7, 25, "H")
        put(grid, 9, 25, "H")
        put(grid, 8, 26, "H")

        # 杯把
        put(grid, 13, 23, "O")
        put(grid, 14, 23, "O")
        put(grid, 15, 24, "O")
        put(grid, 15, 25, "O")
        put(grid, 15, 26, "O")
        put(grid, 14, 27, "O")
        put(grid, 13, 27, "O")
        put(grid, 13, 24, "W")
        put(grid, 14, 24, "W")
        put(grid, 14, 25, "V")
        put(grid, 14, 26, "V")
        put(grid, 13, 26, "W")

        # 托盘（y=30..31）
        fill_rect(grid, 3, 30, 13, 30, "V")
        put(grid, 3, 30, "O")
        put(grid, 13, 30, "O")
        fill_rect(grid, 5, 30, 11, 30, "W")
        put(grid, 11, 30, "V")
        fill_rect(grid, 2, 31, 14, 31, "O")

        frames.append(grid_to_img(grid))
        durations.append(220)

    out_gif = ASSETS_DIR / "pixel-coffee.gif"
    frames[0].save(
        out_gif,
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
        disposal=2,
        transparency=0,
    )
    print(f"Generated {out_gif} ({out_gif.stat().st_size} bytes)")


def main():
    build_cute_cat()
    build_coding_cat()
    build_pixel_coffee()


if __name__ == "__main__":
    main()
