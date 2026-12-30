import asyncio

from bleak_retry_connector import BleakClientWithServiceCache, establish_connection
from homeassistant.components import bluetooth
from homeassistant.components.light import (
    ATTR_BRIGHTNESS, ATTR_COLOR_TEMP_KELVIN, ATTR_EFFECT, ATTR_RGB_COLOR,
    ATTR_RGBW_COLOR, ColorMode, LightEntity, LightEntityFeature)
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import CONNECTION_BLUETOOTH, DeviceInfo
from homeassistant.helpers.restore_state import RestoreEntity

from . import protocol

MODES = {"sce": ColorMode.RGB, "rgb": ColorMode.RGB, "rgbw": ColorMode.RGBW,
         "cct": ColorMode.COLOR_TEMP, "stars": ColorMode.BRIGHTNESS,
         "outdoor": ColorMode.BRIGHTNESS, "onoff": ColorMode.ONOFF}
WARM_K, COOL_K = 2700, 6500  # assumed range


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([KsLight(entry.data["address"], entry.data["name"])])


class KsLight(LightEntity, RestoreEntity):
    _attr_has_entity_name = True
    _attr_name = None
    _attr_assumed_state = True
    _attr_should_poll = False
    _attr_min_color_temp_kelvin = WARM_K
    _attr_max_color_temp_kelvin = COOL_K

    def __init__(self, address, name):
        self._address = address
        self._model = protocol.model_for(name)
        self._lock = asyncio.Lock()
        mode = MODES[self._model.family]
        self._attr_color_mode = mode
        self._attr_supported_color_modes = {mode}
        self._attr_unique_id = address
        self._attr_device_info = DeviceInfo(
            connections={(CONNECTION_BLUETOOTH, address)}, name=name)
        self._attr_is_on = False
        self._attr_brightness = 255
        self._attr_rgb_color = (255, 255, 255)
        self._attr_rgbw_color = (255, 255, 255, 0)
        self._attr_color_temp_kelvin = 4000
        if self._model.scenes:
            self._attr_supported_features = LightEntityFeature.EFFECT
            self._attr_effect_list = [
                f"Effect {n + 1}" for n in range(self._model.scenes)]

    async def async_added_to_hass(self):
        if not (last := await self.async_get_last_state()):
            return
        self._attr_is_on = last.state == "on"
        for key in ("brightness", "rgb_color", "rgbw_color", "color_temp_kelvin"):
            if (value := last.attributes.get(key)) is not None:
                setattr(self, f"_attr_{key}", value)

    async def _send(self, packets):
        async with self._lock:
            device = bluetooth.async_ble_device_from_address(
                self.hass, self._address, connectable=True)
            if not device:
                raise HomeAssistantError("Light is out of Bluetooth range")
            client = await establish_connection(
                BleakClientWithServiceCache, device, self._address)
            try:
                for uuid in protocol.WRITE_UUIDS:
                    if char := client.services.get_characteristic(uuid):
                        break
                else:
                    raise HomeAssistantError("No known write characteristic")
                for packet in packets:
                    await client.write_gatt_char(char, packet, response=False)
                    await asyncio.sleep(0.1)
            finally:
                await client.disconnect()

    async def async_turn_on(self, **kwargs):
        m = self._model
        packets = protocol.power(m, True)
        bright = kwargs.get(ATTR_BRIGHTNESS, self._attr_brightness)
        level = max(1, round(bright * 100 / 255))
        effect = kwargs.get(ATTR_EFFECT)
        color = kwargs.get(ATTR_RGB_COLOR, self._attr_rgb_color)
        rgbw = kwargs.get(ATTR_RGBW_COLOR, self._attr_rgbw_color)
        kelvin = kwargs.get(ATTR_COLOR_TEMP_KELVIN, self._attr_color_temp_kelvin)
        changed = {ATTR_BRIGHTNESS, ATTR_RGB_COLOR, ATTR_RGBW_COLOR,
                   ATTR_COLOR_TEMP_KELVIN} & set(kwargs)
        if effect:
            packets += protocol.scene(m, self._attr_effect_list.index(effect), level)
        elif changed:
            if m.family in ("sce", "rgb"):
                packets += protocol.rgb(m, *color, level)
            elif m.family == "rgbw":
                packets += protocol.rgb(m, *rgbw[:3], level, rgbw[3])
            elif m.family == "cct":
                cool = round(255 * (kelvin - WARM_K) / (COOL_K - WARM_K))
                packets += protocol.cct(255 - cool, cool, level)
            else:
                packets += protocol.brightness(m, level)
        await self._send(packets)
        self._attr_is_on = True
        self._attr_brightness = bright
        self._attr_rgb_color = color
        self._attr_rgbw_color = rgbw
        self._attr_color_temp_kelvin = kelvin
        if effect or changed:
            self._attr_effect = effect
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs):
        await self._send(protocol.power(self._model, False))
        self._attr_is_on = False
        self.async_write_ha_state()
