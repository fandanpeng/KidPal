---
name: kidpal-nvs-ops
description: Inspect and surgically patch the KidPal ESP32-S3 NVS partition — correct page/entry layout and the ACTIVE-page magic false-positive that made a patch silently no-op. Use when reading or patching NVS entries (websocket url/token), or when a device log shows the ignoring stored websocket protocol version warning and you need to know what it means.
---

# KidPal NVS Ops

## Partition
- NVS at flash offset **`0x9000`**, size **`0x4000`** (16 KB = 4 pages of 4096).
- Read/flash with esptool (see [[kidpal-idf-env]]):
  `"$IDFPY" -m esptool --chip esp32s3 --port COM5 read_flash 0x9000 0x4000 nvs.bin`

## Page & entry layout (verified by byte-level dump)
- **ACTIVE page: first byte `0xfe`** (state word `0xfffffffe` little-endian → bytes `fe ff ff ff`).
  - ⚠️ **FALSE-POSITIVE LESSON:** an earlier patch script gated on `state[:2] == b"\xfe\x83"`. Real bytes are `\xfe\xff`, which never matches → every page skipped → **patch silently did nothing** while logs implied success. Always gate on `data[base] == 0xfe`, and **verify the patch landed by re-reading** (don't trust the script's own "patched" print).
- Entries start at `base + 64` (32-byte page header + 32-byte bitmap), each **32 bytes**, up to 126/page.
- Entry layout: `[0]=ns_idx [1]=type [2]=span [3]=chunk [4:8]=CRC32 [8:24]=key(16B) [24:32]=data(8B)`.
- Namespace declaration entry: `type==0x01`, `ns_idx==0`, key = namespace name; its data byte assigns the namespace index (e.g. `websocket` → ns 2).
- Type codes: `0x14`=i32 (what `nvs_get_i32` / `Settings::GetInt` reads), `0x21`=string (blob-like, spans multiple entries), `0x01`=u8/namespace.

## websocket namespace (the keys that matter)
`url` (string, the wss gateway) and `token` (string, device Bearer).
- A `version` key may also be present in this namespace: older provisioning wrote it, and the OTA activation response still writes every key of its `websocket` section. The firmware **ignores** it (see the next section).

## Protocol version semantics (direction-B)
- The protocol version is a **firmware constant**: `static constexpr int kProtocolVersion = 1;` in `firmware/main/protocols/websocket_protocol.h`. `OpenAudioChannel()` always connects with it, so the connection log always prints `with version: 1`; the `Protocol-Version` request header and the hello `version` field use the same constant.
- The stored NVS `version` is read only to decide whether to warn. If `Settings::GetInt("version")` returns a value that is neither 0 nor 1, the firmware logs `ignoring stored websocket protocol version` and connects normally. (`GetInt` only reads `type==0x14`, so a `version` stored as `u8` is unreadable and never triggers the warning.)
- **Troubleshooting**: that warning is harmless — audio works and there is nothing to patch. Editing the stored `version` can no longer change the protocol version. If the connection log prints a version other than 1, the device is usually not running the current firmware build (most often a build older than the pinned constant): check the firmware version first, then confirm and upgrade the firmware rather than editing NVS.
- **Why it is pinned (history)**: the direction-B gateway sends RAW opus over ws and speaks **version 1**. An earlier provisioning write put `2` into NVS; the device then parsed raw opus as a v2 binary header → garbage `payload_size` → `bad_alloc` crash (before hardening) or `WS v2 frame payload_size invalid` with **all TTS audio dropped** (after hardening). The v2/v3 frame-parsing branches are still in the code but unreachable while the constant is 1.
- Debt entry `ARQ-260906` was closed on 2026-12-12 by implementation package `261212-ws-protocol-version-pin`; it is archived at `docs/debt/tech/_archive/2026/ARQ-260906-protocol-version-pinned-constant.md`.

## Patch recipe (surgical, preserves WiFi creds)
Read live → patch only the target entry → recompute that entry's CRC → write back. CRC self-calibrates against a known-good entry: `zlib.crc32(e[8:32], zlib.crc32(e[0:4], 0xFFFFFFFF))`. Then **re-read and re-dump to confirm the patched value** before declaring done. This procedure was verified on a single-entry i32 patch only; `url` and `token` are string entries (`0x21`) that span multiple entries — do not assume the same steps apply to them unchanged.
