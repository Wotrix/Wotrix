from pathlib import Path
from collections import deque
import math
import numpy as np
from PIL import Image, ImageDraw

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
RAW_UPLOAD = Path(
    r"C:\Users\Wotrix\.gemini\antigravity\brain\034d62e3-d33b-4114-8508-4b5d9af8a008\.user_uploaded\media_1798286413863_c390ffd3.jpg"
)
BASE_SPRITE_PATH = ASSETS_DIR / "cat-sprite-base.png"

OUTLINE_COL = (146, 136, 176, 255)   # 原画柔灰紫描边
EYE_COL = (112, 102, 140, 255)       # 原画灰紫眼睛色
WHITE_COL = (255, 253, 255, 255)     # 原画纯白毛色
LAV_COL = (212, 202, 246, 255)       # 原画薰衣草紫毛色
LAV_DARK = (186, 173, 228, 255)
PINK_COL = (252, 206, 222, 255)      # 原画软粉腮红
HEART_COL = (244, 132, 184, 255)     # 软粉小爱心
SCREEN_BG = (46, 36, 76, 255)        # 笔记本屏幕深紫
DESK_COL = (118, 106, 158, 255)      # 桌面紫灰
KEY_COL = (78, 66, 118, 255)         # 键盘紫灰
CODE_A = (208, 192, 255, 255)
CODE_B = (249, 156, 204, 255)


def extract_or_load_base_cat():
    """从原图精准去背提取原画本尊小猫（保留完整柔灰紫描边与蓬松大尾巴），并修圆脚底草叶缺口"""
    if RAW_UPLOAD.exists():
        im = Image.open(RAW_UPLOAD).convert("RGB").resize((362, 272), Image.Resampling.BILINEAR)
        arr = np.array(im, dtype=np.int16)
        H, W = arr.shape[:2]
        R, G, B = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

        # 精准区分蓝天、绿草、太阳黄（完整保护薰衣草紫毛与灰紫描边）
        is_sky = (G - R > 16) & (B - G > 12) & (B > 150)
        is_grass = (G - R > 8) & (G - B > 8) & (G > 100)
        is_sun = (R > 195) & (G > 165) & (B < 150)
        non_bg = ~(is_sky | is_grass | is_sun)

        visited = np.zeros((H, W), dtype=bool)
        main_fg = np.zeros((H, W), dtype=bool)
        q = deque([(150, 172)])
        visited[150, 172] = True
        while q:
            y, x = q.popleft()
            main_fg[y, x] = True
            for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= ny < H and 0 <= nx < W and not visited[ny, nx] and non_bg[ny, nx]:
                    visited[ny, nx] = True
                    q.append((ny, nx))

        ys, xs = np.where(main_fg)
        y0, y1 = max(0, ys.min() - 2), min(H, ys.max() + 3)
        x0, x1 = max(0, xs.min() - 2), min(W, xs.max() + 3)

        rgba = np.zeros((y1 - y0, x1 - x0, 4), dtype=np.uint8)
        rgba[:, :, :3] = arr[y0:y1, x0:x1].astype(np.uint8)
        rgba[:, :, 3] = (main_fg[y0:y1, x0:x1].astype(np.uint8)) * 255

        # 温和清理底部草叶遮挡留下的锯齿缺口：把脚底区域 (x=48..172, y=156..174) 修平并补一圈柔和描边
        h_c, w_c = rgba.shape[:2]
        foot_line = h_c - 7  # 脚底平齐线
        for x in range(44, min(w_c, 176)):
            col_alpha = np.where(rgba[:foot_line, x, 3] > 0)[0]
            if len(col_alpha) == 0:
                continue
            top_y = col_alpha[0]
            if top_y > 140:
                continue
            # 填补脚底上方 18px 内被草叶咬掉的空白（用纯白或右侧淡紫补齐）
            bot_y = col_alpha[-1]
            if bot_y >= foot_line - 18:
                fill_col = WHITE_COL if x < 154 else LAV_COL
                for y in range(bot_y, foot_line):
                    rgba[y, x] = fill_col
                # 脚底温和描边（2px 粗，匹配原画手绘描边质感）
                for y in range(foot_line, min(h_c, foot_line + 4)):
                    rgba[y, x] = OUTLINE_COL
                # 去掉 foot_line+4 以下多余的草尖残渣
                if foot_line + 4 < h_c:
                    rgba[foot_line + 4 :, x] = (0, 0, 0, 0)

        # 清理边缘 1px 残留微偏绿像素，使其更融入深色与浅色背景
        a_mask = rgba[:, :, 3] > 0
        rg_diff = rgba[:, :, 1].astype(np.int16) - rgba[:, :, 0].astype(np.int16)
        gb_diff = rgba[:, :, 1].astype(np.int16) - rgba[:, :, 2].astype(np.int16)
        greenish = a_mask & (rg_diff > 3) & (gb_diff > 3)
        rgba[greenish] = OUTLINE_COL

        # 降采样到 2x 原生像素风尺寸（约 132x96，既保留原画全部神韵又线条干净利落）
        base_im = Image.fromarray(rgba, "RGBA")
        base_im.save(BASE_SPRITE_PATH)
        return base_im

    return Image.open(BASE_SPRITE_PATH).convert("RGBA")


