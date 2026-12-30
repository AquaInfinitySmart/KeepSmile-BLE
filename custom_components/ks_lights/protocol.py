"""Packet formats for KS lights. No Home Assistant imports."""
from dataclasses import dataclass

WRITE_UUIDS = tuple(
    f"0000{s}-0000-1000-8000-00805f9b34fb" for s in ("ae01", "afd1", "fff3"))


@dataclass(frozen=True)
class Model:
    family: str          # sce, rgb, rgbw, cct, stars, outdoor, onoff
    scenes: int = 0      # number of effects
    zones: bool = False  # separate main light and downlight


MODELS = {
    "KS01": Model("onoff"),          # predicted, never captured
    "KS02": Model("stars", 5),
    "KS03-": Model("sce", 1),
    "KS03~": Model("rgb", 23),
    "KS04-": Model("sce", 1),        # tested on real hardware
    "KS04~": Model("rgb"),           # predicted
    "KS05": Model("rgb", 12, True),
    "KS08": Model("rgb", 6),
    "KS09": Model("rgb", 14),
    "KS10": Model("cct"),
    "KS11": Model("rgbw", 23, True),
    "KS12": Model("rgb", 10),
    "KS13": Model("cct"),
    "KS14": Model("rgb", 23),        # predicted
    "KS15": Model("rgb", 23),        # predicted
    "KS16": Model("cct", 4),
    "KS17": Model("outdoor", 3),
}


def model_for(name):
    name = name or ""
    return MODELS.get(name[:5]) or MODELS.get(name[:4])


def hx(text):
    return bytes.fromhex(text)


def power(model, on):
    f = model.family
    if f == "sce":
        return [hx("7E0404F00101FF00EF" if on else "7E0404100100FF00EF")]
    if f in ("stars", "onoff"):
        return [hx("ACF000CA" if on else "AC0F00CA")]
    if f == "outdoor":
        return [hx("5B00F000B5" if on else "5B000F00B5")]
    state = "F0" if on else "0F"
    zones = ("01", "02") if model.zones else ("00",)
    return [hx(f"5B{state}{z}B5") for z in zones]


def rgb(model, r, g, b, level, white=0):
    """level is 1-100."""
    if model.family == "sce":
        return [bytes([0x7E, 7, 5, 3, r, g, b, 0, 0xEF]),
                bytes([0x7E, 4, 1, level, 255, 255, 255, 0, 0xEF])]
    if model.family == "rgbw":
        return [bytes([0x5A, 0, 0, r, g, b, white, level, 0, 0xA5])]
    extra = 0x32 if model is MODELS["KS09"] else 0
    return [bytes([0x5A, 0, 1, r, g, b, 0, level, extra, 0xA5])]


def cct(warm, cool, level):
    return [bytes([0x5A, 2, warm, cool, level, 0, 0xA5])]


def brightness(model, level, effect=0):
    """Brightness for models with no colour."""
    if model.family == "outdoor":
        return [bytes([0x5A, 0, level, 0, 0xA5])]
    if model.family == "stars":
        return [bytes([0xCB, effect + 1, 0, 0, level, 0x32, 0, 0, 0, 0, 0xBC])]
    return []


def scene(model, index, level):
    f = model.family
    if f == "sce":
        return [bytes([0x7E, 5, 3, 0x80 + index, 3, 255, 255, 0, 0xEF])]
    if f == "outdoor":
        return [bytes([0x5C, 0, index + 1, 0, 0xC5])]
    if f == "stars":
        return brightness(model, level, index)
    if f == "cct":
        return [bytes([0x5D, index + 1] + [255] * 7 + [0xD5])]
    return [bytes([0x5C, 0, 0x80 + index, 0x32, level, 0, 0xC5])]
