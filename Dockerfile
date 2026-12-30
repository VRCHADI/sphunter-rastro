FROM debian:13-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
    bash coreutils mawk inkscape python3 python3-pil fonts-dejavu-core poppler-utils \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
ENV HOME=/tmp/rastro-home PYTHONDONTWRITEBYTECODE=1
COPY --chown=65534:65534 . .
USER 65534:65534
CMD ["bash", "testar.sh"]
