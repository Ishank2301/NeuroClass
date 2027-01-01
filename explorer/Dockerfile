FROM python:3.12-slim AS builder
WORKDIR /build
COPY explorer/build.py explorer/build.py
ARG SOURCE_HASH
RUN --mount=type=secret,id=dataset,target=/build/dataset/valid/_classes.csv,required=true test -n "$SOURCE_HASH" && python explorer/build.py
COPY explorer/main.py explorer/requirements.txt explorer/
COPY explorer/web/index.html explorer/web/index.html
RUN mv explorer /release && rm /release/build.py

FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY --from=builder /release/ ./
RUN pip install --no-cache-dir -r requirements.txt
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=5s --timeout=4s --start-period=10s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health',timeout=3)"
CMD ["python","-m","uvicorn","main:app","--host","0.0.0.0","--port","8000","--no-access-log"]
