FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DEBIAN_FRONTEND=noninteractive

WORKDIR /app

# Install system dependencies required to build native extensions and run OpenCV/insightface
RUN apt-get update \
	 && apt-get install -y --no-install-recommends \
		 build-essential \
		 gcc \
		 g++ \
		 gfortran \
		 python3-dev \
		 cmake \
		 git \
		 pkg-config \
		 libgl1 \
		 libglib2.0-0 \
		 libsm6 \
		 libxrender1 \
		 ffmpeg \
		 libopenblas-dev \
		 liblapack-dev \
	&& rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python packages
COPY requirement.txt /app/requirement.txt
RUN pip install --upgrade pip setuptools wheel
RUN pip install --no-cache-dir -r /app/requirement.txt

# Copy project files
COPY . /app

# Default command: launch live recognition (change as needed)
CMD ["python", "live_recognition.py"]
