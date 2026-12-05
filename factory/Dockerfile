# Container for running the task generator and baseline step on any machine with Docker.
# Build and run with factory/run_in_docker.ps1 (Windows) or factory/run_in_docker.sh (Linux/macOS).
FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive PYTHONUNBUFFERED=1 PYTHONUTF8=1 FACTORY_ROOT=/factory

RUN apt-get update \
 && apt-get install -y --no-install-recommends git python3 python3-venv ca-certificates \
 && rm -rf /var/lib/apt/lists/*

RUN python3 -m venv /opt/venv
ENV PATH=/opt/venv/bin:$PATH

WORKDIR /factory
RUN git clone -q https://github.com/pallets/click repo-click \
 && git -C repo-click checkout -q 08b803cf32ceb2ae6a772c62d5da42757a897d44
RUN /opt/venv/bin/pip install -q -e /factory/repo-click pytest

COPY generate.py grade.py mutate.py ./factory/

CMD ["python", "-u", "factory/generate.py"]
