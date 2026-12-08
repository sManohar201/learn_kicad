"""Tiny KiCad schematic generator used to build the course levels.

Two styles, mix freely:

1. Hand-placed + wires (Level 0 style):
    r1 = s.add("Device:R", "R1", "470", (105.41, 101.6), rot=90, fp="Resistor_SMD:R_0805_2012Metric")
    s.wire(r1.pin("1"), (97.79, 101.6))
    s.power("+5V", (97.79, 96.52))

2. Auto-placed + net labels (Level 1+ style, scales to big ICs):
    s.group("Power input")                      # new row with a heading
    u1 = s.add("Timer:NE555D", "U1", "NE555D", fp="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm")
    s.tie(u1, {"VCC": "+5V", "GND": "GND", "2": "TRIG", "7": "DIS"}, nc_rest=True)
    s.save(...)                                 # layout happens here

   tie(): keys are pin numbers or pin names (a name ties every pin with that name).
   Net names that exist in KiCad's power library (GND, +5V, +3V3, VBUS, ...) become
   power symbols; anything else becomes a local net label. None = no-connect flag.

Coordinates are schematic mm (Y down). Keep everything on the 1.27 mm grid.
"""
import math
import os
import uuid

KICAD = r"C:/Program Files/KiCad/10.0"
SYMDIR = os.path.join(KICAD, "share/kicad/symbols")
FPDIR = os.path.join(KICAD, "share/kicad/footprints")
G = 2.54

PAPERS = [("A4", 297, 210), ("A3", 420, 297), ("A2", 594, 420), ("A1", 841, 594), ("A0", 1189, 841)]


# ---------- minimal s-expression parser ----------
def _tokenize(text):
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c in "()":
            yield c
            i += 1
        elif c.isspace():
            i += 1
        elif c == '"':
            j = i + 1
            buf = []
            while text[j] != '"':
                if text[j] == "\\":
                    buf.append(text[j + 1])
                    j += 2
                else:
                    buf.append(text[j])
                    j += 1
            yield ("str", "".join(buf))
            i = j + 1
        else:
            j = i
            while j < n and not text[j].isspace() and text[j] not in "()":
                j += 1
            yield text[i:j]
            i = j


def parse(text):
    stack = [[]]
    for t in _tokenize(text):
        if t == "(":
            stack.append([])
        elif t == ")":
            done = stack.pop()
            stack[-1].append(done)
        else:
            stack[-1].append(t[1] if isinstance(t, tuple) else t)
    return stack[0][0]


def _block_end(text, start):
    """Index just past the ')' closing the '(' at text[start]."""
    depth, i, in_str = 0, start, False
    while True:
        c = text[i]
        if in_str:
            if c == "\\":
                i += 1
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1


def _find_block(text, name):
    """Return raw text of the top-level (symbol "name" ...) block in a library file."""
    key = '\n\t(symbol "%s"\n' % name
    start = text.find(key)
    if start < 0:
        raise KeyError(name)
    start += 2  # skip "\n\t"
    return text[start:_block_end(text, start)]


def _props(raw):
    """{name: raw_text} for the direct (property ...) children of a symbol block."""
    out, i = {}, 0
    while True:
        i = raw.find('\n\t\t(property "', i)
        if i < 0:
            return out
        s = i + 3
        e = _block_end(raw, s)
        out[raw[s + 11:raw.index('"', s + 11)]] = raw[s:e]
        i = e


_lib_cache = {}
CUSTOM = {}   # lib_id -> raw text for generated symbols


def _lib_text(lib):
    if lib not in _lib_cache:
        with open(os.path.join(SYMDIR, lib + ".kicad_sym"), encoding="utf-8") as f:
            _lib_cache[lib] = f.read()
    return _lib_cache[lib]


