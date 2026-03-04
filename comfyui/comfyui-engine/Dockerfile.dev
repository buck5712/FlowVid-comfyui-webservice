FROM nvidia/cuda:12.4.1-cudnn-devel-ubuntu22.04

# 設置環境變數
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

# 安裝基礎工具和 Python 3.12 編譯依賴
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    wget \
    curl \
    libgl1 \
    libglib2.0-0 \
    build-essential \
    ninja-build \
    ccache \
    ffmpeg \
    zlib1g-dev \
    libncurses5-dev \
    libgdbm-dev \
    libnss3-dev \
    libssl-dev \
    libreadline-dev \
    libffi-dev \
    libsqlite3-dev \
    libbz2-dev \
    liblzma-dev \
    && rm -rf /var/lib/apt/lists/*

# 編譯安裝 Python 3.12.9
RUN cd /tmp && \
    wget https://www.python.org/ftp/python/3.12.9/Python-3.12.9.tgz && \
    tar -xzf Python-3.12.9.tgz && \
    cd Python-3.12.9 && \
    ./configure --enable-optimizations --with-ssl --prefix=/usr/local/python3.12 && \
    make -j$(nproc) && \
    make altinstall && \
    cd /tmp && rm -rf Python-3.12.9* && \
    ln -sf /usr/local/python3.12/bin/python3.12 /usr/bin/python3 && \
    ln -sf /usr/local/python3.12/bin/python3.12 /usr/bin/python && \
    ln -sf /usr/local/python3.12/bin/pip3.12 /usr/bin/pip3 && \
    ln -sf /usr/local/python3.12/bin/pip3.12 /usr/bin/pip

# 升級 pip 並創建軟連結
RUN pip3 install --upgrade pip && \
    ln -sf /usr/bin/pip3 /usr/bin/pip

# 安裝 PyTorch 2.8 stable (CUDA 12.8 版本) 
RUN pip install --no-cache-dir \
    torch==2.8.0+cu128 \
    torchvision==0.23.0+cu128 \
    torchaudio==2.8.0+cu128 \
    --index-url https://download.pytorch.org/whl/cu128

# 安裝 ComfyUI 常用依賴 (提前安裝，避免每次啟動都安裝)
RUN pip install --no-cache-dir \
    comfyui-frontend-package \
    comfyui-embedded-docs \
    alembic \
    pydantic-settings \
    torchsde \
    einops \
    transformers==5.2.0 \
    safetensors>=0.3.0 \
    aiohttp \
    pyyaml \
    Pillow \
    scipy \
    tqdm \
    psutil \
    kornia>=0.7.1 \
    spandrel \
    av \
    soundfile \
    opencv-contrib-python

# 安裝額外的套件
RUN pip install --no-cache-dir pyloudnorm

# 安裝 ComfyUI-Manager 的依賴
RUN pip install --no-cache-dir \
    GitPython \
    toml \
    rich \
    typer \
    PyGithub \
    matrix-nio \
    chardet \
    uv

# 安裝 custom nodes 需要的依賴 - 基礎包 (第一批)
RUN pip install --no-cache-dir \
    ultralytics \
    deepdiff \
    piexif \
    numexpr \
    simpleeval \
    moviepy \
    rotary-embedding-torch \
    hydra-core \
    omegaconf \
    iopath \
    dill \
    py-cpuinfo \
    ftfy \
    librosa \
    pandas \
    sentencepiece \
    protobuf

# 安裝額外的依賴 (從 comfyui-engine-comfyui-test 反推)
RUN pip install --no-cache-dir \
    accelerate \
    diffusers \
    scikit-image \
    webcolors \
    timm

RUN pip install --no-cache-dir \
    gguf \
    peft \
    onnx \
    onnxruntime-gpu \
    blend_modes \
    colour-science \
    future \
    loguru \
    PyMatting

# 預裝 compel（防止 smZNodes runtime 自動安裝觸發 transformers 降級）
RUN pip install --no-cache-dir compel

# 安裝 face/segment 相關套件（Impact-Pack, ReActor, PuLID, InstantID, FaceAnalysis）
RUN pip install --no-cache-dir \
    insightface \
    segment_anything \
    pynvml \
    facexlib \
    open_clip_torch

# compel/insightface 等套件會把 transformers 降級，最後強制裝回正確版本
RUN pip install --no-cache-dir --force-reinstall transformers==5.2.0

# 設置 GPU 架構 (A100 的計算能力是 8.0)
ENV TORCH_CUDA_ARCH_LIST="8.0"

# 安裝 sageattention (從源碼編譯以確保與 PyTorch 兼容)
# 注意：必須從源碼編譯，避免預編譯的二進制與 PyTorch 版本不匹配
RUN pip install --no-cache-dir --no-binary sageattention sageattention

# 驗證 PyTorch 安裝
RUN python3 -c "import torch; import torchaudio; print(f'PyTorch version: {torch.__version__}'); print(f'torchaudio version: {torchaudio.__version__}'); print(f'CUDA available: {torch.cuda.is_available()}')"

# 設置工作目錄 (將被宿主機掛載覆蓋)
WORKDIR /root/ComfyUI

# 暴露端口
EXPOSE 8188

# 啟動命令 (使用掛載的 ComfyUI)
CMD ["python3", "main.py", "--listen", "0.0.0.0"]

