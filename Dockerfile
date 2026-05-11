FROM postgres:15-bookworm

WORKDIR /app

RUN apt-get update && apt-get install -y \
    python3.11 \
    python3.11-dev \
    python3-pip \
    gcc \
    libpq-dev \
    git \
    && rm -rf /var/lib/apt/lists/*

RUN update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.11 1
RUN update-alternatives --install /usr/bin/python python /usr/bin/python3.11 1

RUN pip install --no-cache-dir --break-system-packages --upgrade pip

COPY requirements.txt .
RUN pip install --no-cache-dir --break-system-packages --force-reinstall bcrypt==4.0.1
RUN pip install --no-cache-dir --break-system-packages -r requirements.txt
RUN pip install --no-cache-dir --break-system-packages pytest httpx

COPY . .

RUN git init && \
    git config user.email "docker@example.com" && \
    git config user.name "Docker" && \
    git add . && \
    git commit -m "Initial commit"

COPY start.sh /app/start.sh
RUN chmod +x /app/start.sh

EXPOSE 8000

ENTRYPOINT ["/app/start.sh"]