def lib_symbol(lib_id):
    """Return (raw_text_renamed, parsed_tree) for e.g. 'Device:R'. Flattens 'extends'."""
    if lib_id in CUSTOM:
        raw = CUSTOM[lib_id]
        return raw, parse(raw)
    lib, name = lib_id.split(":")
    text = _lib_text(lib)
    raw = _find_block(text, name)
    tree = parse(raw)
    base = next((x[1] for x in tree if isinstance(x, list) and x and x[0] == "extends"), None)
    if base:
        braw = _find_block(text, base)
        dprops = _props(raw)
        bprops = _props(braw)
        for pname, ptxt in bprops.items():
            if pname in dprops:
                braw = braw.replace(ptxt, dprops[pname], 1)
        extra = [t for n, t in dprops.items() if n not in bprops]
        if extra:   # derived-only properties go before the first sub-symbol
            k = braw.index('\n\t\t(symbol "')
            braw = braw[:k] + "".join("\n\t\t" + t for t in extra) + braw[k:]
        braw = braw.replace('(symbol "%s"' % base, '(symbol "%s"' % name, 1)
        braw = braw.replace('(symbol "%s_' % base, '(symbol "%s_' % name)
        raw = braw
        tree = parse(raw)
    raw = raw.replace('(symbol "%s"' % name, '(symbol "%s"' % lib_id, 1)
    return raw, tree


def symbol_pins(tree, unit=1):
    """{number: dict(x, y, ang, name, type, hidden)} in symbol coords (Y up)."""
    pins = {}
    for sub in tree:
        if not (isinstance(sub, list) and sub and sub[0] == "symbol"):
            continue
        parts = sub[1].rsplit("_", 2)
        u, style = int(parts[1]), int(parts[2])
        if u not in (0, unit) or style not in (0, 1):
            continue
        for p in sub:
            if isinstance(p, list) and p and p[0] == "pin":
                at = next(x for x in p if isinstance(x, list) and x[0] == "at")
                num = next(x for x in p if isinstance(x, list) and x[0] == "number")
                nm = next(x for x in p if isinstance(x, list) and x[0] == "name")
                hid = any(isinstance(x, list) and x[0] == "hide" and x[1] == "yes" for x in p) or "hide" in p
                pins[num[1]] = dict(x=float(at[1]), y=float(at[2]), ang=float(at[3]) if len(at) > 3 else 0.0,
                                    name=nm[1], type=p[1], hidden=hid)
    return pins


def symbol_graphic_box(tree, unit=1):
    """(xmin, ymin, xmax, ymax) of body graphics in symbol coords (Y up), or None."""
    xs, ys = [], []

    def walk(n):
        for p in n:
            if isinstance(p, list) and p:
                if p[0] in ("start", "end", "xy", "center", "mid"):
                    try:
                        xs.append(float(p[1]))
                        ys.append(float(p[2]))
                    except (ValueError, IndexError):
                        pass
                elif p[0] not in ("pin", "property"):
                    walk(p)
    for sub in tree:
        if isinstance(sub, list) and sub and sub[0] == "symbol":
            u = int(sub[1].rsplit("_", 2)[1])
            if u in (0, unit):
                walk(sub)
    if not xs:
        return None
    return min(xs), min(ys), max(xs), max(ys)


