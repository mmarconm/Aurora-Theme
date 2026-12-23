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


def icon_for(path):
    # Work on the rendered copy only. Keep source colors available on hover.
    svg = re.sub(rb'fill="#([0-9a-fA-F]{6})"', lambda m: b'fill="#' + tone(m[1]) + b'"',
                 path.read_bytes())
    normal = QtGui.QPixmap()
    if not normal.loadFromData(svg, "SVG"):
        return QtGui.QIcon(str(path))
    # Qt's automatic disabled conversion can turn the black outlines white.
    muted = QtGui.QPixmap(normal.size())
    muted.fill(QtCore.Qt.transparent)
    painter = QtGui.QPainter(muted)
    painter.setOpacity(0.48)
    painter.drawPixmap(0, 0, normal)
    painter.end()
    icon = QtGui.QIcon()
    original = QtGui.QIcon(str(path))
    for size in (20, 24, 40, 48):
        icon.addPixmap(normal.scaled(size, size, QtCore.Qt.KeepAspectRatio,
                                     QtCore.Qt.FastTransformation), QtGui.QIcon.Normal)
        icon.addPixmap(muted.scaled(size, size, QtCore.Qt.KeepAspectRatio,
                                    QtCore.Qt.FastTransformation), QtGui.QIcon.Disabled)
        icon.addPixmap(original.pixmap(size, size), QtGui.QIcon.Active)
    return icon
