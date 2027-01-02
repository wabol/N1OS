FROM debian:trixie-slim
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get -o Acquire::Retries=3 update && apt-get install -y --no-install-recommends openssh-client curl ca-certificates python3 xz-utils sudo iw wpasupplicant iproute2 systemd util-linux && rm -rf /var/lib/apt/lists/*
