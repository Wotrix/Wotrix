from pathlib import Path
from PIL import Image

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"

PALETTE = {
    ".": (0, 0, 0, 0),            # 透明
    "K": (52, 30, 88, 255),       # 深紫描边（浅色与深色背景下皆清晰）
    "W": (252, 250, 255, 255),    # 小白猫毛色
    "S": (229, 221, 248, 255),    # 柔薰衣草阴影
    "P": (249, 168, 212, 255),    # 粉红内耳 / 腮红 / 肉垫
    "H": (244, 114, 182, 255),    # 小爱心 / 代码高亮粉
    "C": (109, 61, 240, 255),     # 紫色项圈 / 尾巴主色
    "L": (167, 139, 250, 255),    # 亮紫高光 / 屏幕微光
    "G": (253, 224, 71, 255),     # 小铃铛金色
    "E": (46, 16, 101, 255),      # 眼睛深紫黑
    "B": (255, 255, 255, 255),    # 眼睛高光
    "D": (34, 24, 62, 255),       # 笔记本机身 / 键盘深紫黑
    "M": (69, 53, 115, 255),      # 键盘键帽 / 笔记本边框灰紫
    "N": (196, 181, 253, 255),    # 按键点亮 / 屏幕代码亮紫
    "T": (91, 70, 148, 255),      # 桌面边条
}

H_PX = 28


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


def draw_tail(grid, base_x, base_y, tail_pose):
    if tail_pose == 0:
        tail = [(base_x, base_y), (base_x + 1, base_y - 1), (base_x + 2, base_y - 2), (base_x + 2, base_y - 3), (base_x + 1, base_y - 4)]
    elif tail_pose == 1:
        tail = [(base_x, base_y), (base_x + 1, base_y - 1), (base_x + 2, base_y - 2), (base_x + 3, base_y - 3), (base_x + 3, base_y - 4)]
    elif tail_pose == 2:
        tail = [(base_x, base_y), (base_x + 1, base_y), (base_x + 2, base_y - 1), (base_x + 3, base_y - 2), (base_x + 4, base_y - 3)]
    else:
        tail = [(base_x, base_y), (base_x + 1, base_y - 1), (base_x + 2, base_y - 2), (base_x + 2, base_y - 3), (base_x + 2, base_y - 4)]

    h = len(grid)
    w = len(grid[0])
    for x, y in tail:
        for nx, ny in [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]:
            if 0 <= ny < h and 0 <= nx < w and grid[ny][nx] == ".":
                grid[ny][nx] = "K"
    for i, (x, y) in enumerate(tail):
        put(grid, x, y, "L" if i == len(tail) - 1 else "C")


def draw_cat_body(grid, ox, oy, blink=False, with_feet=False):
    cat_lines = [
        "..KK..........KK..",  # +0
        ".KPKK........KKPK.",  # +1
        ".KPWKKKKKKKKKKWPK.",  # +2
        ".KWWWWWWWWWWWWWWK.",  # +3
        "KWWWWWWWWWWWWWWWWK",  # +4
        "KWWWEWWWWWWWWEWWWK",  # +5
        "KWWBEWWWWWWWWBEWWK",  # +6
        "KWPWWWWKWWKWWWWPWK",  # +7
        ".KWWWWWWKKWWWWWWK.",  # +8
        "..KKCCCCCCCCCCKK..",  # +9
        ".KWWKCCCGGCCCKWWK.",  # +10
        "KWWWWKKKKKKKKWWWWK",  # +11
        "KWWWWWWWWWWWWWWWWK",  # +12
        "KWWWSWWWWWWWWSWWWK",  # +13
        "KWWWSWWWWWWWWSWWWK",  # +14
    ]
    if with_feet:
        cat_lines.extend([
            ".KWWKWWWWWWWWKWWK.",  # +15
            ".KKKKKKKKKKKKKKKK.",  # +16
        ])

    for r, line in enumerate(cat_lines):
        for c, ch in enumerate(line):
            if ch != ".":
                put(grid, ox + c, oy + r, ch)

    y10, y11, y12, y13 = oy + 5, oy + 6, oy + 7, oy + 8
    for y in (y10, y11):
        for x in range(ox + 3, ox + 15):
            if 0 <= y < len(grid) and 0 <= x < len(grid[0]) and grid[y][x] in ("E", "B"):
                put(grid, x, y, "W")

    if blink:
        for x in (ox + 3, ox + 4, ox + 13, ox + 14):
            put(grid, x, y11, "E")
    else:
        put(grid, ox + 3, y10, "B")
        put(grid, ox + 4, y10, "E")
        put(grid, ox + 3, y11, "E")
        put(grid, ox + 4, y11, "E")
        put(grid, ox + 13, y10, "B")
        put(grid, ox + 14, y10, "E")
        put(grid, ox + 13, y11, "E")
        put(grid, ox + 14, y11, "E")

    put(grid, ox + 2, y12, "P")
    put(grid, ox + 3, y12, "P")
    put(grid, ox + 14, y12, "P")
    put(grid, ox + 15, y12, "P")
    for x in (ox + 7, ox + 10):
        put(grid, x, y12, "W")
    put(grid, ox + 8, y12, "K")
    put(grid, ox + 9, y12, "K")
    for x in range(ox + 7, ox + 11):
        put(grid, x, y13, "W")


