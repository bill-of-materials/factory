# go-librespot isn't packaged by Alpine, and its release binaries are built
# against glibc: built from source here, against Alpine edge's libraries (the
# same as the final stage's). cgo: alsa, ogg, vorbis, flac and mpg123.
FROM ghcr.io/bill-of-materials/alpine3:latest@sha256:3c1164863d9364b2647fade00c8407b2091b688fc8971655cdbdead526af27c4 AS go-librespot

# renovate: datasource=github-releases depName=devgianlu/go-librespot
ARG GO_LIBRESPOT_VERSION=v0.10.7

USER root

RUN set -eux \
    && printf '%s\n' \
        'https://dl-cdn.alpinelinux.org/alpine/edge/main' \
        'https://dl-cdn.alpinelinux.org/alpine/edge/community' \
        > /etc/apk/repositories \
    && apk add --no-cache go gcc musl-dev pkgconf \
        alsa-lib-dev libogg-dev libvorbis-dev flac-dev mpg123-dev \
    && mkdir /src \
    && curl -fsSL "https://github.com/devgianlu/go-librespot/archive/refs/tags/${GO_LIBRESPOT_VERSION}.tar.gz" \
        | tar -xz -C /src --strip-components=1 \
    && cd /src \
    && CGO_ENABLED=1 GOTOOLCHAIN=local go build -trimpath \
        -ldflags "-s -w -X github.com/devgianlu/go-librespot.version=${GO_LIBRESPOT_VERSION}" \
        -o /usr/local/bin/go-librespot ./cmd/daemon

FROM ghcr.io/bill-of-materials/alpine3:latest@sha256:3c1164863d9364b2647fade00c8407b2091b688fc8971655cdbdead526af27c4

LABEL org.opencontainers.image.title="ghcr.io/bill-of-materials/snapcast-server"
LABEL org.opencontainers.image.description="Snapcast server (snapserver) with snapweb, Spotify Connect (librespot or go-librespot) and AirPlay (shairport-sync) on the alpine3 base image."
LABEL org.opencontainers.image.base.name="ghcr.io/bill-of-materials/alpine3"

ARG IMAGE_SOURCE
ARG IMAGE_REVISION
ARG IMAGE_CREATED
# renovate: datasource=repology depName=alpine_edge/snapcast
ARG SNAPCAST_VERSION=0.35.0-r1
# renovate: datasource=repology depName=alpine_edge/librespot
ARG LIBRESPOT_VERSION=0.8.0-r0
# renovate: datasource=repology depName=alpine_edge/shairport-sync
ARG SHAIRPORT_SYNC_VERSION=5.5.1-r0
# renovate: datasource=repology depName=alpine_edge/avahi
ARG AVAHI_VERSION=0.9_rc5-r1
# renovate: datasource=repology depName=alpine_edge/dbus
ARG DBUS_VERSION=1.16.6-r0
# renovate: datasource=repology depName=alpine_edge/snapweb
ARG SNAPWEB_VERSION=0.9.2-r1

LABEL org.opencontainers.image.source="${IMAGE_SOURCE}" \
      org.opencontainers.image.revision="${IMAGE_REVISION}" \
      org.opencontainers.image.created="${IMAGE_CREATED}"

USER root

# Alpine edge is required because snapcast-server is currently packaged there,
# and edge/testing because librespot and snapweb are only packaged there.
# snapweb is snapserver's web interface (snapcast-server only ships a
# placeholder page): /usr/share/snapweb, served with doc_root. It isn't
# built for armv7: platforms.txt.
# snapserver starts Spotify Connect, either librespot (a librespot source)
# or go-librespot (a process source), and shairport-sync (AirPlay 1) itself;
# meta_go-librespot.py, snapserver's control script for go-librespot, needs
# python3, requests and websocket-client. avahi publishes the mDNS services
# of snapserver, go-librespot and shairport-sync (librespot announces
# itself), and talks to them over a dbus system bus.
# dbus-daemon and avahi-daemon run as app, each in its own container, sockets
# in /run/dbus and /run/avahi-daemon (snapcast/README.md).
RUN set -eux \
    && printf '%s\n' \
        'https://dl-cdn.alpinelinux.org/alpine/edge/main' \
        'https://dl-cdn.alpinelinux.org/alpine/edge/community' \
        'https://dl-cdn.alpinelinux.org/alpine/edge/testing' \
        > /etc/apk/repositories \
    && apk add --no-cache \
        "snapcast-server=${SNAPCAST_VERSION}" \
        "librespot=${LIBRESPOT_VERSION}" \
        "shairport-sync=${SHAIRPORT_SYNC_VERSION}" \
        "avahi=${AVAHI_VERSION}" \
        "avahi-tools=${AVAHI_VERSION}" \
        "dbus=${DBUS_VERSION}" \
        "snapweb=${SNAPWEB_VERSION}" \
        alsa-lib libogg libvorbis flac-libs mpg123-libs \
        python3 py3-requests py3-websocket-client \
    && mkdir -p /app /run/snapcast /run/dbus /run/avahi-daemon \
    && chown -R app:app /app /run/snapcast /run/dbus /run/avahi-daemon

COPY --from=go-librespot /usr/local/bin/go-librespot /usr/bin/go-librespot

USER app

WORKDIR /app

ENTRYPOINT ["/usr/bin/dumb-init", "--"]

CMD ["/usr/bin/snapserver", "-c", "/app/snapserver.conf"]
