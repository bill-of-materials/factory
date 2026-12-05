FROM ghcr.io/bill-of-materials/debian13-slim:latest@sha256:8583634f6fa9739c87f6b6ab7da9f85be04b05c355cbb3d395b619ff6381f301

LABEL org.opencontainers.image.title="ghcr.io/bill-of-materials/gmrender"
LABEL org.opencontainers.image.description="gmrender-resurrect, a UPnP/DLNA media renderer, with GStreamer's decoders, on the debian13-slim base image."
LABEL org.opencontainers.image.base.name="ghcr.io/bill-of-materials/debian13-slim"

ARG IMAGE_SOURCE
ARG IMAGE_REVISION
ARG IMAGE_CREATED
# renovate: datasource=repology depName=debian_13/gmrender-resurrect
ARG GMRENDER_VERSION=0.3
# renovate: datasource=repology depName=debian_13/gst-plugins-base1.0
ARG GST_BASE_VERSION=1.26.2
# renovate: datasource=repology depName=debian_13/gst-plugins-good1.0
ARG GST_GOOD_VERSION=1.26.2
# renovate: datasource=repology depName=debian_13/gst-plugins-bad1.0
ARG GST_BAD_VERSION=1.26.2
# renovate: datasource=repology depName=debian_13/gst-libav1.0
ARG GST_LIBAV_VERSION=1.26.2

LABEL org.opencontainers.image.source="${IMAGE_SOURCE}" \
      org.opencontainers.image.revision="${IMAGE_REVISION}" \
      org.opencontainers.image.created="${IMAGE_CREATED}"

USER root

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

# gmediarender plays what a UPnP controller sends it through GStreamer:
# souphttpsrc fetches the stream (glib-networking and ca-certificates for
# HTTPS), plugins base/good/bad and libav decode it (FLAC, MP3, AAC, ALAC,
# Opus, Vorbis), the user's --gstout-audiopipe converts and writes it.
# Repology gives the upstream version: apt's <version>-* takes the Debian
# revision and security updates. gstreamer1.0-tools (gst-inspect-1.0, for
# the structure tests and debugging) follows gstreamer1.0's core, pulled by
# the plugins; glib-networking and ca-certificates are runtime plumbing:
# unpinned.
RUN set -euxo pipefail \
  && apt-get update \
  && apt-get install -y --no-install-recommends \
      "gmediarender=${GMRENDER_VERSION}-*" \
      "gstreamer1.0-plugins-base=${GST_BASE_VERSION}-*" \
      "gstreamer1.0-plugins-good=${GST_GOOD_VERSION}-*" \
      "gstreamer1.0-plugins-bad=${GST_BAD_VERSION}-*" \
      "gstreamer1.0-libav=${GST_LIBAV_VERSION}-*" \
      gstreamer1.0-tools \
      glib-networking \
      ca-certificates \
  && apt-get clean \
  && rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

USER app

WORKDIR /app

CMD ["gmediarender", "--help"]