def grid_to_img(grid, scale=4):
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


# 1. 之前的坐着摇尾冒爱心小白猫（高度统一 28px，脚底落在 y=26，与敲代码猫完美齐平！）
def build_cute_cat():
    w_px = 26
    specs = [
        (0, False, 0, None, 240),
        (0, False, 1, None, 220),
        (1, False, 2, 3,    220),
        (1, False, 1, 2,    220),
        (0, True,  0, 1,    260),
        (0, False, 3, None, 220),
        (0, False, 0, None, 240),
        (1, False, 1, None, 200),
        (0, False, 2, None, 220),
        (0, False, 1, None, 220),
    ]
    frames, durations = [], []
    for bounce, blink, tail, hy, dur in specs:
        grid = blank(w_px, H_PX)
        oy = 10 - bounce  # 脚底在 y=26（与桌面齐平）
        draw_cat_body(grid, ox=3, oy=oy, blink=blink, with_feet=True)
        draw_tail(grid, base_x=20, base_y=24 - bounce, tail_pose=tail)
        if hy is not None:
            draw_heart(grid, 9, hy)
        frames.append(grid_to_img(grid, scale=4))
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


# 2. 同款紫项圈小白猫敲代码动图（宽 36px，高 28px，桌底在 y=26）
def build_coding_cat():
    w_px = 36
    specs = [
        (0, False, 0, True,  False, 2, 0, 1, None, 140),
        (0, False, 1, False, True,  1, 1, 2, None, 140),
        (1, False, 2, True,  False, 2, 2, 3, None, 140),
        (0, False, 1, False, True,  1, 0, 1, None, 140),
        (0, False, 0, True,  False, 2, 1, 2, 1,    150),
        (1, True,  3, False, False, 3, 2, 3, 0,    210),
        (0, False, 0, False, True,  1, 0, 1, 0,    150),
        (0, False, 1, True,  False, 2, 1, 2, None, 140),
        (1, False, 2, False, True,  1, 2, 3, None, 140),
        (0, False, 1, True,  False, 2, 0, 0, None, 140),
    ]
    frames, durations = [], []
    for head_dy, blink, tail, left_up, right_up, flash, code_p, spark, hy, dur in specs:
        grid = blank(w_px, H_PX)
        draw_cat_body(grid, ox=10, oy=5 + head_dy, blink=blink, with_feet=False)
        draw_tail(grid, base_x=28, base_y=19, tail_pose=tail)

        # 桌面与笔记本
        fill_rect(grid, 2, 24, 33, 24, "K")
        fill_rect(grid, 3, 25, 32, 25, "T")
        fill_rect(grid, 2, 26, 33, 26, "K")

        fill_rect(grid, 3, 14, 11, 23, "K")
        fill_rect(grid, 4, 15, 10, 22, "D")
        if code_p % 3 == 0:
            fill_rect(grid, 5, 16, 9, 16, "N")
            fill_rect(grid, 5, 18, 8, 18, "H")
            fill_rect(grid, 5, 20, 9, 20, "L")
        elif code_p % 3 == 1:
            fill_rect(grid, 5, 16, 8, 16, "L")
            fill_rect(grid, 5, 18, 9, 18, "N")
            fill_rect(grid, 5, 20, 7, 20, "H")
        else:
            fill_rect(grid, 5, 16, 9, 16, "H")
            fill_rect(grid, 5, 18, 7, 18, "L")
            fill_rect(grid, 5, 20, 9, 20, "N")

        fill_rect(grid, 11, 21, 27, 23, "K")
        fill_rect(grid, 12, 22, 26, 22, "M")
        for kx in (13, 15, 17, 19, 21, 23, 25):
            put(grid, kx, 22, "D")
        if flash == 1:
            put(grid, 14, 22, "N")
            put(grid, 16, 22, "H")
        elif flash == 2:
            put(grid, 22, 22, "N")
            put(grid, 24, 22, "H")
        elif flash == 3:
            put(grid, 14, 22, "H")
            put(grid, 19, 22, "N")
            put(grid, 24, 22, "H")

        # 左右小爪交替敲键盘
        if left_up:
            fill_rect(grid, 13, 17, 16, 19, "K")
            fill_rect(grid, 14, 18, 15, 18, "W")
            put(grid, 14, 19, "P")
        else:
            fill_rect(grid, 13, 20, 16, 22, "K")
            fill_rect(grid, 14, 21, 15, 21, "W")

        if right_up:
            fill_rect(grid, 21, 17, 24, 19, "K")
            fill_rect(grid, 22, 18, 23, 18, "W")
            put(grid, 23, 19, "P")
        else:
            fill_rect(grid, 21, 20, 24, 22, "K")
            fill_rect(grid, 22, 21, 23, 21, "W")

        # 屏幕代码火花
        if spark == 1:
            put(grid, 6, 11, "N")
            put(grid, 8, 10, "H")
        elif spark == 2:
            put(grid, 5, 9, "L")
            put(grid, 8, 8, "N")
            put(grid, 7, 11, "H")
        elif spark == 3:
            put(grid, 6, 7, "H")
            put(grid, 9, 9, "L")

        if hy is not None:
            draw_heart(grid, 17, hy)

        frames.append(grid_to_img(grid, scale=4))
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


