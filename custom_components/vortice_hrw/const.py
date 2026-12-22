"""Constants for the Vortice HRW integration."""

DOMAIN = "vortice_hrw"

DEFAULT_HOST = "10.77.99.1"
DEFAULT_PORT = 5555
DEFAULT_NODE_ID = 0x12345678

# Command terminator. Session 18 blind test (analysis/36, audit analysis/37)
# confirmed speed control with the 4-char form S<n> + backslash + "r"
# (wire bytes 5c 5c 72). The device itself sends S<n> + CR (wire 5c 72);
# that variant was never camera-verified. Default = the verified one.
CONF_PAYLOAD_FORMAT = "payload_format"
PAYLOAD_LITERAL = "literal_backslash_r"
PAYLOAD_CR = "cr"
DEFAULT_PAYLOAD_FORMAT = PAYLOAD_LITERAL
PAYLOAD_SUFFIX = {PAYLOAD_LITERAL: "\\r", PAYLOAD_CR: "\r"}

SPEED_NAMES = {
    1: "night",
    2: "quiet",
    3: "performance",
    4: "high_performance",
    5: "boost",
}

MODE_NAMES = {
    0: "recovery",
    1: "intake",
    2: "extraction",
    3: "natural_ventilation",
}
