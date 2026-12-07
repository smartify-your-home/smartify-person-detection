# Local model comparison (audit only, no production changes)

The public sanity test uses NASA public-domain astronaut, CC0 camera and CC0 brick from scikit-image v0.25.2; see https://github.com/scikit-image/scikit-image/blob/v0.25.2/skimage/data/_fetchers.py. Cropped/scaled/darkened variants are not independent validation images. No camera footage enters GitHub Actions.

For meaningful comparison, prepare a local folder of consented frames with manually annotated person boxes, including day/night/partial bodies, different distances, multiple persons, post uniforms and empty frames. Keep them out of Git and cloud systems. Manifest is a JSON list, e.g.:

```json
[{"image":"day/frame01.jpg","boxes":[[10,20,180,360]]},{"image":"empty.jpg","boxes":[]}]
```

Store both verified ONNX files in a local models folder. Use Python 3.12 with numpy, onnxruntime and opencv-python-headless (see workflow versions). Run:

```bash
python audit/compare_person_models.py --models-dir /path/to/models --manifest /path/to/frames/manifest.json
```

The local mode does not fetch models/images; it validates exact model hashes and prints one-to-one IoU 0.5 precision/recall and latency. It does not write or upload frames. Compare with current YOLO11 on the same fixtures, calibrate on a separate set, validate event-level ROI/post decisions and memory/CPU on target HA host before approving a replacement. This is not a production release.
