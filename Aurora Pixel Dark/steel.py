"""Render the pixel catalog with a restrained steel ramp and original silhouettes."""
import re
from functools import lru_cache

from PySide import QtCore, QtGui


@lru_cache(maxsize=256)
def tone(rgb):
    r, g, b = bytes.fromhex(rgb.decode("ascii"))
    light = (3 * r + 6 * g + b) // 10
    if light < 44:
        return b"000000"
    # Keep additive and subtractive shapes distinct even at rest.
    if g - r > 55 and g >= b:
        return b"557878" if light < 120 else b"9abeb9"
    if r - b > 80 and r > g:
        return b"906e58" if light < 135 else b"cfb29c"
    if light < 91:
        return b"536069"
    if light < 135:
        return b"7d8c94"
    if light < 185:
        return b"a9b7bc"
    if light < 224:
        return b"c8cfd1"
    return b"e5e7e6"


@lru_cache(maxsize=256)
def disabled_tone(rgb):
    # Preserve dark outlines and separate the faces even on graphite keys.
    r, g, b = bytes.fromhex(rgb.decode("ascii"))
    light = (3*r + 6*g + b) // 10
    if light < 44:
        return b"15191e"
    shade = 76 + light * 88 // 255
    return bytes((shade, shade+5, shade+9)).hex().encode("ascii")


def render(source, palette):
    svg = re.sub(rb'fill="#([0-9a-fA-F]{6})"', lambda m: b'fill="#' + palette(m[1]) + b'"',
                 source)
    pixmap = QtGui.QPixmap()
    pixmap.loadFromData(svg, "SVG")
    return pixmap


def icon_for(path, steel=True):
    source = path.read_bytes()
    original = QtGui.QIcon(str(path))
    muted = render(source, disabled_tone)
    normal = render(source, tone) if steel else None
    if muted.isNull() or (steel and normal.isNull()):
        return original
    icon = QtGui.QIcon()
    pixels = original.pixmap(20, 20) if path.stem.startswith("SurfaceOffset") else None
    for size in (16, 20, 24, 32, 40, 48, 64):
        active = (pixels.scaled(size, size, QtCore.Qt.KeepAspectRatio, QtCore.Qt.FastTransformation)
                  if pixels is not None else original.pixmap(size, size))
        idle = normal.scaled(size, size, QtCore.Qt.KeepAspectRatio,
                             QtCore.Qt.FastTransformation) if steel else active
        icon.addPixmap(idle, QtGui.QIcon.Normal)
        icon.addPixmap(muted.scaled(size, size, QtCore.Qt.KeepAspectRatio,
                                    QtCore.Qt.FastTransformation), QtGui.QIcon.Disabled)
        icon.addPixmap(active, QtGui.QIcon.Active)
    return icon