def split_body_and_tail(base_im):
    """将原画小猫平滑拆分为「身体」与「大紫尾巴」，便于尾巴独立摇摆！"""
    arr = np.array(base_im)
    H, W = arr.shape[:2]

    # 观察 252x182 坐标系：尾巴在右下方 x >= 173, y >= 86 区域
    # 使用斜切线把尾根优雅分开，保留一小段重叠区防旋转露缝
    yy, xx = np.mgrid[0:H, 0:W]
    tail_region = (xx >= 175) & (yy >= 84) & ((xx - 175) * 0.9 + (yy - 148) * 0.15 >= -4)
    # 身体保留到尾根内侧，去掉尾巴主段
    body_arr = arr.copy()
    cut_tail = (xx >= 180) & (yy >= 84)
    body_arr[cut_tail] = (0, 0, 0, 0)

    tail_arr = np.zeros_like(arr)
    tail_mask = tail_region & (arr[:, :, 3] > 0)
    tail_arr[tail_mask] = arr[tail_mask]

    return Image.fromarray(body_arr, "RGBA"), Image.fromarray(tail_arr, "RGBA")


def make_blink_body(body_im):
    """在原画小猫身体上制作温柔闭眼版本（把原画两只竖眼填白并画上原画同色系弯弯笑眼）"""
    im = body_im.copy()
    arr = np.array(im)
    # 原画左眼大致在 x=56..78, y=68..96；右眼大致在 x=104..124, y=72..98
    # 精准识别这两个框内的灰紫眼珠像素并替换为纯白，再画柔美圆润的闭眼微弧
    for (x0, x1, y0, y1) in [(52, 82, 64, 98), (100, 128, 68, 100)]:
        sub = arr[y0:y1, x0:x1]
        r, g, b, a = sub[:, :, 0], sub[:, :, 1], sub[:, :, 2], sub[:, :, 3]
        # 彻底擦除原画眼珠及其抗锯齿淡灰边缘（保留纯白底与外侧粉腮红）
        is_eye = (a > 0) & (r < 232) & (g < 228) & ((r.astype(np.int16) - b.astype(np.int16)) < 16)
        sub[is_eye] = WHITE_COL
        arr[y0:y1, x0:x1] = sub

    out = Image.fromarray(arr, "RGBA")
    draw = ImageDraw.Draw(out)
    # 原画粗细同款温柔微笑弯眼（带轻微歪头倾斜）
    draw.arc([58, 79, 77, 93], start=195, end=345, fill=EYE_COL, width=4)
    draw.arc([104, 82, 123, 96], start=195, end=345, fill=EYE_COL, width=4)
    return out


def draw_soft_heart(canvas, cx, cy, s=1.0):
    """在原画小猫头顶画一颗同画风柔和手绘小粉爱心"""
    draw = ImageDraw.Draw(canvas)
    r = max(2, int(round(4.5 * s)))
    # 两个圆 + 下方三角形组成圆润饱满爱心
    draw.ellipse([cx - r * 2 + 1, cy - r, cx + 1, cy + r], fill=HEART_COL)
    draw.ellipse([cx - 1, cy - r, cx + r * 2 - 1, cy + r], fill=HEART_COL)
    draw.polygon(
        [(cx - r * 2 + 1, cy + 1), (cx + r * 2 - 1, cy + 1), (cx, cy + int(r * 2.2))],
        fill=HEART_COL,
    )


