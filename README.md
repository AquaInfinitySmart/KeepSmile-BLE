# KS Lights for Home Assistant (experimental)

Local Bluetooth control for lights used with the Keepsmile app.

Install: copy `custom_components/ks_lights` into your Home Assistant `config/custom_components`, then restart.

| Model | Support | Evidence |
|---|---|---|
| KS04- | colour, brightness, 1 effect | real bulb |
| KS02, KS03~, KS05, KS08-KS13, KS16, KS17 | as captured | fake light only |
| KS03- | colour, brightness, 1 effect | assumed same as KS04- |
| KS04~, KS14, KS15 | colour | predicted from app code |
| KS01 | on/off | predicted |
| KS07 | none | no data |

Not included: timers, schedules, sounds, mic rhythm, effect speed, KS05 downlight temperature.
Before publishing, replace YOUR_NAME in manifest.json.
