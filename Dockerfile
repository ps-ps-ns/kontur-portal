FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY server.py check_access.py docker-entrypoint.py ./
COPY web ./web
RUN mkdir -p /app/runtime

EXPOSE 8775

HEALTHCHECK --interval=10s --timeout=5s --start-period=10s --retries=5 \
  CMD python -c "import sys, urllib.request; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8775/api/health', timeout=3).status == 200 else 1)"

CMD ["python", "docker-entrypoint.py", "--data-dir", "/app/runtime", "--port", "8775"]
