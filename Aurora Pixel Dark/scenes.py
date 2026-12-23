"""Pixel illustrations. Coordinates use a 122 x 47 logical canvas."""
from math import sin, cos, pi
from PySide import QtCore, QtGui

MINT, WHITE, ORANGE, DARK, BLUE = "#88ebce", "#c9d9e6", "#ffc080", "#1c1e22", "#526779"
TAU = 2*pi


def draw(p, kind, t, icon):
    def line(points, color=MINT, width=1, fill=None):
        p.setPen(QtGui.QPen(QtGui.QColor(color), width))
        pts = QtGui.QPolygon([QtCore.QPoint(round(x), round(y)) for x, y in points])
        if fill:
            p.setBrush(QtGui.QColor(fill))
            p.drawPolygon(pts)
        else:
            p.drawPolyline(pts)

    def rect(x, y, w, h, color=WHITE, fill=None):
        line([(x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y)], color, 1, fill)

    def arc(x, y, r, h=None, angle=TAU, start=0, count=48):
        if h is None:
            h = r
        return [(x+r*cos(start+angle*i/count), y+h*sin(start+angle*i/count))
                for i in range(count+1)]

    def dot(x, y, color=ORANGE):
        rect(x-1,y-1,2,2,color,color)

    def trace(points):
        for pt in points:
            dot(*pt)
        s = t*(len(points)-1)
        i = min(int(s),len(points)-2)
        end = tuple(a+(b-a)*(s-i) for a,b in zip(points[i],points[i+1]))
        line(points[:i+1]+[end],MINT,2)
        dot(*end)

    if kind == "command":
        # Identify the actual button. No simulated geometry for unknown operations.
        rect(46,8,30,30,MINT if t>.78 else BLUE,"#234845" if t>.78 else "#303843")
        icon.paint(p,QtCore.QRect(51,13,20,20))
        x,y = 96-31*t,36-11*t
        line([(x,y),(x+2,y+12),(x+5,y+9),(x+9,y+14),(x+11,y+12),
              (x+7,y+7),(x+12,y+6)],"#101317",1,WHITE)
        return
    if kind in ("line","point","wire","rect","spline","slot","sketch"):
        if kind == "point":
            x,y = 28+33*t,10+14*t
            line([(x-6,y),(x+6,y)],WHITE)
            line([(x,y-6),(x,y+6)],WHITE)
            dot(61,24)
        elif kind == "spline":
            for pt in ((21,33),(42,5),(76,41),(100,12)):
                dot(*pt)
            line([(21+79*u,33*(1-u)**3+15*u*(1-u)**2+123*u*u*(1-u)+12*u**3)
                  for u in [t*i/50 for i in range(51)]],MINT,2)
        elif kind == "slot":
            pts = arc(82,23,13,13,pi,-pi/2)+arc(40,23,13,13,pi,pi/2)
            line(pts[:2+int(t*(len(pts)-1))]+([pts[0]] if t==1 else []),MINT,2)
        elif kind in ("rect","sketch"):
            if kind=="sketch":
                rect(20,4,82,38,BLUE,"#27333e")
            rect(33,10,55*t,26*t,MINT)
            dot(33,10)
            dot(33+55*t,10+26*t)
        else:
            trace([(20,34),(40,12),(73,29),(99,9)] if kind=="wire" else [(26,35),(95,11)])
    elif kind in ("circle","ellipse","arc","ring","sphere","tube","cone"):
        r = (34 if kind=="ellipse" else 17)*t
        if kind in ("circle","ellipse","arc"):
            line(arc(61,23,r,17*t,4.3 if kind=="arc" else TAU),MINT,2)
            line([(61,23),(61+r,23)],WHITE)
            dot(61,23)
        elif kind == "sphere":
            line(arc(61,23,r),MINT,1,"#287970")
            line(arc(61,23,r,r/3),WHITE)
            line(arc(61,23,r/2,r),WHITE)
        elif kind == "ring":
            line(arc(61,23,r*1.6,r*.7),MINT,7)
            line(arc(61,21,r*1.6,r*.7),WHITE)
        else:
            line(arc(61,34,22,7),MINT,1,"#297c77")
            h = 24*t
            if kind == "cone":
                line([(39,34),(61,34-h),(83,34)]+arc(61,34,22,7,pi),MINT,1,"#297c77")
            else:
                rect(39,34-h,44,h,MINT,"#297c77")
                line(arc(61,34-h,22,7),MINT,1,MINT)
                line(arc(61,34-h,13,4),BLUE,1,DARK)
    elif kind.startswith("poly"):
        pts = arc(61,23,18,18,TAU,-pi/2,int(kind[-1]))
        trace(pts)
    elif kind in ("hor","vert","parallel","perp","join","equal","angle","tangent"):
        if kind=="tangent":
            line(arc(61,15,11),WHITE)
            line([(23,39-13*t),(99,39-13*t)],MINT,2)
        elif kind=="join":
            line([(16,9),(49,28)],WHITE,2)
            line([(76-27*t,37-9*t),(103,8)],MINT,2)
            dot(49,28)
        elif kind in ("hor","vert"):
            end = (94,10+22*t) if kind=="hor" else (85-50*t,7)
            line([(35,32),end],MINT,2)
            dot(35,32)
            dot(*end)
        else:
            line([(27,36),(94,36)],WHITE,2)
            if kind=="angle":
                a = .2+.85*t
                line([(27,36),(27+34*cos(a),36-34*sin(a))],MINT,2)
                line(arc(27,36,16,16,-a),ORANGE)
            elif kind=="perp":
                line([(53,36),(84-31*t,7)],MINT,2)
            else:
                line([(27,10),(94 if kind=="parallel" else 54+40*t,10+16*(1-t) if kind=="parallel" else 10)],MINT,2)
    elif kind in ("center","mid","end","cross"):
        if kind=="center":
            line(arc(61,23,17),WHITE)
        else:
            line([(25,23),(97,23)],WHITE)
            if kind=="cross":
                line([(48,5),(74,41)],WHITE)
        x = 97 if kind=="end" else 61
        dot(x,23)
        rect(x-20+17*t,4+16*t,6,6,MINT)
    elif kind in ("dim","dimY","radius","diameter"):
        if kind=="dimY":
            p.translate(61,23)
            p.rotate(90)
            p.scale(.56,.8)
            p.translate(-61,-23)
        if kind in ("radius","diameter"):
            line(arc(61,23,18),WHITE)
            a,b,y = (43 if kind=="diameter" else 61),79,23
        else:
            a,b,y = 27,95,32-19*t
            rect(a,32,68,7,BLUE)
            for x in (a,b):
                line([(x,32),(x,y-5)],WHITE)
        x = a+(b-a)*t
        line([(a,y),(x,y)],MINT)
        for pos,sign in ((a,1),(x,-1)):
            line([(pos+sign*4,y-2),(pos,y),(pos+sign*4,y+2)],ORANGE)
    elif kind in ("extend","trim","split"):
        line([(62,6),(62,40)],WHITE)
        if kind=="split":
            line([(19,23),(62-5*t,23)],MINT,2)
            line([(62+5*t,23),(105,23)],ORANGE,2)
        else:
            line([(16,23),(62+(1-t)*(-25 if kind=="extend" else 39),23)],MINT,2)
    elif kind in ("move","rotate","scale","copy","stretch","zoom","out","select","hide","show","alpha"):
        if kind=="select":
            rect(48,14,26,19,WHITE,BLUE)
            rect(28,6,67*t,35*t,MINT)
        else:
            if kind=="copy":
                rect(19,12,24,22,WHITE,BLUE)
            if kind in ("show","hide","alpha"):
                p.setOpacity(t if kind=="show" else 1-(.65 if kind=="alpha" else 1)*t)
            p.translate(31+60*t if kind in ("move","copy") else 61,23)
            if kind=="rotate":
                p.rotate(90*t)
            if kind in ("scale","zoom","out"):
                s = 1.5-t if kind=="out" else .5+t
                p.scale(s,s)
            rect(-15,-10,30+(27*t if kind=="stretch" else 0),20,MINT,"#297c77")
            dot(-10,-5)
    elif kind in ("polar","array","path","points"):
        if kind=="polar":
            pts = arc(61,23,33,16,count=8)[:-1]
            dot(61,23)
        elif kind=="array":
            pts = [(x,y) for y in (10,23,36) for x in (29,50,71,92)]
        elif kind=="points":
            pts = [(23,21),(43,9),(58,35),(77,17),(98,29)]
        else:
            pts = [(19+i*14,23+12*sin(i)) for i in range(7)]
            line(pts,BLUE)
        for i,(x,y) in enumerate(pts):
            if i<=t*len(pts):
                rect(x-3,y-3,6,6,WHITE,MINT if i else ORANGE)
            else:
                dot(x,y,BLUE)
    elif kind in ("wall","offset","taper","loft","cutLoft","groove"):
        if kind=="offset":
            rect(36,13,50,20,WHITE)
            r = 8*t
            rect(36-r,13-r,50+2*r,20+2*r,MINT)
        elif kind=="wall":
            rect(28,8,66,31,WHITE,BLUE)
            rect(35,8,52,25*t,DARK,DARK)
            line([(35,8),(35,8+25*t),(87,8+25*t),(87,8)],MINT,2)
        elif kind=="groove":
            rect(28,8,66,31,WHITE,BLUE)
            for x in (28,94-13*t):
                rect(x,18,13*t,11,ORANGE,DARK)
        else:
            if kind=="cutLoft":
                rect(26,8,70,31,WHITE,BLUE)
            taper = kind=="taper"
            y = 8 if taper else 39-31*t
            r = 26-14*t
            color = ORANGE if kind=="cutLoft" else MINT
            line([(35,39),(61-r,y),(61+r,y),(87,39)],color,1,DARK if kind=="cutLoft" else "#297c77")
            if not taper:
                line(arc(61,8,12,4),WHITE)
                line(arc(61,y,r,4),color,1,color)
    elif kind in ("sweep","cutSweep","helix","cutHelix"):
        if "helix" in kind.lower():
            pts = [(25+i*.72,23+12*sin(i*.21)) for i in range(101)]
        else:
            pts = [(24+i*.72,33-22*sin(i*.0314)) for i in range(101)]
        if kind.startswith("cut"):
            rect(15,4,92,39,WHITE,BLUE)
        line(pts,WHITE)
        shown = pts[:2+int(99*t)]
        line(shown,ORANGE if kind.startswith("cut") else MINT,7)
        line(shown,DARK if kind.startswith("cut") else "#359587",4)
        line(arc(*shown[-1],3),WHITE)
    elif kind in ("surface","fill","plane","project","mesh","heat","force","normals"):
        def row(v):
            return [(20+i*3+10*v,9+v*26+(5*sin(i*.28) if kind in ("surface","project") else 0))
                    for i in range(25)]
        line(row(0)+row(1)[::-1],WHITE,1,BLUE)
        if kind in ("mesh","surface","fill","plane"):
            line(row(0)+row(t)[::-1],MINT,1,"#297c77")
            for i in range(0,25,4):
                line([row(0)[i],row(t)[i]])
                if kind=="mesh" and i<24:
                    line([row(0)[i],row(t)[i+4]])
            for j in range(1,4):
                line(row(t*j/4))
        elif kind=="project":
            line([(x,y-6+18*t) for x,y in row(0)],MINT,2)
        elif kind=="heat":
            rect(32,13,58*t,17,ORANGE,"#d07f43")
        else:
            for x in (42,61,80):
                y = 5+36*t if kind=="normals" else 12+11*t
                k = 1 if y<23 else -1
                line([(x,23 if kind=="normals" else 4),(x,y)],ORANGE,2)
                dy = 4*k if kind=="normals" else -4
                line([(x-4,y+dy),(x,y),(x+4,y+dy)],ORANGE)
    elif kind in ("slice","section","xor"):
        if kind=="xor":
            rect(26,7,43,23,WHITE,BLUE)
            rect(52,16,43,23,MINT,"#297c77")
            rect(52,16,17,14,ORANGE,DARK if t>.5 else BLUE)
        else:
            gap = 10*t if kind=="slice" else 0
            rect(31-gap,10,30,26,WHITE,BLUE)
            rect(61+gap,10,30,26,WHITE,BLUE)
            line([(61,4),(61,4+38*t)],ORANGE,2)
    elif kind in ("gear","gears"):
        for x,sign in ([(61,1)] if kind=="gear" else [(45,1),(77,-1)]):
            a = t*pi/2*sign+(pi/8 if sign<0 else 0)
            pts = [(x+r*cos(a+i*pi/16),23+r*sin(a+i*pi/16)) for i in range(32)
                   for r in [18 if i%4<2 else 14]]
            line(pts,WHITE,1,BLUE if sign<0 else "#297c77")
            line(arc(x,23,6),MINT,1,DARK)
            dot(x+10*cos(a),23+10*sin(a))
    elif kind in ("fold","unfold"):
        a = (t if kind=="fold" else 1-t)*pi/2
        line([(20,36),(60,36),(60+30*cos(a),36-30*sin(a))],MINT,3)
        dot(60,36)
    elif kind=="axis":
        for dx,dy,c in ((33,13,ORANGE),(-33,13,MINT),(0,-20,WHITE)):
            line([(61,25),(61+dx*t,25+dy*t)],c,2)
    elif kind in ("page","view"):
        rect(33,4,56,38,WHITE,BLUE)
        rect(65,34,21,5,WHITE)
        if kind=="page":
            rect(36,7,50*t,32*t,MINT)
        else:
            rect(43,12,33*t,17*t,MINT)
            line(arc(60,20,6*t),MINT)
    elif kind=="hatch":
        rect(29,7,64,32,WHITE)
        for i in range(0,int(t*97),5):
            line([(29+min(64,i),7+max(0,i-64)),(29+max(0,i-32),7+min(32,i))])
    elif kind in ("body","group","layers","link","boolean","style","paint","camera","mass"):
        if kind=="layers":
            for i in range(3):
                y=32-i*10*t
                line([(34,y),(61,y-7),(88,y),(61,y+7)],WHITE,1,BLUE)
        elif kind in ("group","link","body"):
            rect(42,7,47,32,WHITE)
            if kind=="link":
                rect(14,15,16,16,WHITE,BLUE)
                line([(30,23),(30+28*t,23)],ORANGE,2)
                rect(58,15,16,16,MINT)
            else:
                for i in range(1 if kind=="body" else 3):
                    rect(13+15*i+31*t,17,12,12,MINT,BLUE)
        elif kind=="boolean":
            rect(30,8,36,24,WHITE,BLUE)
            rect(77-22*t,15,36,24,ORANGE,"#714529")
            if t>.5:
                rect(77-22*t,15,22*t-11,17,MINT,MINT)
        else:
            dx,dy = (13*t,10*t) if kind=="camera" else (13,10)
            c = DARK if kind=="style" and t>.5 else BLUE
            rect(36,17,36,22,WHITE,c)
            line([(36,17),(36+dx,17-dy),(72+dx,17-dy),(72,17)],WHITE,1,c)
            line([(72,17),(72+dx,17-dy),(72+dx,39-dy),(72,39)],WHITE,1,c)
            if kind=="paint":
                rect(37,18,34*t,20,MINT,"#288e79")
            if kind=="mass":
                line(arc(60,23,5+10*(1-t)),ORANGE)
                dot(60,23)
    elif kind in ("check","defeature","leave","lock"):
        rect(27,11,45,25,WHITE,BLUE)
        if kind=="defeature":
            line(arc(50,23,10*(1-t)),ORANGE,1,DARK)
        elif kind=="lock":
            line(arc(73,20-7*(1-t),7,10,-pi),WHITE,2)
            rect(62,20,22,16,ORANGE,"#895024")
            dot(73,27)
        elif kind=="leave":
            x=52+38*t
            line([(42,23),(x,23)],MINT,2)
            line([(x-7,16),(x,23),(x-7,30)],MINT,2)
        else:
            trace([(66,25),(76,35),(98,9)])
    elif kind in ("text","label","help"):
        if kind=="label":
            dot(23,34)
            line([(23,34),(43,13),(60,13)],WHITE)
        if kind=="help":
            line(arc(61,23,13+5*t),MINT)
        p.setPen(QtGui.QColor(WHITE))
        font=p.font()
        font.setPixelSize(16)
        p.setFont(font)
        p.drawText(56,29,"?" if kind=="help" else ("ABC" if kind=="text" else "01")[:1+int(t*2)])
    elif kind in ("poles","degreeUp","degreeDown"):
        line(arc(61,35,36,26,-pi),WHITE,2)
        s=1-t if kind=="degreeDown" else t
        pts=arc(61,35,36,26,-pi,count=2+round(s*4))
        line(pts,BLUE)
        for x,y in pts:
            dot(x,y)
    elif kind in ("construction","edit"):
        if kind=="edit":
            trace([(24,31),(63,31-19*t),(99,28)])
        else:
            line([(23,23),(99,23)],WHITE)
            for i in range(int(10*t)):
                line([(23+8*i,23),(28+8*i,23)],"#60bbff",2)
    elif kind in ("save","open","new"):
        if kind!="new":
            rect(31,12,45,25,ORANGE,"#765231")
        x=49 if kind=="new" else 43+29*(t if kind=="open" else 1-t)
        rect(x,6,24,32,WHITE,BLUE)
        for y in (13,19,25,31):
            line([(x+4,y),(x+4+16*t,y)],WHITE)
        if kind!="new":
            rect(31,21,45,16,ORANGE,"#765231")
    elif kind in ("undo","redo","refresh"):
        sign=-1 if kind=="undo" else 1
        a=sign*(.3+t*(5.7 if kind=="refresh" else 3.3))
        pts=arc(61,24,22,15,a,pi if sign==1 else 0)
        line(pts,MINT,2)
        x,y=pts[-1]
        angle=a+(pi if sign==1 else 0)
        for r in (-.6,.6):
            line([(x,y),(x+sign*7*sin(angle+r),y-sign*7*cos(angle+r))],MINT,2)
    elif kind in ("Bold","Italic","Underline"):
        rect(29,6,64,34,BLUE)
        p.setPen(QtGui.QColor(MINT))
        font=p.font()
        font.setPixelSize(19)
        font.setBold(kind=="Bold" and t>.5)
        font.setItalic(kind=="Italic" and t>.5)
        font.setUnderline(kind=="Underline" and t>.5)
        p.setFont(font)
        p.drawText(47,30,"Aa")
    elif kind=="loop":
        pts=arc(61,23,32,16,TAU*t)
        line([(x+5*sin(i*3*TAU*t/48),y) for i,(x,y) in enumerate(pts)],MINT,2)
    elif kind=="refine":
        rect(30,8,62,30,WHITE,BLUE)
        for x in range(40,91,10):
            line([(x,9),(x,9+28*(1-t))],MINT)
    elif kind=="assemble":
        rect(20,8,28,30,WHITE,BLUE)
        x=80-32*t
        line([(x,8),(x+24,8),(x+24,38),(x,38),(x,28),(x-10,28),
              (x-10,18),(x,18)],MINT,1,"#297c77")
        rect(38,18,10,10,MINT)
    elif kind=="slide":
        rect(47,10,26,26,WHITE,BLUE)
        rect(15+29*t,17,61,12,MINT,"#297c77")
        dot(24+29*t,23)
    elif kind=="hinge":
        a=-.7+1.4*t
        line([(19,24),(60,24)],WHITE,6)
        line([(60,24),(60+30*cos(a),24+30*sin(a))],MINT,6)
        line(arc(60,24,6),ORANGE,1,BLUE)
    elif kind in ("belt","rack"):
        if kind=="belt":
            for y in (10,36):
                line([(34,y),(88,y)],WHITE)
            xs=[34,88]
        else:
            rect(18+22*t,36,62,5,ORANGE,BLUE)
            xs=[61]
        for x in xs:
            line(arc(x,23,13),MINT,1,BLUE)
            dot(x+8*cos(3*t),23+8*sin(3*t))
    elif kind=="refract":
        line([(17,23),(105,23)],BLUE)
        line([(61,4),(61,43)],WHITE)
        line([(30,5),(61,23),(92-20*t,41)],MINT,2)
    elif kind=="arcSlot":
        line(arc(61,32,28,20,pi*t,pi),MINT,9)
        line(arc(61,32,28,20,pi*t,pi),BLUE,6)
    elif kind=="erase":
        rect(32,10,58,26,WHITE)
        rect(30,8,62*t,30,DARK,DARK)
        line([(30+62*t,7),(30+62*t,39)],ORANGE,2)
    elif kind=="centerLine":
        line(arc(61,23,16),WHITE)
        for i in range(round(9*t)):
            line([(41+5*i,23),(43+5*i,23)])
            line([(61,3+5*i),(61,5+5*i)])
    elif kind in ("decimal","roundOff"):
        p.setPen(QtGui.QColor(WHITE))
        font=p.font()
        font.setPixelSize(14)
        p.setFont(font)
        p.drawText(38,29,"12.000"[:4+round(2*(t if kind=="decimal" else 1-t))])
    elif kind=="thread":
        rect(30,13,62,21,WHITE,BLUE)
        for i in range(round(10*t)):
            line([(32+6*i,34),(36+6*i,13)])
    elif kind=="finish":
        line([(23,34),(99,34)],WHITE)
        trace([(46,17),(56,34),(74,5)])
    elif kind=="weld":
        line([(19,37),(46,20),(103,20)],WHITE)
        trace([(58,20),(58,34),(76,20)])
    else:
        rect(25,7,72,32,WHITE)
        if kind.startswith("align"):
            dx = {"alignLeft":-22,"alignRight":22}.get(kind,0)
            dy = {"alignTop":-9,"alignBottom":9}.get(kind,0)
            x = 61+dx*t-(20*(1-t) if kind=="alignCenter" else 0)
            y = 23+dy*t-(9*(1-t) if kind=="alignVCenter" else 0)
            for i in (-3,0,3):
                line([(x-10,y+i),(x+10,y+i)])
        else:
            s = 1-t if kind=="merge" else t
            for i in range(1,4):
                line([(25+18*i,7),(25+18*i,7+32*s)])
                line([(25,7+8*i),(25+72*s,7+8*i)])
