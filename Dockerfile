# Dockerfile aplikasi Streamlit "Digital Signature" (monorepo uv).
# Basis Python 3.12 slim; binary uv disalin dari image resmi dengan versi dipatok.
FROM python:3.12-slim

# Salin uv agar dependensi dipasang konsisten dari uv.lock tanpa pip manual.
COPY --from=ghcr.io/astral-sh/uv:0.13.15 /uv /uvx /bin/

# UV_LINK_MODE=copy menghindari hardlink lintas layer; bytecode dikompilasi saat instalasi.
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/app/.venv \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Tahap 1: pasang dependensi pihak ketiga lebih dulu agar layer cache stabil.
# File sumber belum disalin; --no-install-workspace melewati paket lokal dulu.
COPY pyproject.toml uv.lock .python-version ./
COPY apps/web/pyproject.toml apps/web/pyproject.toml
COPY packages/core/pyproject.toml packages/core/pyproject.toml
RUN uv sync --frozen --no-dev --no-install-workspace

# Tahap 2: salin kode, konfigurasi Streamlit, dan aset statis (termasuk font lokal).
COPY . .

# Pasang paket workspace (signature-core & web) dalam mode editable ke /app/.venv.
RUN uv sync --frozen --no-dev

# Pakai venv proyek sebagai PATH utama agar perintah streamlit/python langsung tersedia.
ENV PATH="/app/.venv/bin:$PATH"

# Port Streamlit di dalam kontainer.
EXPOSE 8501

# Health check endpoint bawaan Streamlit (_stcore/health mengembalikan "ok").
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health')" || exit 1

# Jalankan dari root repo agar .streamlit/config.toml & static serving terbaca.
CMD ["streamlit", "run", "apps/web/app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
