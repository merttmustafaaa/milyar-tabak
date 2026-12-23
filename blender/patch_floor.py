# Dağın altında kalan (siyah pişen) zemini, 4 pencere aralığı öteden kopyayla doldurur
import os, numpy as np
from PIL import Image, ImageFilter
f = os.path.join(os.path.dirname(__file__), '..', 'game', 'v0', 'floor.jpg'); a = np.asarray(Image.open(f)).astype('f'); H, W = a.shape[:2]
y, x = np.mgrid[0:H, 0:W]; X = (x + .5) / W * 26.2 - 13.1; Y = 62 - (y + .5) / H * 69
m = Image.fromarray(((np.hypot(X, Y - 48) < 12.45) * 255).astype('u1')).filter(ImageFilter.GaussianBlur(5)); m = np.asarray(m).astype('f')[..., None] / 255
s = np.roll(a, -round(27.6 / 69 * H), 0); Image.fromarray(np.clip(a * (1 - m) + s * m, 0, 255).astype('u1')).save(f, quality=88, subsampling=0); print('yama tamam')
