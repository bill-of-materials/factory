FROM ghcr.io/bill-of-materials/debian13-slim:latest@sha256:8583634f6fa9739c87f6b6ab7da9f85be04b05c355cbb3d395b619ff6381f301

LABEL org.opencontainers.image.title="ghcr.io/bill-of-materials/soloist"
LABEL org.opencontainers.image.description="Spotify Soloist runtime (PipeWire, WirePlumber) on the debian13-slim base image; Soloist itself is downloaded from Spotify at each start, never shipped."
LABEL org.opencontainers.image.base.name="ghcr.io/bill-of-materials/debian13-slim"

ARG IMAGE_SOURCE
ARG IMAGE_REVISION
ARG IMAGE_CREATED
# renovate: datasource=repology depName=debian_13/pipewire
ARG PIPEWIRE_VERSION=1.4.2
# renovate: datasource=repology depName=debian_13/wireplumber
ARG WIREPLUMBER_VERSION=0.5.8

LABEL org.opencontainers.image.source="${IMAGE_SOURCE}" \
      org.opencontainers.image.revision="${IMAGE_REVISION}" \
      org.opencontainers.image.created="${IMAGE_CREATED}"

USER root

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

# Spotify Soloist may not be redistributed ("Do not redistribute Spotify
# Soloist archives or binaries directly"): soloist-entrypoint downloads it at
# each start. The image only has what it needs to run: glibc (the base),
# libatomic1 (linked), libpipewire (loaded at runtime), and PipeWire with
# WirePlumber to play into (the pipe-tunnel sink of
# libpipewire-0.3-modules). Repology gives the upstream version: apt's
# <version>-* takes the Debian revision and security updates.
# libatomic1 is gcc's runtime, not an application: unpinned.
RUN set -euxo pipefail \
  && apt-get update \
  && apt-get install -y --no-install-recommends \
      "pipewire-bin=${PIPEWIRE_VERSION}-*" \
      "libpipewire-0.3-0t64=${PIPEWIRE_VERSION}-*" \
      "libpipewire-0.3-modules=${PIPEWIRE_VERSION}-*" \
      "libspa-0.2-modules=${PIPEWIRE_VERSION}-*" \
      "wireplumber=${WIREPLUMBER_VERSION}-*" \
      libatomic1 \
  && apt-get clean \
  && rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

COPY --chmod=0755 soloist-entrypoint /usr/bin/soloist-entrypoint

USER app

WORKDIR /app

CMD ["soloist-entrypoint"]
