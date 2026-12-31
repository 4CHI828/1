import torch;torch.set_num_threads(2)
from ultralytics import YOLO
YOLO('input/yolov8s_playing_cards.pt').train(data='d.yaml',epochs=2,imgsz=640,batch=8,device='cpu',workers=1,optimizer='AdamW',lr0=3e-4,lrf=.05,warmup_epochs=.05,mosaic=0,fliplr=0,flipud=0,degrees=0,scale=.3,translate=.1,hsv_h=.01,hsv_s=.4,hsv_v=.3,erasing=0,project='./runs',name='a',exist_ok=True,plots=False,save_period=1,amp=False)
