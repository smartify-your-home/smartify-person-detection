"""Real-image sanity check, with no customer footage and no production changes."""
from pathlib import Path
import hashlib
import tempfile
import time
import urllib.request
import cv2
import numpy as np
from nanodet_candidate import Candidate, prepare, decode, SIZE, STRIDES

MODEL_URL = "https://media.githubusercontent.com/media/opencv/opencv_zoo/48b10fa505aeb51fbd127fc60a5c660040e823b7/models/object_detection_nanodet/object_detection_nanodet_2022nov.onnx"
MODEL_SHA = "4b82da9944b88577175ee23a459dce2e26e6e4be573def65b1055dc2d9720186"
IMAGE_URL = "https://raw.githubusercontent.com/scikit-image/scikit-image/v0.25.2/skimage/data/astronaut.png"
IMAGE_BLOB = "834cda0012478c5edc8d43bade96d315dedeaab4"


def synthetic_output():
    outputs = []
    for s in STRIDES:
        n = (SIZE//s)**2
        cls = np.zeros((1,n,80), dtype=np.float32)
        reg = np.zeros((1,n,32), dtype=np.float32)
        outputs.extend([cls,reg])
    return outputs


def check_decoder():
    _, geo = prepare(np.zeros((240,640,3), dtype=np.uint8))
    out = synthetic_output()
    assert decode(out,geo) == []
    # Mid-image person candidate; neighboring non-person must never be returned.
    grid = SIZE//STRIDES[0]
    i = (grid//2)*grid+grid//2
    out[0][0,i,0] = .9
    out[0][0,i+1,2] = .99
    out[0][0,i+1,0] = .80  # a non-person winning class must be excluded
    result = decode(list(reversed(out)),geo)
    assert len(result)==1, result
    x1,y1,x2,y2,score = result[0]
    assert 0<=x1<x2<=640 and 0<=y1<y2<=240 and score>.89, result
    assert decode(out,geo,.95)==[]
    try:
        decode(out[:-1],geo)
    except ValueError:
        pass
    else:
        raise AssertionError("Missing model output accepted")


def fetch(url, limit):
    with urllib.request.urlopen(url,timeout=90) as r:
        raw = r.read(limit+1)
    assert len(raw)<=limit
    return raw


def main():
    check_decoder()
    raw = fetch(MODEL_URL,3800954)
    assert len(raw)==3800954 and hashlib.sha256(raw).hexdigest()==MODEL_SHA
    img = fetch(IMAGE_URL,2_000_000)
    assert hashlib.sha1(b"blob "+str(len(img)).encode()+b"\0"+img).hexdigest()==IMAGE_BLOB
    original = cv2.imdecode(np.frombuffer(img,np.uint8),cv2.IMREAD_COLOR)
    assert original is not None
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"candidate.onnx"
        path.write_bytes(raw)
        model=Candidate(path)
        # One public-domain real photo and controlled variants. No accuracy claims.
        cases={
            "original":original,
            "darkened":(original.astype(np.float32)*.45).astype(np.uint8),
            "smaller_in_landscape":np.pad(cv2.resize(original,(256,256)),((52,52),(192,192),(0,0)),constant_values=20),
            "two_copies":np.concatenate([original,original],axis=1),
            "empty":np.zeros((360,640,3),np.uint8),
        }
        for name,frame in cases.items():
            start=time.perf_counter()
            result=model.detect_persons(frame,.45)
            ms=(time.perf_counter()-start)*1000
            h,w=frame.shape[:2]
            assert all(0<=a<c<=w and 0<=b<d<=h and .45<=s<=1 for a,b,c,d,s in result),result
            assert result==sorted(result,key=lambda x:x[4],reverse=True)
            print(f"{name}: detections={len(result)}; scores={[round(r[4],3) for r in result]}; total_ms={ms:.1f}",flush=True)
            if name=="original":
                assert result,"No person on known positive sample"
            if name=="empty":
                assert not result,"False positive on blank image"
        print("Decoder and real-photo sanity check passed; no target-camera accuracy guarantee")

if __name__=="__main__":
    main()
