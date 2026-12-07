# Isolated YOLOX-S test build; no Ultralytics/PyTorch export or YOLO11 weights.
FROM python:3.12-slim-bookworm
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
RUN apt-get update && apt-get install -y --no-install-recommends libglib2.0-0 ca-certificates \
 && rm -rf /var/lib/apt/lists/*
RUN pip install "onnxruntime==1.23.2" "numpy<3" "opencv-python-headless==4.12.0.88" "paho-mqtt>=2.1,<3"
WORKDIR /app
COPY fetch_yolox.py /app/fetch_yolox.py
RUN python /app/fetch_yolox.py
COPY yolox_detector.py /app/yolox_detector.py
COPY THIRD_PARTY_NOTICES.md /app/THIRD_PARTY_NOTICES.md
COPY licenses/ /app/licenses/
COPY run.sh /run.sh
RUN chmod +x /run.sh
COPY rtsp_source.py /app/rtsp_source.py
COPY app.py /app/app.py
COPY slideshow_persondetection.html /app/slideshow_persondetection.html
LABEL io.hass.version="1.8.0-beta.1" io.hass.type="addon" io.hass.arch="amd64"
CMD ["/run.sh"]
