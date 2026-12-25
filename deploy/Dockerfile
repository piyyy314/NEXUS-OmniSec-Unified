# Shadow313 NEXUS v4.0.0 — multi-stage container build
# Build context: repository root (see deploy/docker-compose.yml)

ARG HTTP_PROXY=""
ARG HTTPS_PROXY=""

FROM python:3.12-slim AS builder
ARG HTTP_PROXY
ARG HTTPS_PROXY
ENV http_proxy=${HTTP_PROXY} https_proxy=${HTTPS_PROXY}
WORKDIR /app

RUN apt-get update -o Acquire::Retries=3 \
    && apt-get install -y --no-install-recommends gcc g++ libssl-dev libffi-dev \
    && rm -rf /var/lib/apt/lists/*

# The maintained Python package and its dependency manifest live in core/.
COPY core/ /app/
COPY .github/workflows/deploy.yml /app/.github/workflows/deploy.yml
COPY deploy/Dockerfile /app/deploy/Dockerfile
COPY .gitattributes /app/.gitattributes
# Docs-consistency tests run inside this image (deploy.yml) and read the
# compliance docs + README at repo-relative paths; copy only those files.
COPY README.md /app/README.md
COPY docs/S313-SSP-2026-001.md docs/FEDRAMP_HIGH_ROADMAP.md docs/S313-GAP-ANALYSIS-2026-001.md docs/S313-SOC2-Type2-Readiness-Plan-2026.md docs/S313-SSP-Dashboard.html docs/compliance.html /app/docs/
COPY docs/cmmc_wave1/CA-Readiness-S313.md /app/docs/cmmc_wave1/
RUN pip install --no-cache-dir --upgrade pip wheel \
    && pip install --no-cache-dir --prefix=/install -r /app/requirements.txt \
    && pip install --no-cache-dir --prefix=/install --ignore-installed 'packaging>=24.2'

FROM python:3.12-slim AS production
ARG HTTP_PROXY
ARG HTTPS_PROXY
ENV http_proxy=${HTTP_PROXY} https_proxy=${HTTPS_PROXY}

LABEL org.opencontainers.image.title="Shadow313 NEXUS"
LABEL org.opencontainers.image.description="Local-First AI-Powered Security Intelligence"
LABEL org.opencontainers.image.version="4.0.0"
LABEL org.opencontainers.image.licenses="MIT"
LABEL org.opencontainers.image.url="https://shadow313.dev"

RUN apt-get update -o Acquire::Retries=3 \
    && apt-get install -y --no-install-recommends ca-certificates curl tcpdump nmap dnsutils iputils-ping \
    && rm -rf /var/lib/apt/lists/*

ENV http_proxy="" https_proxy=""
COPY --from=builder /install /usr/local
COPY --from=builder /app /app

RUN useradd --uid 10313 --user-group -m -s /bin/bash shadow313 \
    && mkdir -p /home/shadow313/.shadow313/sessions /home/shadow313/.shadow313/plugins /home/shadow313/.shadow313/wordlists /home/shadow313/.shadow313/logs /home/shadow313/.shadow313/data /home/shadow313/.shadow313/reports /home/shadow313/.shadow313/receipts /home/shadow313/.shadow313/campaigns /home/shadow313/.shadow313/agent_runs \
    && chown -R shadow313:shadow313 /home/shadow313/.shadow313

ENV PYTHONPATH=/app
ENV SHADOW313_AI_BACKEND=ollama
ENV SHADOW313_AI_ENDPOINT=http://ollama:11434
ENV SHADOW313_AI_MODEL=mistral:7b
WORKDIR /app
USER shadow313

HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD python -c "import shadow313; print('ok')" || exit 1

EXPOSE 7313 7314 8313
ENTRYPOINT ["python"]
CMD ["-m", "shadow313.cli.main", "--help"]

# Full NEXUS image includes additional runtime utilities.
FROM production AS nexus
USER root
RUN apt-get update -o Acquire::Retries=3 \
    && apt-get install -y --no-install-recommends python3-dev libpcap-dev whois \
    && rm -rf /var/lib/apt/lists/*
USER shadow313
