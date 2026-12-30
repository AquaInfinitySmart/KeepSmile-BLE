import voluptuous as vol
from homeassistant import config_entries
from homeassistant.components.bluetooth import async_discovered_service_info

from .protocol import model_for


class KsConfigFlow(config_entries.ConfigFlow, domain="ks_lights"):
    VERSION = 1

    def __init__(self):
        self._found = {}

    async def async_step_bluetooth(self, info):
        await self.async_set_unique_id(info.address)
        self._abort_if_unique_id_configured()
        if not model_for(info.name):
            return self.async_abort(reason="not_supported")
        self._found = {info.address: info.name}
        self.context["title_placeholders"] = {"name": info.name}
        return await self.async_step_user()

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            address = user_input["address"]
            await self.async_set_unique_id(address, raise_on_progress=False)
            self._abort_if_unique_id_configured()
            name = self._found[address]
            return self.async_create_entry(
                title=name, data={"address": address, "name": name})
        if not self._found:
            taken = self._async_current_ids()
            self._found = {
                i.address: i.name
                for i in async_discovered_service_info(self.hass)
                if model_for(i.name) and i.address not in taken}
        if not self._found:
            return self.async_abort(reason="no_devices_found")
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required("address"): vol.In(self._found)}))
