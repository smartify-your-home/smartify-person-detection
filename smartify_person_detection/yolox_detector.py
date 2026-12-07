"""YOLOX-S person detector for the isolated Smartify test release.
Adapted from Apache-2.0 OpenCV Zoo reference at 48b10fa505aeb51fbd127fc60a5c660040e823b7.
https://github.com/opencv/opencv_zoo/blob/48b10fa505aeb51fbd127fc60a5c660040e823b7/models/object_detection_yolox/yolox.py
See licenses/YOLOX-OpenCV-Zoo-Apache-2.0.txt. Modified for Smartify: ONNX Runtime, person-only decoding, sorted/clipped coordinates.
"""
import cv2
import numpy as np
import onnxruntime as ort

SIZE = 640
STRIDES = (8,16,32)

def prepare(image):
    h,w=image.shape[:2]
    if min(h,w)<=0:
        raise ValueError("Empty frame")
    ratio=min(SIZE/h,SIZE/w)
    nh,nw=max(1,int(h*ratio)),max(1,int(w*ratio))
    canvas=np.full((SIZE,SIZE,3),114,dtype=np.float32)
    rgb=cv2.cvtColor(image,cv2.COLOR_BGR2RGB)
    canvas[:nh,:nw]=cv2.resize(rgb,(nw,nh),interpolation=cv2.INTER_LINEAR)
    return np.ascontiguousarray(canvas.transpose(2,0,1)[None]),(h,w,ratio)

def decode(output,geo,threshold=.5,iou=.5):
    h,w,ratio=geo
    arr=np.asarray(output)
    if arr.shape!=(1,8400,85) or not np.isfinite(arr).all():
        raise ValueError(f"Unexpected YOLOX output {arr.shape}")
    det=arr[0]
    scores=det[:,4:5]*det[:,5:]
    if np.any((scores<0)|(scores>1)):
        raise ValueError("Unexpected YOLOX score range")
    best=scores.max(axis=1)
    ids=np.flatnonzero((scores.argmax(axis=1)==0)&(best>threshold))
    if not len(ids):
        return []
    grids=[]; steps=[]
    for stride in STRIDES:
        y,x=np.indices((SIZE//stride,SIZE//stride))
        grids.append(np.stack([x,y],axis=-1).reshape(-1,2))
        steps.append(np.full((x.size,1),stride))
    grid=np.concatenate(grids)[ids]
    stride=np.concatenate(steps)[ids]
    center=(det[ids,:2]+grid)*stride
    wh=np.exp(det[ids,2:4])*stride
    if not np.isfinite(wh).all():
        raise ValueError("Invalid YOLOX box")
    raw=np.column_stack(((center-wh/2)/ratio,wh/ratio))
    selected=np.array(cv2.dnn.NMSBoxes(raw.tolist(),best[ids].tolist(),float(threshold),float(iou))).reshape(-1)
    result=[]
    for j in selected:
        x,y,bw,bh=raw[j]
        box=(max(0,min(w,int(x))),max(0,min(h,int(y))),max(0,min(w,int(x+bw))),max(0,min(h,int(y+bh))),float(best[ids[j]]))
        if box[2]>box[0] and box[3]>box[1]:
            result.append(box)
    return sorted(result,key=lambda box:box[4],reverse=True)

class Candidate:
    def __init__(self,path):
        opt=ort.SessionOptions()
        opt.intra_op_num_threads=2
        opt.inter_op_num_threads=1
        self.session=ort.InferenceSession(str(path),sess_options=opt,providers=["CPUExecutionProvider"])
        self.name=self.session.get_inputs()[0].name
    def detect_persons(self,img,conf_min,iou=.5):
        if min(img.shape[:2])<=0:
            return []
        blob,geo=prepare(img)
        return decode(self.session.run(None,{self.name:blob})[0],geo,conf_min,iou)
