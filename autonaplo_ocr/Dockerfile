FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends libglib2.0-0 libgomp1 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir rapidocr==3.10.1 onnxruntime==1.32.0 opencv-python-headless==5.1.0.95 numpy==2.6.0 pillow==13.0.0
WORKDIR /app
COPY szerver.py ./
CMD ["python3", "-u", "szerver.py"]