def rotate_tail_around_pivot(tail_im, angle_deg, pivot=(177, 152)):
    """绕尾根精准旋转原画大紫尾巴"""
    w, h = tail_im.size
    # 扩展画布避免旋转裁切
    pad = 40
    big = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    big.paste(tail_im, (pad, pad))
    rot = big.rotate(
        angle_deg,
        resample=Image.Resampling.BILINEAR,
        center=(pivot[0] + pad, pivot[1] + pad),
    )
    return rot, pad


def compose_cat(body_im, tail_im, tail_angle=0.0, bounce_y=0, heart_offset=None, out_size=(280, 232), paste_xy=(14, 42)):
    """把原画身体与旋转后的大紫尾巴无缝合成到高分辨率画布"""
    canvas = Image.new("RGBA", out_size, (0, 0, 0, 0))
    rot_tail, pad = rotate_tail_around_pivot(tail_im, tail_angle)
    tx = paste_xy[0] - pad
    ty = paste_xy[1] - pad - bounce_y
    canvas.alpha_composite(rot_tail, (tx, ty))
    canvas.alpha_composite(body_im, (paste_xy[0], paste_xy[1] - bounce_y))
    if heart_offset is not None:
        hx, hy, hs = heart_offset
        draw_soft_heart(canvas, hx, hy, hs)
    return canvas


