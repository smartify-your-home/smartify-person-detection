"""Fetch the exact reviewed OpenCV Zoo ONNX artifact at build time."""
from pathlib import Path
import hashlib
import urllib.request

URL = "https://media.githubusercontent.com/media/opencv/opencv_zoo/48b10fa505aeb51fbd127fc60a5c660040e823b7/models/object_detection_yolox/object_detection_yolox_2022nov.onnx"
SIZE = 35858002
SHA256 = "c5c2d13e59ae883e6af3b45daea64af4833a4951c92d116ec270d9ddbe998063"

def fetch():
    path=Path("/app/yolox-s.onnx")
    with urllib.request.urlopen(URL,timeout=120) as response:
        payload=response.read(SIZE+1)
    if len(payload)!=SIZE or hashlib.sha256(payload).hexdigest()!=SHA256:
        raise RuntimeError("YOLOX-S model size or SHA256 mismatch")
    path.write_bytes(payload)
    print("Verified YOLOX-S SHA256:", SHA256, flush=True)

if __name__=="__main__":
    fetch()
