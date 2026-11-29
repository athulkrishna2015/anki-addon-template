"""Single source of truth for names, config keys and defaults."""

ADDON_NAME = "My Addon"
# Anki imports add-ons under the addons21 folder name (numeric AnkiWeb ID in
# production, a *_dev symlink in development). Derive it at runtime.
ADDON_PACKAGE = __name__.split(".", maxsplit=1)[0]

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
