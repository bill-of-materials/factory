# soloist

What [Spotify Soloist](https://github.com/spotify/soloist), Spotify's
headless Spotify Connect client, needs to run on Linux: glibc (Debian 13),
`libatomic1`, `libpipewire`, and a PipeWire server with WirePlumber to play
into. **Soloist itself is not in the image**: "Do not redistribute Spotify
Soloist archives or binaries directly". `soloist-entrypoint` downloads it
from Spotify at each start, which also keeps it current (builds expire 90
days after they are built).

Everything runs as `app`. Three containers of this image, sharing a
runtime folder (`XDG_RUNTIME_DIR`, where PipeWire's socket `pipewire-0`
is):

- pipewire: `pipewire -c <your pipewire.conf>`. The configuration is yours:
  where the sound goes (for example `libpipewire-module-pipe-tunnel` into a
  FIFO), the clock rate. Leave `libpipewire-module-rt` out: it needs
  privileges.
- wireplumber: `wireplumber`, once `pipewire-0` exists, with your
  configuration in `$XDG_CONFIG_HOME/wireplumber/wireplumber.conf.d/`. In a
  container: `support.dbus`, `hardware.audio`, `hardware.bluetooth` and
  `hardware.video-capture` disabled in the `main` profile.
- soloist: the image's command, `soloist-entrypoint [soloist options]`, with
  `PIPEWIRE_RUNTIME_DIR` on the runtime folder, for example
  `--audio-device <node name>`.

`soloist-entrypoint`:

| variable              | what                                                                         |
| --------------------- | ---------------------------------------------------------------------------- |
| `SOLOIST_API_KEY`     | required: a Soloist API key from Spotify for Developers                      |
| `SOLOIST_DEVICE_NAME` | the Spotify Connect name; default `Soloist`                                  |
| `SOLOIST_DATA_DIR`    | session, stored key, downloaded binary; default `/data`. Keep it             |
| `SOLOIST_CACHE_DIR`   | audio cache; default `/tmp/soloist-cache`                                    |
| `SOLOIST_WS`          | optional address of Soloist's WebSocket API (`--ws`); keep it on loopback    |
| `SOLOIST_URL`         | optional archive URL; default the build of the machine (`x86_64`, `arm64`)   |

At each start it downloads the archive, swaps the binary in only once
complete (a failed or cut download starts the previous one), stores the key
with `soloist setup-api-key` from stdin (never on a command line), then
runs Soloist with the device name, the data and cache folders and its own
arguments.

Soloist needs the host's network for Spotify Connect's mDNS discovery.

Variables inspired by
[mo-foss/soloist-container](https://github.com/mo-foss/soloist-container).
Built for amd64 and arm64 (`platforms.txt`).
