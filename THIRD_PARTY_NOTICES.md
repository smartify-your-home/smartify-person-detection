# Third-party notices and commercial distribution review — 2026-12-07

**BLOCKER for proprietary customer distribution: Ultralytics YOLO11n model.** This document does not approve any release or assign a new license.

## Confirmed finding

`smartify_person_detection/Dockerfile` installs Ultralytics in the export stage, exports yolo11n.pt to ONNX, and copies yolo11n.onnx into the final runtime image. `app.py` loads /app/yolo11n.onnx via ONNX Runtime. Removing Ultralytics from the runtime stage does not eliminate the model's original licensing terms.

Ultralytics describes its AGPL-3.0 and Enterprise licensing options here:
https://www.ultralytics.com/license
https://www.ultralytics.com/legal/enterprise-software-license

Commercial use under AGPL is possible if applicable obligations are met. Proprietary distribution requires resolving the scope and obtaining a suitable license or replacing the model; an ONNX conversion alone is not a solution. Do not declare the entire project AGPL without verifying rights and the owner's decision. The existing public repository does not by itself establish AGPL compliance.

## Migration candidate

RTMDet is a possible replacement: Qualcomm AI Hub lists the model under Apache-2.0 (https://aihub.qualcomm.com/compute/models/rtmdet). Before using it, verify the exact checkpoint, training/weight rights, license and notices, conversion source, artifact hash and compatibility. This is a candidate, not an implemented or validated replacement. Keep inference semantics, person class mapping, NMS, coordinate scaling, ROI, post filter, latency, RTSP/snapshots and MQTT unchanged; benchmark on target hardware and compare recordings. A different ONNX model is not a drop-in replacement.

## Other dependencies to verify

Dockerfile runtime: Python base / Debian packages, ONNX Runtime, NumPy, OpenCV headless, Paho MQTT. Export stage: PyTorch, torchvision, Ultralytics, ONNX, onnxslim. Inspect the exact built image including transitive dependencies and bundled native code (including OpenCV media libraries), produce SBOM, retain notices and meet applicable source obligations. Verify logo provenance and any distributed media. No root LICENSE at that exact path was found; do not infer a proprietary or open-source license.

## Release gate

- [ ] Rights-owner decision: AGPL compliance, suitable Enterprise contract, or replacement with verified permissively licensed model.
- [ ] Audit existing distribution and image history; address already distributed copies separately.
- [ ] Implement and validate any migration, pin model version/hash, preserve all third-party notices and inspect final image.
- [ ] No proprietary customer distribution while unresolved. No release approval by this document.
