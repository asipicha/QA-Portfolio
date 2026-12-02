FROM python:3.12-slim
WORKDIR /workspace
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
RUN useradd --create-home --uid 10001 qa && mkdir /data && chown qa:qa /data
COPY --chown=qa:qa app/ app/
USER qa
EXPOSE 8765
HEALTHCHECK --interval=10s --timeout=3s CMD ["python","-c","import urllib.request; urllib.request.urlopen('http://127.0.0.1:8765/health', timeout=2).read()"]
CMD ["python","-m","app.server","--host","0.0.0.0","--port","8765","--db","/data/lab.db"]
