FROM python:3.14-slim@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_DISABLE_PIP_VERSION_CHECK=1 DQ_DATA_DIR=/data PORT=8766
WORKDIR /app
COPY requirements-lock.txt ./
RUN pip install --no-cache-dir -r requirements-lock.txt \
    && useradd --uid 10001 --create-home --shell /usr/sbin/nologin dondequedo \
    && mkdir /data && chown dondequedo:dondequedo /data
COPY campus_recupera ./campus_recupera
USER 10001:10001
VOLUME ["/data"]
EXPOSE 8766
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 CMD ["python", "-m", "campus_recupera.healthcheck"]
CMD ["python", "-m", "campus_recupera.deployment"]
