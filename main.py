# =====================================
# 项目4第四版：圆环逃脱 + 粒子爆炸 + 冲击波 + 火花拖尾 + 屏幕震动
# =====================================

# ========= 1. 导入库 =========
import time
import pygame
import sys
import math
import random

# ========= 2. 初始化 pygame =========
pygame.init()

# ========= 3. 创建窗口 =========
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("圆环逃脱 + 第四版特效")

# ========= 4. 创建拖尾图层 =========
fade_surface = pygame.Surface((WIDTH, HEIGHT))
fade_surface.set_alpha(30)
fade_surface.fill((0, 0, 0))

# ========= 5. 圆参数 =========
center_x = WIDTH // 2
center_y = HEIGHT // 2
circle_radius = 250

# ========= 6. 缺口角度 =========
gap_start = 320
gap_end = 340

# ========= 7. 小球参数 =========
ball_x = center_x
ball_y = center_y - 100
ball_radius = 10

speed_x = random.choice([-1, 1]) * random.uniform(3, 5)
speed_y = random.choice([-1, 1]) * random.uniform(2, 4)

ball_color = [255, 255, 255]

# ========= 8. 状态变量 =========
escaped = False
escape_time = 0
bounce_count = 0

# ========= 9. 字体 =========
font = pygame.font.Font(None, 30)

# ========= 10. 帧率控制 =========
clock = pygame.time.Clock()

# =====================================
# ========= 11. 粒子系统 =========
# =====================================
particles = []

def create_particles(x, y, color, nx, ny):
    """
    创建粒子爆炸效果
    x, y   : 爆炸位置
    color  : 粒子颜色
    nx, ny : 法向量（决定喷射方向）
    """

    # 沿法线方向喷射
    base_angle = math.atan2(ny, nx)

    # -----------------------------
    # 第一层：白色亮核心粒子
    # -----------------------------
    for _ in range(12):
        spread = random.uniform(-math.pi / 5, math.pi / 5)
        angle = base_angle + spread
        speed = random.uniform(3, 7)

        particle = {
            "x": x,
            "y": y,
            "prev_x": x,                   # 上一帧x（用于画拖尾）
            "prev_y": y,                   # 上一帧y（用于画拖尾）
            "vx": math.cos(angle) * speed,
            "vy": math.sin(angle) * speed,
            "life": random.randint(20, 30),
            "max_life": 30,
            "size": random.uniform(4, 7),
            "color": [255, 255, 255],
            "glow": True
        }
        particles.append(particle)

    # -----------------------------
    # 第二层：彩色火花粒子
    # -----------------------------
    for _ in range(25):
        spread = random.uniform(-math.pi / 3, math.pi / 3)
        angle = base_angle + spread
        speed = random.uniform(2, 6)

        particle = {
            "x": x,
            "y": y,
            "prev_x": x,
            "prev_y": y,
            "vx": math.cos(angle) * speed,
            "vy": math.sin(angle) * speed,
            "life": random.randint(30, 50),
            "max_life": 50,
            "size": random.uniform(2, 5),
            "color": color[:],
            "glow": False
        }
        particles.append(particle)

def update_particles():
    """
    更新粒子：
    1. 保存上一帧位置
    2. 更新当前位置
    3. 速度衰减
    4. 轻微下坠
    5. 缩小
    6. 寿命减少
    """
    for particle in particles[:]:
        # 先保存旧位置，后面画拖尾要用
        particle["prev_x"] = particle["x"]
        particle["prev_y"] = particle["y"]

        # 再移动
        particle["x"] += particle["vx"]
        particle["y"] += particle["vy"]

        # 空气阻力
        particle["vx"] *= 0.97
        particle["vy"] *= 0.97

        # 轻微重力，让轨迹更自然
        particle["vy"] += 0.03

        # 缩小
        particle["size"] *= 0.96

        # 寿命递减
        particle["life"] -= 1

        # 太小或寿命结束就删除
        if particle["life"] <= 0 or particle["size"] < 0.5:
            particles.remove(particle)

