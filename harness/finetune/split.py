"""Time split for the one-person fine-tune (seconds in the source video). Fixed before any training."""
# Never trained on. "speech" = audio we drive with and compare to the real mouth; "driver" = footage whose mouth is redrawn.
HELD_OUT = {
    "en_speech": (20, 35),
    "en_driver": (48, 63),
    "es_speech": (200, 215),
    "es_driver": (228, 243),
}
MARGIN = 2  # seconds also excluded from training on each side
FPS = 25


def in_held_out(t):
    return any(a - MARGIN <= t < b + MARGIN for a, b in HELD_OUT.values())
