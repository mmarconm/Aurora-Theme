"""Small procedural, non-interactive modeling lessons for native toolbar buttons."""
from pathlib import Path
from html import unescape
import re
import runpy
from math import cos, sin, pi

from PySide import QtCore, QtGui, QtWidgets as W

Qt = QtCore.Qt
LESSONS = {
    "PartDesign_Fillet": ("fillet", "Select edges on the body and set the rounding radius."),
    "Part_Fillet": ("fillet", "Select edges and set the rounding radius."),
    "PartDesign_Chamfer": ("chamfer", "Select edges on the body and set the bevel size."),
    "Part_Chamfer": ("chamfer", "Select edges and set the bevel size."),
    "PartDesign_Pad": ("pad", "Select a closed sketch and set the pad length."),
    "Part_Extrude": ("pad", "Select a profile and set the extrusion direction and length."),
    "PartDesign_Pocket": ("pocket", "Select a sketch on the body and set the cut depth."),
    "PartDesign_Hole": ("hole", "Select a sketch containing a circle and set the hole diameter."),
    "PartDesign_LinearPattern": ("pattern", "Select a feature, then set direction, length and occurrences."),
    "PartDesign_Mirrored": ("mirror", "Select a feature and the plane to mirror it across."),
    "Part_Mirror": ("mirror", "Select an object and choose the mirror plane."),
    "PartDesign_Revolution": ("turn", "Select a closed sketch, then set the axis and angle."),
    "Part_Revolve": ("turn", "Select a profile and specify the axis of rotation."),
    "Part_Box": ("box", "Create a box, then edit Length, Width and Height in Data."),
    "Part_Cylinder": ("cylinder", "Create a cylinder, then set Radius and Height in Data."),
    "Part_Cut": ("cut", "Select the base first, then Ctrl-select the cutting solid."),
    "Part_Fuse": ("fuse", "Select overlapping solids to combine their volumes."),
    "Part_Common": ("common", "Select overlapping solids to keep their shared volume."),
}


ROOT = Path(__file__).parent
SCENES = runpy.run_path(str(ROOT / "catalog.py"))["SCENES"]
draw_scene = runpy.run_path(str(ROOT / "scenes.py"))["draw"]
BUILTIN = {kind for kind, _ in LESSONS.values()}
LESSONS.update({key: (kind, "") for key, kind in SCENES.items()})


def resolve(button, action):
    """FreeCAD puts the active child's ID at the end of a split button tip."""
    raw = button.toolTip() or (action.toolTip() if action else "")
    match = re.search(r"<i>([\w.-]+)(?: \([\w.-]+:\d+\))?</i>\s*</p>\s*$", raw)
    parent = action.objectName() if action else ""
    name = match[1] if match else parent
    if name.startswith("SurfaceOffset_") or parent.startswith("SurfaceOffset_"):
        return None
    if not match and name not in LESSONS:
        return None  # Preserve custom widgets and extension-owned help.
    title = action.text().replace("&", "") if action else ""
    shortcut = action.shortcut().toString() if action else ""
    if shortcut:
        title += "    " + shortcut
    note = action.statusTip() if action else ""
    if match:
        header = re.search(r"<b>(.*?)</b>(.*?)</p>", raw, re.S)
        if header:
            title = unescape(header[1] + header[2])
            body = raw[header.end():match.start()]
            note = " ".join(unescape(re.sub(r"<[^>]+>", " ", body)).split()) or note
    if not title.strip():
        return None
    kind, hint = LESSONS.get(name, ("command", ""))
    if kind == "command" and (not note or button.icon().isNull()):
        return None
    return kind, hint or note, title, name


