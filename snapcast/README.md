# snapcast

snapserver, with the programs it starts for its sources: librespot or
go-librespot (Spotify Connect, pick one) and shairport-sync (AirPlay 1).
avahi publishes the mDNS services of snapserver, shairport-sync and
go-librespot (with `zeroconf_backend: avahi`; librespot announces itself);
avahi needs a dbus system bus. Each daemon runs in its own container of this image, as
`app`, sharing two folders.

- dbus: `dbus-daemon --nofork --nopidfile --config-file=/config/dbus.conf`,
  with `/run/dbus` and your `dbus.conf` mounted.
- avahi: `avahi-daemon --no-drop-root --no-chroot -f
/config/avahi-daemon.conf`, with `/run/dbus`, `/run/avahi-daemon` and your
  `avahi-daemon.conf` mounted.
- snapserver: the image's command, `snapserver -c /app/snapserver.conf`,
  with `/run/dbus`, `/run/avahi-daemon` and your `snapserver.conf` mounted.

- `dbus.conf`: a system bus listening on
  `unix:path=/run/dbus/system_bus_socket` that lets `app` own
  `org.freedesktop.Avahi` (the stock policy wants the `avahi` user).
- Spotify Connect and AirPlay announce themselves with multicast mDNS: the
  containers need the host's network (`--network host`, `hostNetwork`).
- librespot (`/usr/bin/librespot`, Alpine's package) is snapserver's
  `librespot` source type: `source = librespot:///usr/bin/librespot?name=...`.
- go-librespot (`/usr/bin/go-librespot`, built from source: Alpine doesn't
  package it) is a `process` source of snapserver that writes its audio to
  stdout (`audio_backend: pipe`, `audio_output_pipe: /dev/stdout`, 44100:16:2).
  It reads `config.yml` in its `--config_dir`, which must be writable (state,
  lockfile). snapserver's `meta_go-librespot.py` control script (python3,
  requests and websocket-client are in the image) gets the track's metadata
  from go-librespot's API server: snapcast's
  [go-librespot documentation](https://github.com/badaix/snapcast/blob/develop/doc/configuration.md#go-librespot).
- shairport-sync reads `/etc/shairport-sync.conf`: mount one to fix its UDP
  ports (`udp_port_base`, `udp_port_range`).
- snapweb (snapserver's web interface, Alpine's `snapweb`) is in
  `/usr/share/snapweb/`: set `doc_root` to it in the `[http]` section of
  `snapserver.conf`.
- Built for amd64 and arm64 only (`platforms.txt`): Alpine has no armv7
  snapweb.
