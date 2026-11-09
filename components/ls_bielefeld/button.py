import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import button
from esphome.const import CONF_KEY

from . import CONF_LS_BIELEFELD_ID, KEYS, LSBielefeld, ls_bielefeld_ns

DEPENDENCIES = ["ls_bielefeld"]

CONF_HOLD = "hold"

LSButton = ls_bielefeld_ns.class_("LSButton", button.Button)

# Key combinations held for a while are service functions of the control unit
# (L&S manual): 1+2 for 10 s = standard mode, sun+snowflake for 10 s = emotion mode,
# snowflake+1 for 3 s = demo mode, snowflake+off = radio channel selection.
CHANNEL_KEYS = ("kanal_1", "kanal_2", "kanal_3", "kanal_4")


def _validate_combination(config):
    keys = config[CONF_KEY]
    if len(keys) < 2:
        return config
    hold_ms = config[CONF_HOLD].total_milliseconds
    if all(k in CHANNEL_KEYS for k in keys):
        if hold_ms > 8000:
            raise cv.Invalid(
                "Channel keys held together for more than 8 s come close to the 10 s "
                "that switch the control unit to standard mode - use a shorter hold."
            )
    elif hold_ms > 2000:
        raise cv.Invalid(
            "This key combination held for more than 2 s may trigger a service function of "
            "the control unit (demo mode, mode switch, radio channel) - use a shorter hold."
        )
    return config


CONFIG_SCHEMA = cv.All(button.button_schema(LSButton, icon="mdi:remote").extend(
    {
        cv.GenerateID(CONF_LS_BIELEFELD_ID): cv.use_id(LSBielefeld),
        # One key or a list of keys pressed together, e.g. [kanal_1, kanal_2]
        cv.Required(CONF_KEY): cv.All(
            cv.ensure_list(cv.enum(KEYS, lower=True)), cv.Length(min=1)
        ),
        # 0 = short press; otherwise the key is held this long (e.g. for dimming).
        cv.Optional(CONF_HOLD, default="0ms"): cv.All(
            cv.positive_time_period_milliseconds,
            cv.Range(max=cv.TimePeriod(seconds=10)),
        ),
    }
), _validate_combination)


async def to_code(config):
    var = await button.new_button(config)
    parent = await cg.get_variable(config[CONF_LS_BIELEFELD_ID])
    cg.add(var.set_parent(parent))
    mask = 0
    for key in config[CONF_KEY]:
        mask |= KEYS[key]
    cg.add(var.set_key(mask))
    cg.add(var.set_hold_ms(config[CONF_HOLD]))