def to_gif_frame(rgba_im, target_h=102):
    """高质量透明底缩放并量化为干净 GIF 帧（保留原画柔和感、零杂边）"""
    w, h = rgba_im.size
    target_w = int(round(w * (target_h / h)))
    resized = rgba_im.resize((target_w, target_h), Image.Resampling.LANCZOS)

    # 清除极低透明度的半透明灰边，确保在 GitHub 深浅双背景下轮廓干净利落
    arr = np.array(resized)
    alpha = arr[:, :, 3]
    arr[alpha < 110] = (0, 0, 0, 0)
    arr[alpha >= 110, 3] = 255
    clean = Image.fromarray(arr, "RGBA")

    # 转为带精确透明色槽 0 的 P 模式调色板，避免 GIF 出现黑边或抖动噪点
    rgb = clean.convert("RGB")
    quant = rgb.quantize(colors=254, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q_arr = np.array(quant, dtype=np.uint8)
    pal = quant.getpalette()[: 254 * 3]
    # 把索引 0 留给透明，其余全部 +1
    new_arr = np.where(arr[:, :, 3] == 0, 0, q_arr + 1).astype(np.uint8)
    new_pal = [0, 0, 0] + pal + [0] * (256 * 3 - 3 - len(pal))
    out = Image.fromarray(new_arr, mode="P")
    out.putpalette(new_pal)
    return out


# 1. 原画本尊坐姿摇大紫尾巴 + 眨眼 + 冒爱心动图
def build_cute_cat(body_open, body_blink, tail_im):
    specs = [
        # (blink, tail_angle, bounce_y, heart(x,y,s) or None, dur_ms)
        (False,  0.0, 0, None,           220),
        (False,  5.5, 0, None,           200),
        (False,  9.5, 3, (124, 34, 0.9), 200),
        (False,  5.0, 4, (126, 24, 1.1), 200),
        (True,   0.0, 2, (124, 16, 1.0), 260),  # 温柔闭眼 + 软粉爱心
        (False, -5.0, 0, None,           210),
        (False, -7.5, 0, None,           210),
        (False, -3.5, 2, None,           200),
        (False,  2.5, 3, None,           200),
        (False,  4.0, 1, None,           210),
    ]
    frames, durations = [], []
    for blink, ang, by, heart, dur in specs:
        body = body_blink if blink else body_open
        comp = compose_cat(body, tail_im, tail_angle=ang, bounce_y=by, heart_offset=heart)
        frames.append(to_gif_frame(comp, target_h=102))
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


# 2. 同一只原画小猫本尊敲代码动图（同画风柔和紫笔记本 + 左右软萌小白爪拍键盘）
def draw_coding_desk_overlay(canvas, left_up=False, right_up=False, key_flash=0, code_phase=0):
    draw = ImageDraw.Draw(canvas)
    W, H = canvas.size
    # 桌面底边精准落在 y=214..225（与原画坐姿小猫脚底基线 y=220 完全齐平！）
    desk_y = 212
    draw.rounded_rectangle([10, desk_y, W - 10, desk_y + 13], radius=5, fill=DESK_COL, outline=OUTLINE_COL, width=4)

    # 左侧同画风柔灰紫描边发光笔记本屏幕（斜放一点，不挡小猫萌脸！）
    lx0, ly0, lx1, ly1 = 16, 134, 88, desk_y + 2
    draw.rounded_rectangle([lx0, ly0, lx1, ly1], radius=10, fill=SCREEN_BG, outline=OUTLINE_COL, width=5)
    # 屏幕内跳动的紫色/软粉代码行
    code_sets = [
        [(28, 150, 74, CODE_A), (28, 166, 62, CODE_B), (28, 182, 72, LAV_COL), (28, 196, 54, CODE_A)],
        [(28, 150, 60, LAV_COL), (28, 166, 75, CODE_A), (28, 182, 56, CODE_B), (28, 196, 70, LAV_COL)],
        [(28, 150, 72, CODE_B), (28, 166, 58, LAV_COL), (28, 182, 75, CODE_A), (28, 196, 62, CODE_B)],
    ]
    for x_a, y_a, x_b, col in code_sets[code_phase % 3]:
        draw.rounded_rectangle([x_a, y_a, x_b, y_a + 7], radius=3, fill=col)

    # 键盘放在小猫正前方（x=94..222, y=194..214）
    kx0, ky0, kx1, ky1 = 94, 194, 224, desk_y + 2
    draw.rounded_rectangle([kx0, ky0, kx1, ky1], radius=7, fill=KEY_COL, outline=OUTLINE_COL, width=4)
    for idx, kx in enumerate(range(106, 214, 14)):
        kcol = SCREEN_BG
        if key_flash == 1 and idx in (1, 2):
            kcol = CODE_B
        elif key_flash == 2 and idx in (5, 6):
            kcol = CODE_A
        elif key_flash == 3 and idx in (1, 4, 6):
            kcol = CODE_B if idx != 4 else CODE_A
        draw.rounded_rectangle([kx, 201, kx + 9, 208], radius=2, fill=kcol)

    # Bongo Cat 式左右软萌小白爪（原画同款柔灰紫描边 + 软粉肉垫！）
    # 左爪
    if left_up:
        draw.rounded_rectangle([114, 164, 144, 188], radius=12, fill=WHITE_COL, outline=OUTLINE_COL, width=5)
        draw.ellipse([123, 173, 135, 182], fill=PINK_COL)
    else:
        draw.rounded_rectangle([114, 184, 144, 206], radius=11, fill=WHITE_COL, outline=OUTLINE_COL, width=5)

    # 右爪
    if right_up:
        draw.rounded_rectangle([176, 164, 206, 188], radius=12, fill=WHITE_COL, outline=OUTLINE_COL, width=5)
        draw.ellipse([185, 173, 197, 182], fill=PINK_COL)
    else:
        draw.rounded_rectangle([176, 184, 206, 206], radius=11, fill=WHITE_COL, outline=OUTLINE_COL, width=5)

    # 屏幕上方飘浮的两颗小代码火花
    sparks = [
        [(36, 118, CODE_A), (56, 108, CODE_B)],
        [(30, 106, LAV_COL), (52, 96, CODE_A), (64, 116, CODE_B)],
        [(40, 94, CODE_B), (62, 106, LAV_COL)],
    ]
    for sx, sy, scol in sparks[code_phase % 3]:
        draw.rounded_rectangle([sx, sy, sx + 8, sy + 8], radius=2, fill=scol)


def build_coding_cat(body_open, body_blink, tail_im):
    specs = [
        # (blink, tail_ang, bounce_y, left_up, right_up, flash, code_p, heart, dur)
        (False,  0.0, 0, True,  False, 2, 0, None,           145),
        (False,  5.0, 0, False, True,  1, 1, None,           145),
        (False,  8.5, 3, True,  False, 2, 2, None,           145),
        (False,  4.0, 0, False, True,  1, 0, None,           145),
        (False,  0.0, 2, True,  False, 2, 1, (166, 28, 0.9), 155),
        (True,  -5.5, 4, False, False, 3, 2, (168, 18, 1.1), 220),
        (False, -3.0, 1, False, True,  1, 0, (166, 14, 0.9), 155),
        (False,  2.5, 0, True,  False, 2, 1, None,           145),
        (False,  6.5, 3, False, True,  1, 2, None,           145),
        (False,  3.0, 0, True,  False, 2, 0, None,           145),
    ]
    frames, durations = [], []
    for blink, ang, by, lu, ru, flash, cp, heart, dur in specs:
        body = body_blink if blink else body_open
        comp = compose_cat(
            body,
            tail_im,
            tail_angle=ang,
            bounce_y=by,
            heart_offset=heart,
            out_size=(348, 232),
            paste_xy=(66, 36),
        )
        draw_coding_desk_overlay(comp, left_up=lu, right_up=ru, key_flash=flash, code_phase=cp)
        frames.append(to_gif_frame(comp, target_h=102))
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


# 3. 同步画风的柔灰紫描边冒热气咖啡杯（同 102px 高度，杯底精准对齐基线）
def build_pixel_coffee():
    W, H = 136, 232
    steam_offsets = [0, -6, -12, -4, -10, -16, -2, -8]
    frames, durations = [], []
    for idx, dy in enumerate(steam_offsets):
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)

        # 三缕飘升的淡紫白柔和热气
        for sx, phase_shift, col in [(50, 0, CODE_A), (68, -6, LAV_COL), (84, 3, PINK_COL)]:
            y_base = 128 + dy + phase_shift
            draw.rounded_rectangle([sx, y_base, sx + 7, y_base + 14], radius=3, fill=col)
            draw.rounded_rectangle([sx + 4, y_base - 18, sx + 10, y_base - 6], radius=3, fill=col)

        # 圆润杯把
        draw.rounded_rectangle([88, 162, 114, 200], radius=14, fill=(0, 0, 0, 0), outline=OUTLINE_COL, width=6)

        # 奶白杯身（杯底落在 y=218，托盘 y=224 与猫脚/桌底完美齐平！）
        draw.rounded_rectangle([32, 146, 98, 218], radius=14, fill=WHITE_COL, outline=OUTLINE_COL, width=6)
        # 薰衣草紫杯套 + 软粉小心心
        draw.rectangle([38, 170, 92, 198], fill=LAV_COL)
        draw_soft_heart(canvas, 65, 182, s=1.15)
        # 杯口咖啡面
        draw.rounded_rectangle([38, 151, 92, 160], radius=4, fill=SCREEN_BG)
        # 小托盘
        draw.rounded_rectangle([20, 214, 112, 225], radius=5, fill=LAV_COL, outline=OUTLINE_COL, width=5)

        frames.append(to_gif_frame(canvas, target_h=102))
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


