"""bolovaat: small on-device speech-to-text with voice activity detection."""

__version__ = "0.0.1"

SAMPLE_RATE = 16_000  # everything in this package is 16 kHz mono
FRAME = 512  # samples per detection frame: 32 ms at 16 kHz
