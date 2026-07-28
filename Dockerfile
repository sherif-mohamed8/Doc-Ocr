FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender1 \
    libgomp1 \
    libgl1 \
    poppler-utils \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --upgrade pip

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# ---------------------------------------------------------------------
# Bake the offline OCR models into the image at BUILD time.
# This is the only step that needs internet access (to download the
# Surya detection + recognition model weights from Hugging Face once).
# After this step, the models are cached inside the image and the
# container never needs internet access again.
# ---------------------------------------------------------------------
RUN python -c "from ocr_service import warmup; warmup()"

# Force fully offline mode at runtime: no network calls, no API keys,
# no external services. If the models were not cached correctly during
# the build above, the container will fail fast instead of silently
# trying to reach the internet.
ENV HF_HUB_OFFLINE=1
ENV TRANSFORMERS_OFFLINE=1
ENV TORCH_DEVICE=cpu

EXPOSE 8000

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
