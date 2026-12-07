"""Run in the actual built candidate image without mounting HA or starting MQTT."""
from pathlib import Path
import ast
import hashlib
import importlib.util
import sys
import time
import cv2
import numpy as np
from yolox_detector import Candidate
from fetch_yolox import SHA256

assert hashlib.sha256(Path("/app/yolox-s.onnx").read_bytes()).hexdigest()==SHA256
assert not Path("/app/yolo11n.onnx").exists()
assert importlib.util.find_spec("ultralytics") is None
assert importlib.util.find_spec("torch") is None
assert Path("/app/licenses/YOLOX-OpenCV-Zoo-Apache-2.0.txt").is_file()
det=Candidate("/app/yolox-s.onnx")
tree=ast.parse(Path("/app/app.py").read_text())
fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="detect_persons")
ns={"_detector":det,"YOLOX_IOU":.5,"time":time}
exec(compile(ast.Module(body=[fn],type_ignores=[]),"app.py","exec"),ns)
img=np.zeros((360,640,3),np.uint8)
assert ns["detect_persons"](img,.45)==[]
assert ns["detect_persons"](np.zeros((0,1,3),np.uint8),.45)==[]
print("Actual runtime model and app detector wrapper verified")
