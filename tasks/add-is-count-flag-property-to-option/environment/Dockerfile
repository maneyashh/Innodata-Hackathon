FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends git python3 python3-venv python3-pip ca-certificates && rm -rf /var/lib/apt/lists/*
RUN git clone https://github.com/pallets/click /app && cd /app && git checkout 08b803cf32ceb2ae6a772c62d5da42757a897d44
RUN python3 -m venv /opt/venv && /opt/venv/bin/pip install -q -e /app pytest
ENV PATH="/opt/venv/bin:$PATH"
WORKDIR /app
