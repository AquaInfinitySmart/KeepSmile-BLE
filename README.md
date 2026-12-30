# KS lights (Keepsmile app, `com.youzda.smartlight`)

## Files
- `ks04_bulb.py`: controls the KS04 bulb (`pip install bleak`). Power and colour worked on the real bulb. The later `list` and `tour` additions have not been reported as tested.
- `ks_fake_light.ino`: Arduino UNO R4 WiFi fake light. Worked as `KS13-TEST`. Set `NAME` to change model.

## Models
| Prefix | Menu name | Service / write | Status |
|---|---|---|---|
| KS01 | Wake light | AE00 / AE01 | Partly captured (fake): schedule only |
| KS02 | Stars light | AE00 / AE01 | Captured (fake) |
| KS03- / KS03~ | Strip light, Car light | FFF0 / FFF3, AFD0 / AFD1 | KS03~ captured (fake) |
| KS04 | Led bulb | FFF0 / FFF3 (KS04~: AE00 / AE01) | KS04- confirmed (real) |
| KS05 | Floor lamp | AE00 / AE01 | Captured (fake) |
| KS07 | Ceiling light (not in menu) | AE00 / AE01 | Not testable (no tile) |
| KS08 | Flood lamp | AE00 / AE01 | Captured (fake) |
| KS09 | Magic Ball light | AE00 / AE01 | Captured (fake) |
| KS10 | Ceiling light (CCT) | AE00 / AE01 | Captured (fake) |
| KS11 | Ceiling light (RGB+CW) | AE00 / AE01 | Captured (fake) |
| KS12 | Swimming light | AE00 / AE01 | Captured (fake) |
| KS13 | Bulb (CCT) | AE00 / AE01 | Captured (fake) |
| KS14~ | Colorful LED strip | AFD0 / AFD1 | Failed: connects, no writes // Inferred on HA Integration |
| KS15~ | Corner lamp | AFD0 / AFD1 | Failed: does not pair // Inferred on HA Integration |
| KS16 | Tunable LED strip | AE00 / AE01 | Captured (fake) |
| KS17 | Outdoor Lights | AE00 / AE01 | Captured (fake) |

## KS04 (bytes are hex)
| Action | Bytes |
|---|---|
| On / Off | `7E0404F00101FF00EF` / `7E0404100100FF00EF` |
| Colour | `7E070503 RR GG BB 00EF` |
| Brightness (1-100) | `7E0401 BB FFFFFF00EF` |
| Speed (from app code and capture) | `7E0402 SS FFFFFF00EF` |
| Scene (only 80 worked) | `7E0503 ID 03FFFF00EF` |
| Clock | `7E0783 HH MM SS DD FFEF` |

## KS03~
| Action | Bytes |
|---|---|
| On / Off | `5BF000B5` / `5B0F00B5` |
| Colour | `5A0001 RR GG BB 00 LL 00A5` |
| Scene (80-96) | `5C00 ID SS LL 00C5` (SS/LL: likely speed, brightness) |
| Rhythm presets 1-4 | `5A0AF0 0N 01A5` |
| Device mic rhythm | `5A0A0F0201A5` |

## KS13
| Action | Bytes |
|---|---|
| On / Off | `5BF000B5` / `5B0F00B5` |
| White | `5A02 WW CC BB 00A5` (warm, cool, brightness) |

## Unconfirmed
- `5F0100F5`: sent on connect, purpose unknown.
- `F601006F`: sent around timer use, possibly a request for saved timers.

## Open issues
- After the KS13 sketch, changing the name to `KS01-` or `KS01~` still broadcasts as KS13. Cause not investigated.
- Timers are not decoded.

## Captures from KSxx.txt (all fake light; AA BB etc. are variable bytes)
### Shared
- `5C00 ID SS LL 00C5`: scene, speed, brightness (KS03~, KS05, KS08, KS09, KS11, KS12)
- `5A0001 RR GG BB 00 LL 00A5`: colour (KS05, KS08, KS12)
- `5A02 WW CC BB 00A5`: warm, cool, brightness (KS10, KS13, KS16)
- `5BF000B5` / `5B0F00B5`: on / off. KS08 capture comments say the reverse; recheck.
- `5BF001B5` / `5B0F01B5`: RGB/night light; `..02..`: downlight (KS05, KS11)
- `8D0100D8`: sent on connect by KS08, KS09 (purpose unknown)

### KS01
- Clock: `A000 YY MM DD hh mm ss WD 000A` (WD: Monday=1)
- Schedule (partly decoded): `AE01017FFF0032003209000009010001F0010FEA` (Monday).
  The changed day byte is `01` Monday, `40` Sunday. The Sunday line was cut off by one character.

### KS02
- `CB PP SN VOL BR SPD 00000000BC`: preset, sound, volume, brightness, probably speed
- `FCF000CF` / `FC0F00CF`: star on / off; `FBF000BF` / `FB0F00BF`: nebula on / off
- `ACF000CA` / `AC0F00CA`: power on / off
- `ADF0 HH MM 00000000DA`: countdown timer; `AD0F...DA`: likely cancel

### KS05
- `5A0002 000000 TT LL 00A5`: temperature (affects downlight)
- `5DF0 HH MM 00000000D5`: likely countdown timer; `5D0F...D5`: likely cancel

### KS08
- `5A0002 RR GG BB 0000A5`: white temperature, sent as a tinted white

### KS09
- `5A0001 RR GG BB 00 LL XX A5`: colour, brightness, unknown slider
- `5A0AF00N01A5`: mic presets 1-4

### KS11
- `5A0000 RR GG BB WW LL 00A5`: colour, white channel, brightness

### KS16
- `5D0N FFFFFFFFFFFF D5`: scene N (1-4)

### KS17
- `5B00F000B5` / `5B000F00B5`: on / off
- `5A00 LL SS A5`: brightness, speed
- `5C000N00C5`: mode (1 constant, 2 flash, 3 breath)
