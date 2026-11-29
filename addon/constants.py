"""Single source of truth for names, config keys and defaults."""

ADDON_NAME = "My Addon"
ADDON_PACKAGE = "my_addon"

CFG_ENABLED = "enabled"
CFG_GREETING = "greeting"
CFG_MAX_ITEMS = "max_items"
CFG_DEBUG_LOGGING = "debug_logging"
CFG_AUTO_CLEAR_LOGS = "auto_clear_logs"
CFG_CONFIG_VERSION = "config_version"

DEFAULTS = {
    CFG_ENABLED: True,
    CFG_GREETING: "Hello from My Addon",
    CFG_MAX_ITEMS: 5,
    CFG_DEBUG_LOGGING: False,
    CFG_AUTO_CLEAR_LOGS: True,
    CFG_CONFIG_VERSION: 1,
}
