from ultralytics import YOLO
import onnx,numpy as np,cv2,onnxruntime as ort
from onnx import numpy_helper as nh,helper as h,TensorProto as T
p=YOLO('runs/a/weights/best.pt').export(format='onnx',dynamic=True,simplify=True,opset=17,imgsz=640)
m=onnx.load(p);g=m.graph;ini=[];cs=[]
for t in g.initializer:   # 權重存半精度，載入時轉回，檔案減半
    a=nh.to_array(t)
    if a.dtype==np.float32 and a.size>64:
        q=nh.from_array(a.astype(np.float16),t.name+'_h');ini.append(q);cs.append(h.make_node('Cast',[t.name+'_h'],[t.name],to=T.FLOAT))
    else:ini.append(t)
n=list(g.node);del g.initializer[:];g.initializer.extend(ini);del g.node[:];g.node.extend(cs+n);onnx.checker.check_model(m);onnx.save(m,'cards.onnx')
import os;print(os.path.getsize('cards.onnx')/1e6)
im=cv2.imread('input/test.jpg');x=cv2.resize(im,(640,288))[...,::-1].transpose(2,0,1)[None].astype(np.float32)/255
A=[ort.InferenceSession(f).run(None,{'images':x})[0] for f in(p,'cards.onnx')];print(A[0].shape,abs(A[0]-A[1]).max())
