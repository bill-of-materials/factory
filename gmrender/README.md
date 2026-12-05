# gmrender

[gmrender-resurrect](https://github.com/hzeller/gmrender-resurrect)
(`gmediarender`), a UPnP/DLNA media renderer: controllers (Feishin,
Symfonium, BubbleUPnP, Home Assistant...) find it on the network and send it
a stream URL, which it fetches and plays through GStreamer. The image has
GStreamer's decoders (plugins base, good, bad, libav: FLAC, MP3, AAC, ALAC,
Opus, Vorbis) and HTTPS (glib-networking, CA certificates).

Runs as `app`. The command is yours; for example, into a FIFO read by
snapserver:

```sh
gmediarender \
  --friendly-name "Living room" \
  --uuid <a fixed UUID: controllers remember the renderer by it> \
  --port 49494 \
  --interface-name eth0 \
  --logfile stdout \
  --gstout-audiopipe 'audioconvert ! audioresample ! audio/x-raw,format=S16LE,rate=44100,channels=2 ! filesink location=/run/snapcast/fifo/dlna-snapfifo'
```

- Discovery is SSDP, multicast on UDP 1900: run it on the host's network.
  `--interface-name` picks the interface it announces (not a VPN's or a
  CNI's); `--port` (49152-65535) fixes its HTTP port, for the firewall.
- GStreamer keeps its plugin registry in `$HOME/.cache`: give `HOME` a
  writable folder (`/tmp`).
- `--list-outputs` lists the output modules (`gst`), `gst-inspect-1.0` the
  GStreamer elements.
