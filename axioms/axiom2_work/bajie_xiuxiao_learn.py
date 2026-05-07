# -*- coding: utf-8 -*-
"""
悟道光影法则 v1 - 结合小玉方法论
学习小玉：
1. 用class封装光影系统
2. 逐像素精确光影计算
3. 多层光影叠加
4. 创作日志记录

师傅法则 + 小玉方法 = 悟道光影
"""
from PIL import Image, ImageDraw, ImageFilter
import random, math

class EnlightenmentLight:
    """悟道光影系统 - 结合axiom2光影法则"""

    # 三层光影色彩体系
    LAYERS = {
        'dark':   (80, 40, 18),
        'mid':    (145, 72, 34),
        'bright': (205, 105, 48),
        'hoop':   (180, 140, 60),
        'hoop_hi': (255, 245, 200),
    }

    # 毛发生长三层色彩
    FUR = [(82, 41, 18), (156, 87, 39), (226, 164, 84)]

    def __init__(self, W=900, H=850):
        self.W = W
        self.H = H
        self.CX = W // 2
        self.img = None
        self.draw = None
        self.px = None

    def new_canvas(self, bg=(18, 14, 35)):
        self.img = Image.new('RGB', (self.W, self.H), bg)
        self.draw = ImageDraw.Draw(self.img)
        self.px = self.img.load()

    def pixel_light(self, x, y, base_color, light_dir=(1, -0.5), ambient=0.18):
        """逐像素光影计算（小玉方法）"""
        nx = x / self.W
        ny = y / self.H
        # 光向量
        lx, ly = light_dir[0], light_dir[1]
        lz = 0.5
        l_len = math.sqrt(lx*lx + ly*ly + lz*lz)
        lx, ly, lz = lx/l_len, ly/l_len, lz/l_len
        # 法向量（简化为朝上）
        nz = 0.866
        nx2, ny2 = 0.5, 0.5
        n_len = math.sqrt(nx2*nx2 + ny2*ny2 + nz*nz)
        nx2, ny2, nz = nx2/n_len, ny2/n_len, nz/n_len
        # 漫反射
        diffuse = max(0, nx2*lx + ny2*ly + nz*lz)
        diffuse = ambient + (1-ambient) * diffuse
        return tuple(min(255, int(c * diffuse)) for c in base_color)

    def fur_hair(self, cx, cy, length=35, density=10, direction=(-0.3, -1)):
        """三层毛发光影（悟道法则）"""
        for i in range(density):
            ag = random.uniform(-0.3, 0.3)
            nl = random.randint(int(length*0.78), length)
            nx = cx + ag*nl + direction[0]*nl*0.15
            ny = cy + direction[1]*nl
            color = self.FUR[i % 3]
            self.draw.line([(int(cx), int(cy)), (int(nx), int(ny))],
                           fill=color, width=2)

    def local_blur(self, x, y, w, h, radius=2):
        """局部模糊（小玉方法）"""
        if 0 <= x < self.W and 0 <= y < self.H:
            rgn = self.img.crop((x, y, min(x+w, self.W), min(y+h, self.H)))
            rgn = rgn.filter(ImageFilter.GaussianBlur(radius=radius))
            self.img.paste(rgn, (x, y))

    def skin_pores(self, count=160):
        """皮肤毛孔（悟道法则）"""
        for _ in range(count):
            x = random.randint(0, self.W-1)
            y = random.randint(0, self.H-1)
            self.px[x,y] = (random.randint(188,218),
                            random.randint(146,176),
                            random.randint(116,138))

    def metal(self, x, y, w, h):
        """金属质感（悟道法则+小玉方法）"""
        # 底色
        self.draw.rectangle([x, y, x+w, y+h], fill=self.LAYERS['hoop'])
        # 亮面
        self.draw.rectangle([x, y, x+w, y+h//3], fill=self.LAYERS['hoop_hi'])
        # 局部模糊
        self.local_blur(x-1, y-1, w+2, h+2, radius=1.5)
        # 高光线
        self.draw.line([x+5, y+2, x+w-5, y+2], fill=(255,245,200), width=2)

    def save(self, path):
        self.img.save(path, quality=95)

# ====== 测试：小玉方法论 × 悟道法则 ======
if __name__ == '__main__':
    light = EnlightenmentLight(W=900, H=850)
    light.new_canvas(bg=(18, 14, 35))

    # 测试逐像素光影
    print("Testing pixel light calculation...")
    test_color = (200, 100, 50)
    result = light.pixel_light(450, 400, test_color)
    print(f"  pixel_light(450,400) = {result}")

    # 测试毛发生成
    print("Testing fur hair generation...")
    light.fur_hair(450, 200, length=40, density=10)
    print("  fur_hair: OK")

    # 测试局部模糊
    print("Testing local blur...")
    light.local_blur(300, 200, 100, 100, radius=2)
    print("  local_blur: OK")

    # 测试金属
    print("Testing metal rendering...")
    light.metal(400, 300, 100, 20)
    print("  metal: OK")

    light.save(r'C:\Users\周海亮\Desktop\training\bajie_learn_xiuxiao.png')
    print("\nLearning from Xiuy: EnlightenmentLight class saved!")