# 4. 同本尊「趴在电脑前打盹冒 zZz」动图（连续 3 天无提交时自动切换）
def draw_pixel_z(draw, x, y, s, col):
    """用柔和手绘粗笔触画一个可爱的小写 z"""
    draw.rounded_rectangle([x, y, x + s, y + max(2, s // 4)], radius=1, fill=col)
    draw.line([(x + s - 1, y + 1), (x + 1, y + s - 1)], fill=col, width=max(2, s // 3))
    draw.rounded_rectangle([x, y + s - max(2, s // 4), x + s, y + s], radius=1, fill=col)


def build_sleeping_cat(body_blink, tail_im):
    # 慢悠悠的呼吸节奏（8 帧，每帧 320ms）
    specs = [
        # (tail_ang, breathe_y, z_phase, dur)
        (-2.0, 0, 0, 320),
        ( 0.0, 1, 1, 320),
        ( 2.5, 2, 2, 340),
        ( 4.0, 2, 3, 340),
        ( 2.0, 1, 4, 320),
        ( 0.0, 0, 5, 320),
        (-2.5, 0, 6, 320),
        (-3.5, 0, 7, 320),
    ]
    frames, durations = [], []
    for ang, by, zp, dur in specs:
        comp = compose_cat(
            body_blink,
            tail_im,
            tail_angle=ang,
            bounce_y=by,
            heart_offset=None,
            out_size=(348, 232),
            paste_xy=(66, 44),  # 微微趴低一点，更有打盹感
        )
        draw = ImageDraw.Draw(comp)
        W, H = comp.size
        desk_y = 212
        # 同款桌面与熄屏待机的紫色小笔记本
        draw.rounded_rectangle([10, desk_y, W - 10, desk_y + 13], radius=5, fill=DESK_COL, outline=OUTLINE_COL, width=4)
        draw.rounded_rectangle([16, 138, 88, desk_y + 2], radius=10, fill=SCREEN_BG, outline=OUTLINE_COL, width=5)
        # 待机屏保：一颗淡淡的紫色小月亮/呼吸微点
        draw.ellipse([44, 166, 62, 184], fill=LAV_COL if zp % 4 < 2 else LAV_DARK)
        draw.ellipse([50, 164, 66, 180], fill=SCREEN_BG)

        # 键盘 + 两只软白小爪乖乖搭在键盘边休息
        draw.rounded_rectangle([94, 194, 224, desk_y + 2], radius=7, fill=KEY_COL, outline=OUTLINE_COL, width=4)
        for kx in range(106, 214, 14):
            draw.rounded_rectangle([kx, 201, kx + 9, 208], radius=2, fill=SCREEN_BG)
        draw.rounded_rectangle([114, 188, 144, 208], radius=11, fill=WHITE_COL, outline=OUTLINE_COL, width=5)
        draw.rounded_rectangle([176, 188, 206, 208], radius=11, fill=WHITE_COL, outline=OUTLINE_COL, width=5)

        # 缓缓飘升的淡紫 zZz 气泡
        z_y_shift = (zp % 4) * 5
        draw_pixel_z(draw, 196, 48 - z_y_shift, 10, CODE_A)
        if zp >= 1:
            draw_pixel_z(draw, 212, 32 - z_y_shift, 13, LAV_COL)
        if zp >= 2:
            draw_pixel_z(draw, 230, 14 - z_y_shift, 16, CODE_B)

        frames.append(to_gif_frame(comp, target_h=102))
        durations.append(dur)

    out_gif = ASSETS_DIR / "sleeping-cat.gif"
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


# 5. 512×512 紫耳小猫专属高清 GitHub 头像（同主页电光紫→薰衣草紫梦幻底）
def build_purple_avatar(base_im):
    size = 512
    # 构造细腻斜向紫色渐变 + 中心柔和薰衣草光晕
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
    t = np.clip(xx * 0.55 + yy * 0.45, 0.0, 1.0)
    # 深电光紫 #4520b8 -> 柔薰衣草紫 #7c4dff
    r = 69 * (1 - t) + 124 * t
    g = 32 * (1 - t) + 77 * t
    b = 184 * (1 - t) + 255 * t

    # 中心轻柔径向提亮（衬托白色小猫轮廓）
    dist = np.sqrt((xx - 0.5) ** 2 + (yy - 0.52) ** 2)
    glow = np.clip(1.0 - dist / 0.52, 0.0, 1.0) ** 2
    r = np.clip(r + glow * 58, 0, 255)
    g = np.clip(g + glow * 46, 0, 255)
    b = np.clip(b + glow * 42, 0, 255)

    bg_arr = np.stack([r, g, b, np.full_like(r, 255)], axis=-1).astype(np.uint8)
    canvas = Image.fromarray(bg_arr, "RGBA")

    # 缩放原画小猫至宽度 380px（留足 GitHub 圆形裁切安全边距，耳朵和胖尾巴完整露出！）
    cat_w = 376
    cat_h = int(round(base_im.height * (cat_w / base_im.width)))
    cat_scaled = base_im.resize((cat_w, cat_h), Image.Resampling.LANCZOS)

    # 柔和暗紫投影让小猫有立体悬浮感
    shadow_alpha = cat_scaled.split()[3].point(lambda a: int(a * 0.28))
    shadow = Image.new("RGBA", cat_scaled.size, (28, 12, 74, 255))
    shadow.putalpha(shadow_alpha)

    px = (size - cat_w) // 2 + 8
    py = (size - cat_h) // 2 + 12
    canvas.alpha_composite(shadow, (px, py + 10))
    canvas.alpha_composite(cat_scaled, (px, py))

    out_path = ASSETS_DIR.parent / "avatar-3threes.png"
    canvas.convert("RGB").save(out_path, optimize=True)
    print(f"Generated avatar: {out_path} ({out_path.stat().st_size} bytes)")


def main():
    base_im = extract_or_load_base_cat()
    body_open, tail_im = split_body_and_tail(base_im)
    body_blink = make_blink_body(body_open)

    build_coding_cat(body_open, body_blink, tail_im)
    build_sleeping_cat(body_blink, tail_im)
    build_pixel_coffee()
    build_purple_avatar(base_im)


if __name__ == "__main__":
    main()
