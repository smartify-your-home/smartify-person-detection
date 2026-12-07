"""Audit only: pinned model hashes and CPU inference on synthetic inputs."""
from pathlib import Path
import hashlib
import tempfile
import time
import urllib.request
import numpy as np
import onnxruntime as ort

REVISION = "48b10fa505aeb51fbd127fc60a5c660040e823b7"
MODELS = [
    [
        "object_detection_yolox",
        "object_detection_yolox_2022nov.onnx",
        "c5c2d13e59ae883e6af3b45daea64af4833a4951c92d116ec270d9ddbe998063",
        35858002
    ],
    [
        "object_detection_nanodet",
        "object_detection_nanodet_2022nov.onnx",
        "4b82da9944b88577175ee23a459dce2e26e6e4be573def65b1055dc2d9720186",
        3800954
    ],
    [
        "person_detection_mediapipe",
        "person_detection_mediapipe_2023mar.onnx",
        "47fd5599d6fa17608f03e0eb0ae230baa6e597d7e8a2c8199fe00abea55a701f",
        11990159
    ]
]

def check(directory, filename, digest, size):
    url = f"https://media.githubusercontent.com/media/opencv/opencv_zoo/{REVISION}/models/{directory}/{filename}"
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / filename
        with urllib.request.urlopen(url, timeout=90) as response:
            payload = response.read(size + 1)
        if len(payload) != size or hashlib.sha256(payload).hexdigest() != digest:
            raise RuntimeError(f"Hash or size mismatch for {filename}")
        path.write_bytes(payload)
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        options.inter_op_num_threads = 1
        session = ort.InferenceSession(str(path), sess_options=options, providers=["CPUExecutionProvider"])
        inputs = session.get_inputs()
        if len(inputs) != 1 or inputs[0].type != "tensor(float)":
            raise RuntimeError(f"Unexpected input contract for {filename}: {inputs}")
        inp = inputs[0]
        if len(inp.shape) != 4 or any(not isinstance(d, int) or d <= 0 for d in inp.shape):
            raise RuntimeError(f"Unexpected input shape for {filename}: {inp.shape}")
        data = np.zeros(inp.shape, dtype=np.float32)
        feed = {inp.name: data}
        outputs = session.run(None, feed)
        if not outputs or any(not np.isfinite(out).all() for out in outputs):
            raise RuntimeError(f"Invalid output for {filename}")
        elapsed = []
        for _ in range(10):
            start = time.perf_counter()
            session.run(None, feed)
            elapsed.append((time.perf_counter() - start) * 1000)
        print(f"{filename}: sha256 verified, input={inp.shape}, output={[list(o.shape) for o in outputs]}, median={np.median(elapsed):.1f}ms p95={np.percentile(elapsed, 95):.1f}ms", flush=True)

if __name__ == "__main__":
    for model in MODELS:
        check(*model)