# 3. 同像素比例、同基线（y=26）的冒热气紫色像素咖啡杯
def build_pixel_coffee():
    w_px = 18
    # 8 帧丝滑飘动热气循环
    steam_phases = [
        [(6, 12), (7, 10), (6, 8),  (11, 13), (10, 11), (11, 9)],
        [(7, 11), (6, 9),  (7, 7),  (10, 12), (11, 10), (10, 8)],
        [(6, 10), (7, 8),  (6, 6),  (11, 11), (10, 9),  (11, 7)],
        [(7, 12), (6, 10), (7, 8),  (10, 13), (11, 11), (10, 9)],
        [(6, 11), (7, 9),  (6, 7),  (11, 12), (10, 10), (11, 8)],
        [(7, 10), (6, 8),  (7, 6),  (10, 11), (11, 9),  (10, 7)],
        [(6, 12), (7, 10), (6, 8),  (11, 13), (10, 11), (11, 9)],
        [(7, 11), (6, 9),  (7, 7),  (10, 12), (11, 10), (10, 8)],
    ]

    frames, durations = [], []
    for idx, steam in enumerate(steam_phases):
        grid = blank(w_px, H_PX)

        # 飘升的淡紫白热气（下亮上轻）
        for s_idx, (sx, sy) in enumerate(steam):
            if s_idx % 3 == 0:
                put(grid, sx, sy, "N")
            elif s_idx % 3 == 1:
                put(grid, sx, sy, "L")
            else:
                put(grid, sx, sy, "S")

        # 咖啡杯主体（杯口 y=15，杯底 y=25，托盘 y=26 与两只小猫完美齐平）
        # 杯口暗紫咖啡面
        fill_rect(grid, 4, 15, 12, 15, "K")
        fill_rect(grid, 5, 16, 11, 16, "D")
        put(grid, 6, 16, "M")
        put(grid, 7, 16, "M")

        # 奶白杯身 + 紫色条纹与小爱心
        fill_rect(grid, 4, 16, 4, 24, "K")
        fill_rect(grid, 12, 16, 12, 24, "K")
        fill_rect(grid, 5, 17, 11, 24, "W")
        # 右侧微阴影
        fill_rect(grid, 10, 17, 11, 24, "S")
        # 紫色杯套带 + 粉小爱心点缀
        fill_rect(grid, 5, 19, 11, 22, "C")
        fill_rect(grid, 10, 19, 11, 22, "M")
        # 杯身中心小粉心（3x3）
        put(grid, 7, 20, "H")
        put(grid, 9, 20, "H")
        put(grid, 8, 21, "H")

        # 右侧圆润杯把（x=13..15, y=18..22）
        put(grid, 13, 18, "K")
        put(grid, 14, 18, "K")
        put(grid, 15, 19, "K")
        put(grid, 15, 20, "K")
        put(grid, 15, 21, "K")
        put(grid, 14, 22, "K")
        put(grid, 13, 22, "K")
        put(grid, 13, 19, "W")
        put(grid, 14, 19, "W")
        put(grid, 14, 20, "S")
        put(grid, 14, 21, "S")
        put(grid, 13, 21, "W")

        # 杯底与小托盘（稳稳落在 y=25..26）
        fill_rect(grid, 4, 25, 12, 25, "K")
        fill_rect(grid, 2, 26, 14, 26, "K")
        fill_rect(grid, 3, 25, 13, 25, "S")
        put(grid, 3, 25, "K")
        put(grid, 13, 25, "K")
        fill_rect(grid, 5, 25, 11, 25, "W")
        put(grid, 11, 25, "S")

        frames.append(grid_to_img(grid, scale=4))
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
