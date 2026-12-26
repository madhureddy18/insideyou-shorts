"""Real elevation (AWS Terrain Tiles / SRTM) around Khardung La, 34.28 N 77.60 E → dem.npz (metres, local XY)"""
import math, os, urllib.request, io, numpy as np
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cache', 'dem')
def load(lat=34.2787, lon=77.6047, z=12, r=3):
    os.makedirs(D, exist_ok=True); n = 2 ** z; fx = (lon + 180) / 360 * n; fy = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n; X, Y = int(fx), int(fy); S = 2 * r + 1; H = np.zeros((S * 256, S * 256), np.float32)
    for j in range(S):
        for i in range(S):
            p = f'{D}/{z}_{X - r + i}_{Y - r + j}.png'
            if not os.path.exists(p): open(p, 'wb').write(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{X - r + i}/{Y - r + j}.png', timeout=60).read())
            a = np.asarray(Image.open(p).convert('RGB')).astype(np.float32); H[j * 256:j * 256 + 256, i * 256:i * 256 + 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    px = 156543.03 * math.cos(math.radians(lat)) / n; cx, cy = (fx - (X - r)) * 256, (fy - (Y - r)) * 256
    return H, px, cx, cy
if __name__ == '__main__':
    H, px, cx, cy = load(); print(H.shape, px, H.min(), H.max(), H[int(cy), int(cx)])
