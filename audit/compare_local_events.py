"""Offline comparison against the user's existing YOLO11 ONNX and actual app logic.
Never imports or starts the production app. No network, MQTT, HA or image upload.
Only the detector, yellow and analyze functions are loaded from the local checkout.
"""
import argparse
import ast
import contextlib
import hashlib
import io
import json
from pathlib import Path
import threading
import time

import cv2
import numpy as np
import onnxruntime as ort

from compare_person_models import local_cases, match, model_file, MODELS
import nanodet_candidate as nano
import yolox_candidate as yx


def load_app_function(name, namespace):
    app = (Path(__file__).resolve().parent / "baseline_yolo11.py" if name == "detect_persons" else Path(__file__).resolve().parents[1] / "smartify_person_detection/app.py")
    tree = ast.parse(app.read_text(encoding="utf-8"))
    fn = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name)
    exec(compile(ast.Module(body=[fn], type_ignores=[]), str(app), "exec"), namespace)
    return namespace[name]


class ExistingYOLO:
    def __init__(self, path):
        opt = ort.SessionOptions()
        opt.intra_op_num_threads = 2
        opt.inter_op_num_threads = 1
        session = ort.InferenceSession(str(path), sess_options=opt, providers=["CPUExecutionProvider"])
        self.detect = load_app_function("detect_persons", {
            "np": np, "cv2": cv2, "session": session, "_input_name": session.get_inputs()[0].name,
            "YOLO_IMGSZ": 640, "YOLO_IOU": .7,
        })

    def detect_persons(self, img, conf_min, iou=.7):
        return self.detect(img, conf_min)


def event_detector(model, confidence, yellow_threshold, roi, nms):
    ns = {"cv2": cv2, "np": np, "person_roi_lock": threading.Lock(),
          "person_roi": dict(zip(("cx","cy","w","h"), roi)),
          "TH": yellow_threshold, "CONF": confidence, "CONF_SCAN": min(confidence,.25),
          "STRONG_YELLOW_FACTOR": 1.5,
          "detect_persons": lambda img, threshold: model.detect_persons(img, threshold, nms)}
    load_app_function("yellow", ns)
    return load_app_function("analyze", ns)


def run(args):
    # Fail before any possible candidate download. Existing model remains local.
    for entry in MODELS[:2]:
        if not (args.models_dir / entry[1]).is_file():
            raise ValueError("Both verified candidate model files must already exist locally")
    if not args.baseline_model.is_file():
        raise ValueError("Existing YOLO11 ONNX file required")
    if not (0 < args.confidence <= 1 and 0 < args.yellow_threshold <= 1):
        raise ValueError("Invalid confidence/yellow threshold")
    cx,cy,w,h=args.roi
    if not (0 < w <= 1 and 0 < h <= 1 and 0 <= cx-w/2 < cx+w/2 <= 1 and 0 <= cy-h/2 < cy+h/2 <= 1):
        raise ValueError("Invalid normalized ROI")
    # local_cases validates path containment, readability and ground-truth boxes.
    cases = local_cases(args.manifest)
    entries = json.loads(args.manifest.read_text())
    for item in entries:
        for key in ("person_in_roi","yellow_in_roi"):
            if key in item and type(item[key]) is not bool:
                raise ValueError("Optional event labels must be boolean")
        if item.get("yellow_in_roi") is True and item.get("person_in_roi") is False:
            raise ValueError("Yellow detection requires a person")
    print("Existing YOLO11 SHA256:", hashlib.sha256(args.baseline_model.read_bytes()).hexdigest())
    # model_file verifies each exact pinned artifact; files already required above.
    specs = [("YOLO11", ExistingYOLO, args.baseline_model,.7),
             ("NanoDet", nano.Candidate, model_file(args.models_dir,MODELS[1]),.6),
             ("YOLOX", yx.Candidate, model_file(args.models_dir,MODELS[0]),.5)]
    for name, cls, path, nms in specs:
        model = cls(path)
        analyze = event_detector(model,args.confidence,args.yellow_threshold,args.roi,nms)
        counts=[0,0,0]
        events={key:[0,0,0,0] for key in ("person_in_roi","yellow_in_roi")}
        lat=[]
        for i, ((_,frame,truth), item) in enumerate(zip(cases,entries)):
            start=time.perf_counter()
            boxes=model.detect_persons(frame,args.confidence,nms)
            lat.append((time.perf_counter()-start)*1000)
            counts=[a+b for a,b in zip(counts,match(boxes,truth))]
            # Silence production diagnostic prints; emit no names, images or paths.
            with contextlib.redirect_stdout(io.StringIO()):
                yellow,person,_=analyze(args.manifest.resolve().parent/item["image"])
            for key,actual in (("person_in_roi",person),("yellow_in_roi",yellow)):
                if key not in item:
                    continue
                expected=item[key]
                idx=0 if expected and actual else 1 if actual else 2 if expected else 3
                events[key][idx]+=1
            print(f"{name} frame {i+1}: boxes={len(boxes)}, person={person}, yellow={yellow}")
        tp,fp,fn=counts
        print(f"{name}: boxes TP={tp} FP={fp} FN={fn} precision={tp/max(1,tp+fp):.3f} recall={tp/max(1,tp+fn):.3f}; median={np.median(lat):.1f}ms p95={np.percentile(lat,95):.1f}ms")
        for key,(tp,fp,fn,tn) in events.items():
            print(f"{name}: {key} TP={tp} FP={fp} FN={fn} TN={tn} (no labels if all zero)")
    print("Evaluation only; no automatic model selection or production changes.")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--models-dir",type=Path,required=True)
    parser.add_argument("--baseline-model",type=Path,required=True)
    parser.add_argument("--manifest",type=Path,required=True)
    parser.add_argument("--confidence",type=float,default=.45)
    parser.add_argument("--yellow-threshold",type=float,default=.18)
    parser.add_argument("--roi",type=float,nargs=4,default=[.5,.5,1.,1.],metavar=("CX","CY","W","H"))
    run(parser.parse_args())
