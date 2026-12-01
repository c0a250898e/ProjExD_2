import os
import random
import sys
import time
import pygame as pg


WIDTH, HEIGHT = 1100, 650
os.chdir(os.path.dirname(os.path.abspath(__file__)))

DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, 5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (5, 0),
}


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    
    yoko, tate = True, True
    if obj_rct.left < 0 or obj_rct.right > WIDTH:  # 横方向判定
        yoko = False
    if obj_rct.top < 0 or obj_rct.bottom > HEIGHT:  # 縦方向判定
        tate = False
    return yoko, tate


def gameover(screen: pg.Surface) -> None:
    
    # 1. 黒い矩形を描画するための空のSurfaceを作り、黒い矩形を描画する
    blackout = pg.Surface((WIDTH, HEIGHT))
    pg.draw.rect(blackout, (0, 0, 0), (0, 0, WIDTH, HEIGHT))

    # 2. 1のSurfaceの透明度を設定する
    blackout.set_alpha(200)

    # 3. 白文字でGame Overと書かれたフォントSurfaceを作り、1のSurfaceにblitする
    fonto = pg.font.Font(None, 80)
    txt = fonto.render("Game Over", True, (255, 255, 255))
    txt_rct = txt.get_rect(center=(WIDTH // 2, HEIGHT // 2))
    blackout.blit(txt, txt_rct)

    # 4. こうかとん画像をロードし、こうかとんSurfaceを作り、1のSurfaceにblitする
    kk_cry_img = pg.transform.rotozoom(pg.image.load("fig/8.png"), 0, 0.9)
    kk_left_rct = kk_cry_img.get_rect(center=(WIDTH // 2 - 200, HEIGHT // 2))
    kk_right_rct = kk_cry_img.get_rect(center=(WIDTH // 2 + 200, HEIGHT // 2))
    blackout.blit(kk_cry_img, kk_left_rct)
    blackout.blit(kk_cry_img, kk_right_rct)

    # 5. 1のSurfaceをscreen Surfaceにblitする
    screen.blit(blackout, (0, 0))

    # 6. pg.display.update()したら、time.sleep(5)する
    pg.display.update()
    time.sleep(5)


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    
    bb_imgs = []
    for r in range(1, 11):
        bb_img = pg.Surface((20 * r, 20 * r))
        pg.draw.circle(bb_img, (255, 0, 0), (10 * r, 10 * r), 10 * r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)
    bb_accs = [a for a in range(1, 11)]
    return bb_imgs, bb_accs


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    
    kk_base = pg.image.load("fig/3.png")
    kk_flip = pg.transform.flip(kk_base, True, False)  # 右向き用に左右反転
    return {
        (0, 0): pg.transform.rotozoom(kk_base, 0, 0.9),     # 静止（左向き）
        (-5, 0): pg.transform.rotozoom(kk_base, 0, 0.9),    # 左
        (-5, -5): pg.transform.rotozoom(kk_base, -45, 0.9), # 左上
        (-5, 5): pg.transform.rotozoom(kk_base, 45, 0.9),   # 左下
        (0, -5): pg.transform.rotozoom(kk_flip, 90, 0.9),   # 上
        (5, -5): pg.transform.rotozoom(kk_flip, 45, 0.9),   # 右上
        (5, 0): pg.transform.rotozoom(kk_flip, 0, 0.9),     # 右
        (5, 5): pg.transform.rotozoom(kk_flip, -45, 0.9),   # 右下
        (0, 5): pg.transform.rotozoom(kk_flip, -90, 0.9),   # 下
    }


def main() -> None:
    
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")

    # こうかとん画像辞書の取得と初期設定
    kk_imgs = get_kk_imgs()
    kk_img = kk_imgs[(0, 0)]
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200

    # 爆弾リスト・加速度リストの取得と初期設定
    bb_imgs, bb_accs = init_bb_imgs()
    bb_img = bb_imgs[0]
    bb_rct = bb_img.get_rect()
    bb_rct.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)

    # 爆弾の基本速度
    vx, vy = 5, 5

    clock = pg.time.Clock()
    tmr = 0

    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return

        screen.blit(bg_img, [0, 0])

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]

        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]

        old_rct = kk_rct.copy()
        kk_rct.move_ip(sum_mv)

        if kk_rct.colliderect(bb_rct):  # こうかとんと爆弾が衝突したら
            gameover(screen)
            return

        if check_bound(kk_rct) != (True, True):
            kk_rct = old_rct

        # 移動方向に応じてこうかとん画像を切り替える
        kk_img = kk_imgs[tuple(sum_mv)]

        # 経過時間に応じて爆弾の拡大・加速を行う
        idx = min(tmr // 500, 9)
        bb_img = bb_imgs[idx]
        bb_rct.width = bb_img.get_rect().width
        bb_rct.height = bb_img.get_rect().height
        avx = vx * bb_accs[idx]
        avy = vy * bb_accs[idx]

        # 爆弾の移動と表示
        bb_rct.move_ip(avx, avy)
        yoko, tate = check_bound(bb_rct)
        if not yoko:
            vx *= -1
        if not tate:
            vy *= -1

        screen.blit(bb_img, bb_rct)
        screen.blit(kk_img, kk_rct)
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()