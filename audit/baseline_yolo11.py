# Snapshot of Smartify v1.7.0 detector for offline comparison only.
def detect_persons(img, conf_min):
    """Personen (COCO-Klasse 0) erkennen.

    Rueckgabe: Liste von (x1, y1, x2, y2, conf) in Koordinaten von img,
    absteigend nach Confidence sortiert (wie bei Ultralytics).
    """
    h, w = img.shape[:2]
    if h == 0 or w == 0:
        return []

    # Letterbox auf 640x640, Fuellfarbe 114 wie bei Ultralytics
    r = min(YOLO_IMGSZ / h, YOLO_IMGSZ / w)
    nw, nh = int(round(w * r)), int(round(h * r))
    top = int(round((YOLO_IMGSZ - nh) / 2 - 0.1))
    left = int(round((YOLO_IMGSZ - nw) / 2 - 0.1))

    canvas = np.full((YOLO_IMGSZ, YOLO_IMGSZ, 3), 114, dtype=np.uint8)
    canvas[top:top + nh, left:left + nw] = cv2.resize(
        img, (nw, nh), interpolation=cv2.INTER_LINEAR
    )
    blob = (
        cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)
        .transpose(2, 0, 1)[None]
        .astype(np.float32) / 255.0
    )

    # Ausgabe (1, 84, 8400): cx, cy, w, h + 80 Klassen-Scores
    out = session.run(None, {_input_name: blob})[0][0]
    scores = out[4]
    keep = scores >= conf_min
    if not np.any(keep):
        return []

    cx, cy, bw, bh = out[0][keep], out[1][keep], out[2][keep], out[3][keep]
    sc = scores[keep]

    x1 = (cx - bw / 2.0 - left) / r
    y1 = (cy - bh / 2.0 - top) / r
    bw = bw / r
    bh = bh / r

    rects = [
        [float(a), float(b), float(c), float(d)]
        for a, b, c, d in zip(x1, y1, bw, bh)
    ]
    idx = cv2.dnn.NMSBoxes(rects, sc.tolist(), float(conf_min), YOLO_IOU)

    result = []
    for i in np.array(idx).flatten():
        bx, by, bww, bhh = rects[int(i)]
        bx1 = max(0, min(w, int(bx)))
        by1 = max(0, min(h, int(by)))
        bx2 = max(0, min(w, int(bx + bww)))
        by2 = max(0, min(h, int(by + bhh)))
        result.append((bx1, by1, bx2, by2, float(sc[int(i)])))

    result.sort(key=lambda t: t[4], reverse=True)
    return result