def draw_particles(surface, offset_x=0, offset_y=0):
    """
    绘制粒子
    这一版新增：
    1. 真正透明度
    2. 发光粒子
    3. 火花拖尾
    """
    for particle in particles:
        alpha = int(255 * (particle["life"] / particle["max_life"]))
        alpha = max(0, min(alpha, 255))

        size = max(1, int(particle["size"]))

        # ---------------------------------
        # 先画拖尾（像火花划过去）
        # ---------------------------------
        tail_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

        tail_alpha = alpha // 3
        pygame.draw.line(
            tail_surface,
            (*particle["color"], tail_alpha),
            (int(particle["prev_x"]) + offset_x, int(particle["prev_y"]) + offset_y),
            (int(particle["x"]) + offset_x, int(particle["y"]) + offset_y),
            max(1, size // 2)
        )
        surface.blit(tail_surface, (0, 0))

        # ---------------------------------
        # 发光粒子：先画光晕
        # ---------------------------------
        if particle["glow"]:
            glow_size = size * 3
            glow_surface = pygame.Surface((glow_size * 2, glow_size * 2), pygame.SRCALPHA)

            pygame.draw.circle(
                glow_surface,
                (255, 255, 255, alpha // 4),
                (glow_size, glow_size),
                glow_size
            )

            surface.blit(
                glow_surface,
                (particle["x"] - glow_size + offset_x, particle["y"] - glow_size + offset_y)
            )

        # ---------------------------------
        # 再画粒子本体
        # ---------------------------------
        particle_surface = pygame.Surface((size * 4, size * 4), pygame.SRCALPHA)
        pygame.draw.circle(
            particle_surface,
            (*particle["color"], alpha),
            (size * 2, size * 2),
            size
        )

        surface.blit(
            particle_surface,
            (particle["x"] - size * 2 + offset_x, particle["y"] - size * 2 + offset_y)
        )

# =====================================
# ========= 12. 冲击波系统 =========
# =====================================
shockwaves = []

def create_shockwave(x, y, color):
    """
    创建冲击波
    """
    shockwave = {
        "x": x,
        "y": y,
        "radius": 8,
        "max_radius": 50,
        "life": 20,
        "max_life": 20,
        "color": color[:],
        "width": 3
    }
    shockwaves.append(shockwave)

def update_shockwaves():
    """
    更新冲击波
    """
    for wave in shockwaves[:]:
        wave["radius"] += 2.5
        wave["life"] -= 1

        if wave["life"] <= 0 or wave["radius"] > wave["max_radius"]:
            shockwaves.remove(wave)

def draw_shockwaves(surface, offset_x=0, offset_y=0):
    """
    绘制冲击波
    """
    for wave in shockwaves:
        alpha = int(180 * (wave["life"] / wave["max_life"]))
        alpha = max(0, min(alpha, 255))

        radius = int(wave["radius"])
        size = radius * 2 + 10

        wave_surface = pygame.Surface((size, size), pygame.SRCALPHA)

        pygame.draw.circle(
            wave_surface,
            (*wave["color"], alpha),
            (size // 2, size // 2),
            radius,
            wave["width"]
        )

        surface.blit(
            wave_surface,
            (wave["x"] - size // 2 + offset_x, wave["y"] - size // 2 + offset_y)
        )

# =====================================
# ========= 13. 屏幕震动系统（新增）=========
# =====================================

shake_timer = 0          # 震动剩余时间（帧）
shake_intensity = 0      # 震动强度（像素）

def start_screen_shake(intensity, duration):
    """
    开始一次屏幕震动
    intensity: 抖动幅度
    duration : 持续帧数
    """
    global shake_timer, shake_intensity
    shake_timer = duration
    shake_intensity = intensity

def update_screen_shake():
    """
    更新屏幕震动，返回当前帧应该偏移多少
    """
    global shake_timer, shake_intensity

    if shake_timer > 0:
        shake_timer -= 1

        current_intensity = max(0, round(shake_intensity))

        offset_x = random.randint(-current_intensity, current_intensity)
        offset_y = random.randint(-current_intensity, current_intensity)

        # 让震动逐渐减弱
        shake_intensity = max(0, shake_intensity - 0.2)

        return offset_x, offset_y

    return 0, 0

# =====================================
# ========= 14. 主循环 =========
# =====================================
while True:

    # ========= 14.1 处理事件 =========
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    # ========= 14.2 更新逻辑 =========
    if not escaped:
        # 更新小球位置
        ball_x += speed_x
        ball_y += speed_y

        # 计算小球到圆心距离
        dx = ball_x - center_x
        dy = ball_y - center_y
        distance = math.sqrt(dx ** 2 + dy ** 2)

        # 计算角度
        angle = math.degrees(math.atan2(dy, dx))
        if angle < 0:
            angle += 360

        # 判断是否撞到圆边
        if distance >= circle_radius - ball_radius:

            # 在缺口范围内：逃出
            if gap_start <= angle <= gap_end:
                escaped = True
                escape_time = time.time()
            else:
                # 法向量
                nx = dx / distance
                ny = dy / distance

                # 点积
                dot = speed_x * nx + speed_y * ny

                # 反射
                speed_x = speed_x - 2 * dot * nx
                speed_y = speed_y - 2 * dot * ny

                # 防止小球卡住
                ball_x = center_x + nx * (circle_radius - ball_radius)
                ball_y = center_y + ny * (circle_radius - ball_radius)

                # 随机变色
                ball_color = [
                    random.randint(50, 255),
                    random.randint(50, 255),
                    random.randint(50, 255)
                ]

                # 生成粒子
                create_particles(ball_x, ball_y, ball_color, nx, ny)

                # 生成冲击波
                create_shockwave(ball_x, ball_y, ball_color)

                # ========= 第四版新增：屏幕震动 =========
                start_screen_shake(intensity=8, duration=8)

                # 加速
                speed_x *= 1.02
                speed_y *= 1.02

                bounce_count += 1

    # ========= 14.3 逃出后重置 =========
    if escaped:
        if time.time() - escape_time > 1:
            ball_x = center_x
            ball_y = center_y - 100

            speed_x = 4
            speed_y = 3

            ball_color = [255, 255, 255]

            bounce_count = 0
            escaped = False

            # 清空特效
            particles.clear()
            shockwaves.clear()

            # 清空震动
            shake_timer = 0
            shake_intensity = 0

    # ========= 14.4 更新特效 =========
    update_particles()
    update_shockwaves()

    # 更新屏幕震动，并得到本帧偏移量
    shake_x, shake_y = update_screen_shake()

    # =====================================
    # ========= 14.5 绘制画面 =========
    # =====================================

    screen.fill((0, 0, 0))
    screen.blit(fade_surface, (0, 0))

    # 画圆环（带缺口）
    for angle in range(0, 360, 2):
        if not (gap_start <= angle <= gap_end):
            rad = math.radians(angle)
            x = int(center_x + circle_radius * math.cos(rad)) + shake_x
            y = int(center_y + circle_radius * math.sin(rad)) + shake_y
            pygame.draw.circle(screen, (200, 200, 200), (x, y), 2)

    # 画冲击波
    draw_shockwaves(screen, shake_x, shake_y)

    # 画粒子（带拖尾）
    draw_particles(screen, shake_x, shake_y)

    # 画小球
    pygame.draw.circle(
        screen,
        ball_color,
        (int(ball_x) + shake_x, int(ball_y) + shake_y),
        ball_radius
    )

    # 画文字
    text = font.render(f"Bounce: {bounce_count}", True, (255, 255, 255))
    screen.blit(text, (20 + shake_x, 20 + shake_y))

    pygame.display.flip()
    clock.tick(60)