class Lesson(W.QWidget):
    def __init__(self, parent, kind, icon=None):
        super().__init__(parent)
        self.kind = kind
        self.icon = icon
        self.setFixedSize(244, 94)
        self.clock = QtCore.QElapsedTimer()
        self.clock.start()
        self.animation = QtCore.QTimer(self)
        self.animation.timeout.connect(self.update)
        self.animation.start(65)

    def paintEvent(self, event):
        painter = QtGui.QPainter(self)
        painter.fillRect(self.rect(), QtGui.QColor("#1c1e22"))
        painter.scale(2, 2)
        t = min(1, max(0, (self.clock.elapsed() % 3000 - 350) / 1650))
        t = 0.06 + 0.94*t*t*(3-2*t)
        kind = self.kind
        edge = QtGui.QColor("#0c1016")
        mint = ("#a0f4dd", "#56bfa9", "#297c77")
        grey = ("#e1edf3", "#9cacbf", "#60748b")
        copper = ("#ffd29d", "#d88d51", "#9a542d")

        def face(points, color):
            painter.setPen(QtGui.QPen(edge, 0))
            painter.setBrush(QtGui.QColor(color))
            painter.drawPolygon(QtGui.QPolygon([QtCore.QPoint(round(x), round(y)) for x, y in points]))

        def box(x, y, w, h, colors):
            top = [(x-w, y), (x, y-w/2), (x+w, y), (x, y+w/2)]
            a, b, c, d = top
            if h:
                face([a, d, (d[0], d[1]+h), (x-w, y+h)], colors[1])
                face([d, c, (x+w, y+h), (d[0], d[1]+h)], colors[2])
            face(top, colors[0])

        def cylinder(x, y, r, h, angle):
            def point(a, dy=0):
                return (x+r*cos(a), y+r*sin(a)/2+dy)
            arc = [point(angle*i/24) for i in range(25)]
            face(arc+[(x,y)], mint[0])
            if angle < 2*pi:
                face([(x,y), arc[-1], point(angle,h), (x,y+h)], mint[2])
            for i in range(24):
                a, b = angle*i/24, angle*(i+1)/24
                if sin(a) >= 0:
                    face([point(a), point(b), point(b,h), point(a,h)], mint[1 if a>1.4 else 2])

        try:
            if kind not in BUILTIN:
                draw_scene(painter, kind, t, self.icon)
                return
            face([(54,22),(62,22),(62,19),(68,24),(62,29),(62,26),(54,26)], "#d1e4e4")
            if kind in ("fillet", "chamfer"):
                for x, radius in ((10, 0), (78, 19*t)):
                    face([(x,36),(x,10),(x+34,10),(x+34,36)], grey[1])
                    edge_points = [(x+34-radius,10),(x+34,10+radius)]
                    if kind == "fillet":
                        edge_points = [(x+34-radius+radius*sin(i*pi/16),
                                        10+radius-radius*cos(i*pi/16)) for i in range(9)]
                    face(edge_points+[(x+34,10)], "#1c1e22")
                    painter.setPen(QtGui.QPen(QtGui.QColor(mint[0]), 2))
                    painter.drawPolyline(QtGui.QPolygon([QtCore.QPoint(round(a),round(b))
                                                        for a,b in edge_points]))
            elif kind in ("pad", "box"):
                box(26, 28, 18, 0, grey)
                box(94, 30-16*t, 18, 16*t, mint)
            elif kind in ("turn", "cylinder"):
                if kind == "turn":
                    face([(23,10),(37,10),(37,34),(23,34)], grey[0])
                    painter.setPen(QtGui.QColor("#7cdbbc"))
                    painter.drawLine(22,5,22,39)
                else:
                    painter.setBrush(QtGui.QColor(grey[0]))
                    painter.drawEllipse(11, 20, 30, 14)
                h = 20 if kind=="turn" else 20*t
                cylinder(94, 33-h, 15, h, 2*pi*max(0.02,t) if kind=="turn" else 2*pi)
            elif kind in ("pocket","hole"):
                for x in (26,94):
                    box(x, 18, 20, 11, grey)
                    r = 8 if x == 26 else 8*t
                    color = copper[0] if x == 26 else "#433025"
                    if kind == "hole":
                        painter.setBrush(QtGui.QColor(color))
                        painter.drawEllipse(QtCore.QRectF(x-r,18-r/2,2*r,r))
                    else:
                        face([(x-r,18),(x,18-r/2),(x+r,18),(x,18+r/2)], color)
            elif kind in ("mirror", "pattern"):
                box(25,18,10,10,grey)
                box(80,18,7,10,grey)
                if kind == "mirror":
                    painter.setPen(QtGui.QColor("#e9b777"))
                    painter.drawLine(94,6,94,40)
                    box(80+28*t,18,7,10,mint)
                else:
                    for i in (1,2):
                        box(80+16*i*t,18,7,10,mint)
            else:
                # Plan view of two overlapping rectangular solids.
                def block(x,y,w,h,color):
                    face([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],color)
                block(8,10,25,21,grey[1])
                block(21,18,24,20,copper[0])
                if t < 0.55:
                    block(75,10,25,21,grey[1])
                    block(96-14*t,18,24,20,copper[0])
                elif kind == "common":
                    block(88,18,12,13,mint[0])
                elif kind == "cut":
                    face([(75,10),(100,10),(100,18),(88,18),(88,31),(75,31)],mint[0])
                else:
                    face([(75,10),(100,10),(100,18),(112,18),(112,38),(88,38),(88,31),(75,31)],mint[0])
        finally:
            painter.end()


