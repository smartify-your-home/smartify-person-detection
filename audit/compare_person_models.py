"""Offline-capable candidate comparison; downloads only pinned public test data in CI.
Reference parity is a sanity check, not a production accuracy approval.
"""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import time
import urllib.request
import cv2
import numpy as np
import nanodet_candidate as nano
import yolox_candidate as yx
from reference_nanodet import NanoDet
from reference_yolox import YoloX
from check_candidate_models import MODELS, REVISION

FIXTURES={
    "astronaut":("834cda0012478c5edc8d43bade96d315dedeaab4",1),
    "camera":("cdb3405d0086639638a13a2c72bfb646060180e2",1),
    "brick":("79941ecd6605663c653e03c85b4ca7e59b3c4412",0),
}
# Camera: CC0 by Lav Varshney; brick: CC0 texture; astronaut: NASA public domain.
# Source: scikit-image v0.25.2 skimage/data/_fetchers.py.

def fetch(url,limit):
    with urllib.request.urlopen(url,timeout=90) as response:
        data=response.read(limit+1)
    if len(data)>limit:
        raise ValueError("Download exceeds expected size")
    return data

def model_file(folder,entry):
    directory,name,sha,size=entry
    path=folder/name
    if not path.exists():
        data=fetch(f"https://media.githubusercontent.com/media/opencv/opencv_zoo/{REVISION}/models/{directory}/{name}",size)
        if len(data)!=size or hashlib.sha256(data).hexdigest()!=sha:
            raise ValueError("Model hash mismatch")
        path.write_bytes(data)
    if path.stat().st_size!=size or hashlib.sha256(path.read_bytes()).hexdigest()!=sha:
        raise ValueError("Local model hash mismatch")
    return path

def fixture_data():
    cases=[]
    for name,(sha,count) in FIXTURES.items():
        data=fetch(f"https://raw.githubusercontent.com/scikit-image/scikit-image/v0.25.2/skimage/data/{name}.png",2_000_000)
        assert hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()==sha
        frame=cv2.imdecode(np.frombuffer(data,np.uint8),cv2.IMREAD_COLOR)
        assert frame is not None
        cases.append((name,frame,count))
        if count:
            cases.append((name+"_dark",(frame.astype(np.float32)*.45).astype(np.uint8),count))
            cases.append((name+"_small",np.pad(cv2.resize(frame,(256,256)),((52,52),(192,192),(0,0)),constant_values=20),count))
            cases.append((name+"_two",np.concatenate([frame,frame],axis=1),2))
    cases.append(("empty",np.zeros((360,640,3),np.uint8),0))
    return cases

def iou(a,b):
    inter=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
    union=(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-inter
    return inter/union if union>0 else 0

def match(pred,truth,minimum=.5):
    # Score-ordered one-to-one assignment, prevents counting duplicate boxes as true positives.
    remaining=set(range(len(truth)))
    tp=0
    for box in sorted(pred,key=lambda x:x[4],reverse=True):
        if not remaining:
            break
        j=max(remaining,key=lambda i:iou(box,truth[i]))
        if iou(box,truth[j])>=minimum:
            remaining.remove(j)
            tp+=1
    return tp,len(pred)-tp,len(truth)-tp

def reference_boxes(kind,model,frame):
    if kind=="NanoDet":
        blob,geo=nano.prepare(frame)
        # Feed the exact candidate tensor to the original OpenCV postprocessor.
        model.net.setInput(blob)
        arr=model.post_process(model.net.forward(model.net.getUnconnectedOutLayersNames()))
        h,w,t,l,nh,nw=geo
        return [(max(0,(a-l)*w/nw),max(0,(b-t)*h/nh),min(w,(c-l)*w/nw),min(h,(d-t)*h/nh),float(s))
                for a,b,c,d,s,cls in arr if int(cls)==0]
    blob,geo=yx.prepare(frame)
    model.net.setInput(blob)
    arr=model.postprocess(model.net.forward(model.net.getUnconnectedOutLayersNames())[0])
    h,w,r=geo
    return [(max(0,a/r),max(0,b/r),min(w,(a+bw)/r),min(h,(b+bh)/r),float(s))
            for a,b,bw,bh,s,cls in arr if int(cls)==0]

def local_cases(manifest):
    root=manifest.resolve().parent
    data=json.loads(manifest.read_text())
    if not isinstance(data,list) or not data:
        raise ValueError("Manifest must be a nonempty list")
    result=[]
    for item in data:
        path=(root/item["image"]).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError("Image must be inside local dataset folder")
        frame=cv2.imread(str(path))
        if frame is None:
            raise ValueError("Unreadable local image")
        h,w=frame.shape[:2]
        boxes=item["boxes"]
        if any(len(b)!=4 or not (0<=b[0]<b[2]<=w and 0<=b[1]<b[3]<=h) for b in boxes):
            raise ValueError("Invalid annotated box")
        result.append((item["image"],frame,boxes))
    return result

def run(folder,manifest=None):
    cases=local_cases(manifest) if manifest else fixture_data()
    specs=[("NanoDet",nano.Candidate,NanoDet,MODELS[1],.35,.6),("YOLOX",yx.Candidate,YoloX,MODELS[0],.5,.5)]
    for name,cls,reference,entry,threshold,nms in specs:
        path=model_file(folder,entry)
        m=cls(path)
        # Reference comparison used only for the public-image sanity run.
        ref=reference(str(path),threshold,nms) if not manifest else None
        elapsed=[]; total=[0,0,0]; exact=0; parity=0
        for label,frame,expected in cases:
            start=time.perf_counter()
            boxes=m.detect_persons(frame,threshold,nms)
            ms=(time.perf_counter()-start)*1000
            elapsed.append(ms)
            h,w=frame.shape[:2]
            assert all(0<=a<c<=w and 0<=b<d<=h and threshold<=s<=1 for a,b,c,d,s in boxes)
            if manifest:
                scores=match(boxes,expected)
                total=[a+b for a,b in zip(total,scores)]
                print(name,label,"TP/FP/FN",scores)
            else:
                reference_result=reference_boxes(name,ref,frame)
                same=len(boxes)==len(reference_result) and match(boxes,reference_result,.9)[0]==len(boxes)
                parity+=same
                exact+=len(boxes)==expected
                print(f"{name} {label}: expected={expected}; candidate={len(boxes)}; upstream={len(reference_result)}; parity={same}; scores={[round(b[4],3) for b in boxes]}; ms={ms:.1f}",flush=True)
        if manifest:
            tp,fp,fn=total
            print(f"{name}: TP={tp} FP={fp} FN={fn} precision={tp/max(1,tp+fp):.3f} recall={tp/max(1,tp+fn):.3f}")
        else:
            print(f"{name}: exact counts {exact}/{len(cases)}, upstream parity {parity}/{len(cases)}")
        print(f"{name}: median total {np.median(elapsed):.1f} ms; p95 {np.percentile(elapsed,95):.1f} ms")
    print("No model is approved for production by this comparison.")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--models-dir",type=Path)
    parser.add_argument("--manifest",type=Path)
    args=parser.parse_args()
    if args.manifest and not args.models_dir:
        parser.error("Local datasets require a local directory with the two verified model files")
    if args.models_dir:
        # Never download models when processing user images.
        if args.manifest and any(not (args.models_dir/m[1]).is_file() for m in MODELS[:2]):
            parser.error("Both model files must already exist for offline evaluation")
        run(args.models_dir,args.manifest)
    else:
        with tempfile.TemporaryDirectory() as temp:
            run(Path(temp))