def _xf(px, py, rot, mirror):
    """Symbol coords (Y up) -> schematic offset (Y down)."""
    x, y = px, -py
    if mirror == "y":
        x = -x
    elif mirror == "x":
        y = -y
    for _ in range((rot // 90) % 4):  # CCW on screen
        x, y = y, -x
    return round(x, 4), round(y, 4)


def U():
    return str(uuid.uuid4())


def q(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def _prop(name, value, at, hide=False, justify=None, angle=0):
    j = "\n\t\t\t\t(justify %s)" % justify if justify else ""
    h = "\n\t\t\t(hide yes)" if hide else ""
    return ('\t\t(property %s %s\n\t\t\t(at %g %g %d)%s\n\t\t\t(effects\n\t\t\t\t(font\n'
            '\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)%s\n\t\t\t)\n\t\t)\n') % (q(name), q(value), at[0], at[1], angle, h, j)


# ---------- footprint checks ----------
_fp_cache = {}


def fp_pads(fp):
    if fp not in _fp_cache:
        lib, name = fp.split(":")
        path = os.path.join(FPDIR, lib + ".pretty", name + ".kicad_mod")
        if not os.path.exists(path):
            raise FileNotFoundError("footprint not found: " + fp)
        import re
        with open(path, encoding="utf-8") as f:
            _fp_cache[fp] = set(re.findall(r'\(pad "([^"]*)"', f.read()))
    return _fp_cache[fp]


# ---------- custom block symbols ----------
def _pin_txt(etype, x, y, ang, num, name, hidden, length=G):
    h = "\n\t\t\t\t(hide yes)" if hidden else ""
    return ('\t\t\t(pin %s line\n\t\t\t\t(at %g %g %d)\n\t\t\t\t(length %g)%s\n'
            '\t\t\t\t(name %s\n\t\t\t\t\t(effects\n\t\t\t\t\t\t(font\n\t\t\t\t\t\t\t(size 1.27 1.27)\n'
            '\t\t\t\t\t\t)\n\t\t\t\t\t)\n\t\t\t\t)\n\t\t\t\t(number %s\n\t\t\t\t\t(effects\n\t\t\t\t\t\t(font\n'
            '\t\t\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t\t\t)\n\t\t\t\t\t)\n\t\t\t\t)\n\t\t\t)\n'
            % (etype, x, y, ang, length, h, q(name), q(num)))


def make_block_symbol(lib_id, units, ref="U", value=None, fp="", description=""):
    """Register a generated rectangular symbol.

    units: list of dicts {"title": str, "left": [...], "right": [...]}.
    Each pin entry: (number_or_list, name) or (number_or_list, name, etype); None = gap.
    A list of numbers makes stacked pins (first visible, rest hidden) - handy for GND.
    """
    name = lib_id.split(":")[1]
    out = ['(symbol %s\n\t\t(pin_names\n\t\t\t(offset 1.016)\n\t\t)\n\t\t(exclude_from_sim no)\n'
           '\t\t(in_bom yes)\n\t\t(on_board yes)\n' % q(lib_id)]
    first = units[0]
    rows0 = max(len(first.get("left", [])), len(first.get("right", [])))
    top0 = G * ((rows0 - 1) // 2)
    for pname, val, at, hide in (("Reference", ref, (0, top0 + 2 * G), False),
                                 ("Value", value or name, (0, top0 + 3.5 * G), False),
                                 ("Footprint", fp, (0, 0), True), ("Datasheet", "", (0, 0), True),
                                 ("Description", description, (0, 0), True)):
        out.append(_prop(pname, val, at, hide=hide))
    for ui, unit in enumerate(units, 1):
        left, right = unit.get("left", []), unit.get("right", [])
        rows = max(len(left), len(right), 1)
        top = G * ((rows - 1) // 2)
        wchars = max([len(e[1]) for e in left + right if e] + [4])
        half = G * math.ceil((wchars * 1.27 * 2 + 4) / 2 / G)
        body = ['\t\t(symbol %s\n' % q("%s_%d_1" % (name, ui))]
        body.append('\t\t\t(rectangle\n\t\t\t\t(start %g %g)\n\t\t\t\t(end %g %g)\n\t\t\t\t(stroke\n'
                    '\t\t\t\t\t(width 0.254)\n\t\t\t\t\t(type default)\n\t\t\t\t)\n\t\t\t\t(fill\n'
                    '\t\t\t\t\t(type background)\n\t\t\t\t)\n\t\t\t)\n'
                    % (-half, top + G, half, top - rows * G))
        if unit.get("title"):
            body.append('\t\t\t(text %s\n\t\t\t\t(at 0 %g 0)\n\t\t\t\t(effects\n\t\t\t\t\t(font\n'
                        '\t\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t\t\t(bold yes)\n\t\t\t\t\t)\n\t\t\t\t)\n\t\t\t)\n'
                        % (q(unit["title"]), top + G * 0.5))
        for side, entries in (("L", left), ("R", right)):
            for i, e in enumerate(entries):
                if not e:
                    continue
                nums = e[0] if isinstance(e[0], (list, tuple)) else [e[0]]
                etype = e[2] if len(e) > 2 else "passive"
                y = top - i * G
                x, ang = (-(half + G), 0) if side == "L" else (half + G, 180)
                for k, n in enumerate(nums):
                    body.append(_pin_txt(etype, x, y, ang, str(n), e[1], hidden=k > 0))
        body.append('\t\t)\n')
        out.append("".join(body))
    out.append('\t\t(embedded_fonts no)\n\t)')
    CUSTOM[lib_id] = "".join(out)
    return lib_id


# ---------- parts ----------
def _is_ground(net):
    return net.startswith(("GND", "Earth", "VSS", "-"))


_power_names = None


def power_names():
    global _power_names
    if _power_names is None:
        import re
        _power_names = set(re.findall(r'\n\t\(symbol "([^"]+)"', _lib_text("power"))) - {"PWR_FLAG"}
    return _power_names


def _txtlen(s):
    return 1.2 * len(s) + 1.0


class Part:
    def __init__(self, sheet, lib_id, ref, value, at, rot, mirror, fp, unit, fields, pinmap, tree):
        self.sheet, self.lib_id, self.ref, self.value = sheet, lib_id, ref, value
        self.at, self.rot, self.mirror, self.fp, self.unit = at, rot, mirror, fp, unit
        self.fields = fields
        self.pinmap = pinmap  # number -> pin dict (symbol coords)
        self.tree = tree
        self.ties = {}        # pin number -> net name (None = no-connect)

    # -- geometry
    def pin_off(self, num):
        p = self.pinmap[str(num)]
        return _xf(p["x"], p["y"], self.rot, self.mirror)

    def pin(self, num):
        dx, dy = self.pin_off(num)
        return (round(self.at[0] + dx, 4), round(self.at[1] + dy, 4))

    def pin_out(self, num):
        """Unit vector (screen) pointing away from the body at this pin."""
        p = self.pinmap[str(num)]
        a = math.radians(p["ang"])
        vx, vy = _xf(-math.cos(a), -math.sin(a), self.rot, self.mirror)
        return (round(vx), round(vy))

    def pins_named(self, key):
        key = str(key)
        if key in self.pinmap:
            return [key]
        hits = [n for n, p in self.pinmap.items() if p["name"] == key]
        if not hits:
            raise KeyError("%s (%s) has no pin '%s'. Pins: %s" % (
                self.ref, self.lib_id, key, sorted({p["name"] for p in self.pinmap.values()})))
        return hits

    def two_pin(self):
        """Axial 2-pin part (R, C, L, LED...): pins on opposite ends."""
        if len(self.pinmap) != 2:
            return False
        a, b = sorted(p["ang"] for p in self.pinmap.values())
        return b - a == 180

    def field_offsets(self):
        """(ref_off, ref_just, val_off, val_just) in screen offsets."""
        if self.two_pin():
            ext = self.local_box(labels=False)
            return (0, ext[1] - 1.27), None, (0, ext[3] + 1.27), None
        if self.lib_id in CUSTOM:   # generated block symbol: label each unit at its own outline
            gb = symbol_graphic_box(self.tree, self.unit)
            x0, y0 = _xf(gb[0], gb[3], self.rot, self.mirror)
            _, y1 = _xf(gb[2], gb[1], self.rot, self.mirror)
            return (x0, y0 - 3.81), "left", (x0, y1 + 2.54), "left"
        res = []
        for pname in ("Reference", "Value"):
            prop = next((x for x in self.tree if isinstance(x, list) and x and x[0] == "property"
                         and x[1] == pname), None)
            at = next((x for x in prop if isinstance(x, list) and x[0] == "at"), None) if prop else None
            if at is None:
                res += [(0, 0), None]
                continue
            off = _xf(float(at[1]), float(at[2]), self.rot, self.mirror)
            just = None
            if self.rot == 0 and not self.mirror:
                eff = next((x for x in prop if isinstance(x, list) and x[0] == "effects"), [])
                j = next((x for x in eff if isinstance(x, list) and x[0] == "justify"), None)
                just = " ".join(j[1:]) if j else None
            res += [off, just]
        return tuple(res)

    def local_box(self, labels=True):
        """Bounding box (x0, y0, x1, y1) in screen offsets incl. stubs + labels."""
        xs, ys = [], []
        gb = symbol_graphic_box(self.tree, self.unit)
        if gb:
            for px, py in ((gb[0], gb[1]), (gb[2], gb[3]), (gb[0], gb[3]), (gb[2], gb[1])):
                x, y = _xf(px, py, self.rot, self.mirror)
                xs.append(x)
                ys.append(y)
        for n in self.pinmap:
            x, y = self.pin_off(n)
            xs.append(x)
            ys.append(y)
            if labels and n in self.ties:
                vx, vy = self.pin_out(n)
                net = self.ties[n]
                L = G + (_txtlen(net) + 2 if net else 0)
                xs.append(x + vx * L)
                ys.append(y + vy * L)
                if vx:   # horizontal label: some height
                    ys += [y - 2, y + 2]
                else:    # vertical label/power symbol: some width
                    xs += [x - 2.5, x + 2.5]
        if not xs:
            xs, ys = [0], [0]
        box = [min(xs), min(ys), max(xs), max(ys)]
        if labels:
            # include Reference / Value text
            r_off, r_j, v_off, v_j = self.field_offsets()
            for off, txt, j in ((r_off, self.ref, r_j), (v_off, self.value, v_j)):
                w = _txtlen(txt)
                x0 = off[0] - (0 if j and "left" in j else w if j and "right" in j else w / 2)
                box = [min(box[0], x0), min(box[1], off[1] - 1.5), max(box[2], x0 + w), max(box[3], off[1] + 1.5)]
        return box

    def render(self, project, root_uuid):
        x, y = self.at
        is_pwr = self.ref.startswith("#")
        vertical = self.rot in (0, 180)
        just_r = just_v = None
        if is_pwr:
            vo = _xf(0, -3.81 if _is_ground(self.value) else 3.81, self.rot, None)
            ref_at, val_at = (x, y + 5.08), (x + vo[0], y + vo[1])
            if vo[0] > 0:
                just_v = "left"
            elif vo[0] < 0:
                just_v = "right"
        elif self.sheet.auto and self.auto_placed:
            r_off, just_r, v_off, just_v = self.field_offsets()
            ref_at, val_at = (x + r_off[0], y + r_off[1]), (x + v_off[0], y + v_off[1])
        elif vertical:
            ref_at, val_at = (x + 3.81, y - 1.27), (x + 3.81, y + 1.27)
            just_r = just_v = "left"
        else:
            ref_at, val_at = (x, y - 3.81), (x, y + 3.81)
        out = ["\t(symbol\n\t\t(lib_id %s)\n\t\t(at %g %g %d)\n" % (q(self.lib_id), x, y, self.rot)]
        if self.mirror:
            out.append("\t\t(mirror %s)\n" % self.mirror)
        out.append("\t\t(unit %d)\n\t\t(exclude_from_sim no)\n\t\t(in_bom %s)\n\t\t(on_board %s)\n"
                   "\t\t(dnp no)\n\t\t(uuid %s)\n" % (self.unit, "no" if is_pwr else "yes",
                                                     "no" if is_pwr else "yes", q(U())))
        fa = 90 if (self.rot in (90, 270) and self.auto_placed) else 0   # field angle is relative to symbol
        out.append(_prop("Reference", self.ref, ref_at, hide=is_pwr, justify=just_r, angle=fa))
        out.append(_prop("Value", self.value, val_at, justify=just_v, angle=fa))
        out.append(_prop("Footprint", self.fp or "", (x, y), hide=True))
        out.append(_prop("Datasheet", "", (x, y), hide=True))
        out.append(_prop("Description", "", (x, y), hide=True))
        for k, v in self.fields.items():
            out.append(_prop(k, v, (x, y), hide=True))
        for num in self.pinmap:
            out.append("\t\t(pin %s\n\t\t\t(uuid %s)\n\t\t)\n" % (q(num), q(U())))
        out.append("\t\t(instances\n\t\t\t(project %s\n\t\t\t\t(path %s\n\t\t\t\t\t(reference %s)\n"
                   "\t\t\t\t\t(unit %d)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)\n"
                   % (q(project), q("/" + root_uuid), q(self.ref), self.unit))
        return "".join(out)


class Sheet:
    def __init__(self, project, title="", comments=(), paper="A4"):
        self.project, self.title, self.comments, self.paper = project, title, comments, paper
        self.uuid = U()
        self.libs = {}
        self.parts, self.items = [], []
        self._pwr = 0
        self.auto = False
        self.groups = []      # [(title, [parts], note)]
        self.flags = []       # nets needing a PWR_FLAG
        self.notes = []       # free text blocks placed after layout
        self.late_groups = [] # groups always laid out last (e.g. unused module units)
        self.target = None    # if set: list that new auto-placed parts go into
        self.ref_base = 0     # added to numeric part of refs (used by the capstone)

    # ---- adding parts
    def add(self, lib_id, ref, value, at=None, rot=None, mirror=None, fp=None, unit=1, **fields):
        import re
        m = re.fullmatch(r"([A-Z]+)(\d+)", ref)
        if m and self.ref_base:   # capstone: shift section refs (C3 -> C703)
            ref = "%s%d" % (m.group(1), int(m.group(2)) + self.ref_base)
        raw, tree = lib_symbol(lib_id)
        self.libs[lib_id] = raw
        pins = symbol_pins(tree, unit)
        if rot is None:
            rot = 0
            if len(pins) == 2 and sorted(p["ang"] for p in pins.values()) == [90.0, 270.0]:
                rot = 90   # vertical axial part (R, C) -> lay it horizontal
        p = Part(self, lib_id, ref, value, at, rot, mirror, fp, unit, fields, pins, tree)
        p.auto_placed = at is None
        if fp and not ref.startswith("#"):
            pads = fp_pads(fp)
            missing = sorted(set(pins) - pads)
            if missing:
                raise ValueError("%s: symbol pins %s not in footprint %s (pads %s)"
                                 % (ref, missing, fp, sorted(pads)))
        if at is None:
            self.auto = True
            if not self.groups:
                self.group("")
            (self.target if self.target is not None else self.groups[-1][1]).append(p)
        self.parts.append(p)
        return p

    def group(self, title, note=""):
        self.groups.append((getattr(self, "group_prefix", "") + title, [], note))

    def tie(self, part, mapping, nc_rest=False):
        for key, net in mapping.items():
            for n in part.pins_named(key):
                part.ties[n] = net
        if nc_rest:
            for n, p in part.pinmap.items():
                if n not in part.ties and not p["hidden"]:
                    part.ties[n] = None
        else:
            loose = [n for n, p in part.pinmap.items() if n not in part.ties and not p["hidden"]]
            if loose and part.auto_placed:
                print("WARNING %s: untied pins %s" % (part.ref, loose))
        return part

    def flag(self, *nets):
        """Mark nets driven only by passive pins (connectors) so ERC knows they carry power."""
        self.flags += [n for n in nets if n not in self.flags]

    def note(self, text):
        self.notes.append(text)

    def power(self, name, at, rot=0):
        self._pwr += 1
        lib = "power:" + name if name != "FLAG" else "power:PWR_FLAG"
        ref = ("#FLG%02d" if name == "FLAG" else "#PWR%02d") % self._pwr
        return self.add(lib, ref, "PWR_FLAG" if name == "FLAG" else name, at, rot=rot)

    def wire(self, *pts):
        for a, b in zip(pts, pts[1:]):
            self.items.append("\t(wire\n\t\t(pts\n\t\t\t(xy %g %g) (xy %g %g)\n\t\t)\n\t\t(stroke\n"
                              "\t\t\t(width 0)\n\t\t\t(type default)\n\t\t)\n\t\t(uuid %s)\n\t)\n"
                              % (a[0], a[1], b[0], b[1], q(U())))

    def junction(self, at):
        self.items.append("\t(junction\n\t\t(at %g %g)\n\t\t(diameter 0)\n\t\t(color 0 0 0 0)\n"
                          "\t\t(uuid %s)\n\t)\n" % (at[0], at[1], q(U())))

    def no_connect(self, at):
        self.items.append("\t(no_connect\n\t\t(at %g %g)\n\t\t(uuid %s)\n\t)\n" % (at[0], at[1], q(U())))

    def label(self, name, at, rot=0):
        just = "right bottom" if rot in (180, 270) else "left bottom"
        self.items.append("\t(label %s\n\t\t(at %g %g %d)\n\t\t(effects\n\t\t\t(font\n"
                          "\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n\t\t\t(justify %s)\n\t\t)\n\t\t(uuid %s)\n\t)\n"
                          % (q(name), at[0], at[1], rot, just, q(U())))

    def text(self, s, at, size=1.27, bold=False):
        b = "\n\t\t\t\t(bold yes)" if bold else ""
        self.items.append("\t(text %s\n\t\t(exclude_from_sim no)\n\t\t(at %g %g 0)\n\t\t(effects\n"
                          "\t\t\t(font\n\t\t\t\t(size %g %g)%s\n\t\t\t)\n\t\t\t(justify left top)\n\t\t)\n"
                          "\t\t(uuid %s)\n\t)\n" % (q(s), at[0], at[1], size, size, b, q(U())))

    # ---- net endpoints
    def _endpoint(self, net, at, out):
        """Put a power symbol or a label at 'at', facing direction 'out'."""
        vx, vy = out
        if net in power_names() and vx:   # sideways power pin: global label joins the power net
            rot = 0 if vx > 0 else 180
            self.items.append("\t(global_label %s\n\t\t(shape passive)\n\t\t(at %g %g %d)\n\t\t(effects (font (size 1.27 1.27)) (justify %s))\n\t\t(uuid %s)\n\t)\n"
                              % (q(net), at[0], at[1], rot,
                                                     "left" if vx > 0 else "right", q(U())))
        elif net in power_names():
            if _is_ground(net):
                rot = {(0, 1): 0, (0, -1): 180, (1, 0): 90, (-1, 0): 270}[(vx, vy)]
            else:
                rot = {(0, -1): 0, (0, 1): 180, (-1, 0): 90, (1, 0): 270}[(vx, vy)]
            self.power(net, at, rot=rot)
        else:
            rot = {(1, 0): 0, (0, -1): 90, (-1, 0): 180, (0, 1): 270}[(vx, vy)]
            self.label(net, at, rot)

    def _render_ties(self, p):
        done = set()
        for n, net in p.ties.items():
            pt = p.pin(n)
            if pt in done:
                continue
            done.add(pt)
            if net is None:
                self.no_connect(pt)
                continue
            vx, vy = p.pin_out(n)
            end = (round(pt[0] + vx * G, 4), round(pt[1] + vy * G, 4))
            self.wire(pt, end)
            self._endpoint(net, end, (vx, vy))

    # ---- layout
    def _layout(self, width):
        """Groups become horizontal bands; inside a band, parts stack in columns
        no taller than the tallest part (so passives pile up next to the big IC)."""
        x0, y = 15.24, 25.4
        maxx = 0
        heads = []
        for title, parts, note in self.groups + self.late_groups:
            if not parts:
                continue
            if title:
                heads.append((title, (x0, y), note))
                y += 5.08 + (2.54 * (note.count(chr(10)) + 1) if note else 0)
            boxes = [p.local_box() for p in parts]
            hcol = max(max(b[3] - b[1] for b in boxes), 15.24)
            colx, coly, colw, bandh = x0, y, 0.0, 0.0
            for p, b in zip(parts, boxes):
                w, h = b[2] - b[0], b[3] - b[1]
                if coly > y and coly + h > y + hcol:          # next column
                    colx, coly, colw = colx + colw + 5.08, y, 0.0
                if colx > x0 and colx + w > x0 + width:       # band full -> wrap
                    y += bandh + 7.62
                    colx, coly, colw, bandh = x0, y, 0.0, 0.0
                ax = G * math.ceil((colx - b[0]) / G)
                ay = G * math.ceil((coly - b[1]) / G)
                p.at = (round(ax, 2), round(ay, 2))
                colw = max(colw, ax + b[2] - colx)
                coly = ay + b[3] + 2.54
                bandh = max(bandh, coly - y)
                maxx = max(maxx, ax + b[2])
            y += bandh + 7.62
        return maxx, y, heads

    def _choose_paper(self):
        start = [p[0] for p in PAPERS].index(self.paper or "A4")
        for name, pw, ph in PAPERS[start:]:
            maxx, maxy, heads = self._layout(pw - 40)
            if maxy < ph - 45 and maxx < pw - 15:
                return name, maxx, maxy, heads
        return name, maxx, maxy, heads

    def save(self, path):
        if self.auto:
            self.paper, maxx, maxy, heads = self._choose_paper()
            for title, at, note in heads:
                self.text(title, at, size=2.0, bold=True)
                if note:
                    self.text(note, (at[0], at[1] + 3.81))
            ny = G * math.ceil(maxy / G)
            for t in self.notes:
                self.text(t, (15.24, ny))
                ny += 2.54 * (t.count("\n") + 2)
            for p in list(self.parts):
                if p.ties:
                    self._render_ties(p)
            # PWR_FLAGs in a row at the bottom
            fx = 15.24
            for net in self.flags:
                fy = ny + 5.08
                self.power("FLAG", (fx, fy))
                self.wire((fx, fy), (fx, fy + G))
                self._endpoint(net, (fx, fy + G), (0, 1))
                fx += G * math.ceil(max(15.24, _txtlen(net) + 7.62) / G)
        tb = "\t(title_block\n\t\t(title %s)\n" % q(self.title)
        for i, c in enumerate(self.comments, 1):
            tb += "\t\t(comment %d %s)\n" % (i, q(c))
        tb += "\t)\n"
        libs = "".join("\t\t" + raw.replace("\n", "\n\t") + "\n" for raw in self.libs.values())
        body = ("(kicad_sch\n\t(version 20250610)\n\t(generator \"eeschema\")\n\t(generator_version \"9.99\")\n"
                "\t(uuid %s)\n\t(paper %s)\n%s\t(lib_symbols\n%s\t)\n" % (q(self.uuid), q(self.paper), tb, libs))
        body += "".join(self.items)
        body += "".join(p.render(self.project, self.uuid) for p in self.parts)
        body += "\t(sheet_instances\n\t\t(path \"/\"\n\t\t\t(page \"1\")\n\t\t)\n\t)\n\t(embedded_fonts no)\n)\n"
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(body)


def write_project(folder, name, layers=None):
    """Minimal .kicad_pro; KiCad fills in defaults on first open."""
    import json
    pro = {"meta": {"filename": name + ".kicad_pro", "version": 3},
           "board": {"design_settings": {}}, "sheets": [], "boards": [], "text_variables": {}}
    with open(os.path.join(folder, name + ".kicad_pro"), "w", encoding="utf-8") as f:
        json.dump(pro, f, indent=2)
