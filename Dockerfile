FROM alpine:3.24
RUN apk upgrade --no-cache && apk add --no-cache python3
WORKDIR /app
COPY VERSION PWA_VERSION app.py ./
COPY public ./public
ARG FLAGS_SOURCE_COMMIT=unknown
ARG FLAGS_SOURCE_BRANCH=unknown
RUN python3 -c "import json;from pathlib import Path;Path('public/build-info.json').write_text(json.dumps({'web':Path('VERSION').read_text().strip(),'pwa':Path('PWA_VERSION').read_text().strip(),'commit':'$FLAGS_SOURCE_COMMIT','branch':'$FLAGS_SOURCE_BRANCH'}))"
RUN mkdir -p /data && chown -R 10001:10001 /data
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health',timeout=2)"
CMD ["python3","-u","app.py"]
