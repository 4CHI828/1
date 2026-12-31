# 從使用者給的三張圖切出牌面
import base64,cv2,numpy as np,os
from playwright.sync_api import sync_playwright as P
os.makedirs('svg',exist_ok=True);os.makedirs('jpg',exist_ok=True)
R=['A','2','3','4','5','6','7','8','9','10','J','Q','K']
with P() as p:
    g=p.chromium.launch().new_context(java_script_enabled=False,offline=True,viewport={'width':5200,'height':2904}).new_page()
    g.set_content('<body style="margin:0"><img style="width:5200px" src="data:image/svg+xml;base64,'+base64.b64encode(open('input/deck.svg','rb').read()).decode()+'">');g.wait_for_timeout(3000);g.screenshot(path='big.png')
I=cv2.imread('big.png');w=5200/13;h=w*1.45
import sys
H=580*5200/5200
rowh=179*5200/1600
for r,s in enumerate('CDHS'):
    for c,n in enumerate(R):
        x0=int(c*w)+4;y0=int(r*rowh)+4;cv2.imwrite(f'svg/{n}{s}.png',cv2.resize(I[y0:int(y0+rowh)-8,x0:int(x0+w)-8],(400,580)))
J=cv2.imread('input/deck.jpg');print(J.shape)
