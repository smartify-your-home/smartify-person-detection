"""Audit-only NanoDet person adapter; not connected to the production app.

Adapted from OpenCV Zoo NanoDet (Apache-2.0), pinned 48b10fa505aeb51fbd127fc60a5c660040e823b7:
https://github.com/opencv/opencv_zoo/blob/48b10fa505aeb51fbd127fc60a5c660040e823b7/models/object_detection_nanodet/nanodet.py
Original NanoDet: Copyright 2020-2021 RangiLyu. Changes: ONNX Runtime, person-only
filtering, output-shape mapping and original-frame box coordinates.
See audit/licenses/object_detection_nanodet-Apache-2.0.txt.
"""
import cv2
import numpy as np
import onnxruntime as ort

SIZE = 416
STRIDES = (8, 16, 32)
MEAN = np.array([103.53, 116.28, 123.675], dtype=np.float32)
STD = np.array([57.375, 57.12, 58.395], dtype=np.float32)


def prepare(image):
    h, w = image.shape[:2]
    if min(h, w) <= 0:
        raise ValueError("Empty frame")
    ratio = min(SIZE / w, SIZE / h)
    nw, nh = max(1, int(w * ratio)), max(1, int(h * ratio))
    left, top = (SIZE - nw) // 2, (SIZE - nh) // 2
    canvas = np.zeros((SIZE, SIZE, 3), dtype=np.uint8)
    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    canvas[top:top+nh, left:left+nw] = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_AREA)
    blob = ((canvas.astype(np.float32) - MEAN) / STD).transpose(2, 0, 1)[None]
    return np.ascontiguousarray(blob), (h, w, top, left, nh, nw)


def decode(outputs, geometry, threshold=0.45, iou=0.6):
    h, w, top, left, nh, nw = geometry
    by_shape = {}
    for value in outputs:
        if value.ndim != 3 or value.shape[0] != 1 or value.shape[-1] not in (32, 80):
            raise ValueError(f"Unexpected NanoDet output {value.shape}")
        key = tuple(value.shape[1:])
        if key in by_shape:
            raise ValueError("Duplicate output")
        by_shape[key] = value[0]
    expected = {(SIZE // s)**2 for s in STRIDES}
    if set(by_shape) != {(n, c) for n in expected for c in (32, 80)}:
        raise ValueError("Unexpected NanoDet feature pyramid")
    boxes, scores = [], []
    for stride in STRIDES:
        grid = SIZE // stride
        count = grid * grid
        all_cls = by_shape[count, 80]
        if not np.isfinite(all_cls).all() or np.any((all_cls < 0) | (all_cls > 1)):
            raise ValueError("Expected probability scores")
        best = all_cls.max(axis=1)
        classes = all_cls.argmax(axis=1)
        keep = np.argsort(best)[::-1][:1000]
        keep = keep[(classes[keep] == 0) & (best[keep] > threshold)]
        cls = best
        if not len(keep):
            continue
        logits = by_shape[count, 32][keep].reshape(-1, 4, 8)
        if not np.isfinite(logits).all():
            raise ValueError("Invalid box logits")
        prob = np.exp(logits - logits.max(axis=-1, keepdims=True))
        dist = (prob / prob.sum(axis=-1, keepdims=True)) @ np.arange(8)
        dist *= stride
        cx = (keep % grid) * stride + (stride - 1) / 2
        cy = (keep // grid) * stride + (stride - 1) / 2
        x1 = np.clip((cx-dist[:,0]-left) * w/nw, 0, w)
        y1 = np.clip((cy-dist[:,1]-top) * h/nh, 0, h)
        x2 = np.clip((cx+dist[:,2]-left) * w/nw, 0, w)
        y2 = np.clip((cy+dist[:,3]-top) * h/nh, 0, h)
        for a,b,c,d,score in zip(x1,y1,x2,y2,cls[keep]):
            if c-a >= 1 and d-b >= 1:
                boxes.append([float(a),float(b),float(c-a),float(d-b)])
                scores.append(float(score))
    if not boxes:
        return []
    idx = np.array(cv2.dnn.NMSBoxes(boxes, scores, float(threshold), float(iou))).reshape(-1)
    result = []
    for i in idx:
        x,y,bw,bh = boxes[int(i)]
        rect = (int(x),int(y),min(w,int(x+bw)),min(h,int(y+bh)),scores[int(i)])
        if rect[2] > rect[0] and rect[3] > rect[1]:
            result.append(rect)
    return sorted(result, key=lambda x:x[4], reverse=True)


class Candidate:
    def __init__(self, path):
        opt = ort.SessionOptions()
        opt.intra_op_num_threads = 2
        opt.inter_op_num_threads = 1
        self.session = ort.InferenceSession(str(path), sess_options=opt, providers=["CPUExecutionProvider"])
        self.name = self.session.get_inputs()[0].name

    def detect_persons(self, img, conf_min, iou=0.6):
        if min(img.shape[:2]) <= 0:
            return []
        blob, geo = prepare(img)
        return decode(self.session.run(None, {self.name:blob}), geo, conf_min, iou)
