FROM ghcr.io/bill-of-materials/alpine3:latest@sha256:f270aba2d86db2b289df0a9d167d4b306bd45f419dd09a8dc7fbec275b6e526c

LABEL org.opencontainers.image.title="ghcr.io/bill-of-materials/snapcast-server"
LABEL org.opencontainers.image.description="Snapcast server (snapserver) with snapweb, Spotify Connect (librespot) and AirPlay (shairport-sync) on the alpine3 base image."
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
ARG DBUS_VERSION=1.16.4-r1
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
# snapserver starts librespot (Spotify Connect) and shairport-sync (AirPlay 1)
# itself; avahi publishes snapserver's and shairport-sync's mDNS services and
# talks to them over a dbus system bus. dbus-daemon and avahi-daemon run as
# app, each in its own container, sockets in /run/dbus and /run/avahi-daemon
# (snapcast/README.md).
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
    && mkdir -p /app /run/snapcast /run/dbus /run/avahi-daemon \
    && chown -R app:app /app /run/snapcast /run/dbus /run/avahi-daemon

USER app

WORKDIR /app

ENTRYPOINT ["/usr/bin/dumb-init", "--"]

CMD ["/usr/bin/snapserver", "-c", "/app/snapserver.conf"]