class Previews(QtCore.QObject):
    def __init__(self, owner):
        super().__init__(owner)
        self.owner = owner
        self.app = W.QApplication.instance()
        self.card = self.button = None
        self.app.installEventFilter(self)

    def eventFilter(self, obj, event):
        kind = event.type()
        if self.card is not None and (
            (obj is self.button and kind in (QtCore.QEvent.Leave, QtCore.QEvent.Hide))
            or kind in (QtCore.QEvent.MouseButtonPress, QtCore.QEvent.KeyPress,
                        QtCore.QEvent.ApplicationDeactivate, QtCore.QEvent.Wheel)):
            self.dismiss()
        if kind != QtCore.QEvent.ToolTip or not isinstance(obj, W.QToolButton):
            return False
        if not isinstance(obj.parentWidget(), W.QToolBar):
            return False
        action = obj.defaultAction()
        if not self.owner.active() or not self.owner.current("Animated"):
            return False
        lesson = resolve(obj, action)
        if not lesson:
            return False
        if self.button is not obj or self.current != lesson:
            self.show_card(obj, lesson)
        return self.card is not None

    def show_card(self, button, lesson, media=None):
        self.dismiss()
        W.QToolTip.hideText()
        self.button = button
        self.current = lesson
        card = W.QFrame(self.owner.window, Qt.ToolTip | Qt.FramelessWindowHint)
        self.card = card
        card.setObjectName("AuroraTip")
        card.setAttribute(Qt.WA_TransparentForMouseEvents)
        card.setAttribute(Qt.WA_ShowWithoutActivating)
        layout = W.QVBoxLayout(card)
        title = W.QLabel()
        title.setTextFormat(Qt.PlainText)
        title.setText(lesson[2])
        title.setFixedWidth(244)
        title.setWordWrap(True)
        title.setObjectName("AuroraHeading")
        layout.addWidget(title)
        layout.addWidget(media or Lesson(card, lesson[0], button.icon()))
        note = W.QLabel()
        note.setTextFormat(Qt.PlainText)
        note.setText(lesson[1])
        note.setFixedWidth(244)
        note.setWordWrap(True)
        layout.addWidget(note)
        if not button.isEnabled():
            disabled = W.QLabel("Currently unavailable")
            layout.addWidget(disabled)
        command = W.QLabel()
        command.setTextFormat(Qt.PlainText)
        command.setText(lesson[3])
        command.setStyleSheet("QLabel { color: #a2b6bf; font-size: 11px; }")
        command.setFixedWidth(244)
        command.setWordWrap(True)
        layout.addWidget(command)
        card.adjustSize()
        limits = button.screen().availableGeometry()
        if card.height() > limits.height() or card.width() > limits.width():
            self.dismiss()
            return False
        pos = button.mapToGlobal(QtCore.QPoint(0,0))
        x = min(pos.x(), limits.right()-card.width()+1)
        y = pos.y()+button.height()+5
        if y+card.height() > limits.bottom():
            y = pos.y()-card.height()-5
        card.move(max(limits.left(),x),max(limits.top(),y))
        card.show()
        return True

    def dismiss(self):
        card, self.card, self.button = self.card, None, None
        if card:
            card.hide()
            card.deleteLater()

    def stop(self):
        self.app.removeEventFilter(self)
        self.dismiss()
