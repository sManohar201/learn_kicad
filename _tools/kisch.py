"""Tiny KiCad schematic generator used to build the course levels.

Usage pattern (see build_level_XX.py scripts):
    s = Sheet("level_00", title="...")
    r1 = s.add("Device:R", "R1", "470", (105.41, 101.6), rot=90, fp="Resistor_SMD:R_0805_2012Metric")
    s.wire(r1.pin("1"), (97.79, 101.6))
    s.power("+5V", (97.79, 96.52))
    s.save("path/level_00.kicad_sch")

Coordinates are schematic mm (Y down). Keep everything on the 1.27 mm grid.
"""
import os
import uuid

KICAD = r"C:/Program Files/KiCad/10.0"
SYMDIR = os.path.join(KICAD, "share/kicad/symbols")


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


def _find_block(text, name):
    """Return raw text of the top-level (symbol "name" ...) block in a library file."""
    key = '\n\t(symbol "%s"\n' % name
    start = text.find(key)
    if start < 0:
        raise KeyError(name)
    start += 2  # skip "\n\t"
    depth, i = 0, start
    in_str = False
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
                return text[start:i + 1]
        i += 1


_lib_cache = {}


def lib_symbol(lib_id):
    """Return (raw_text_renamed, parsed_tree) for e.g. 'Device:R'. Resolves 'extends'."""
    lib, name = lib_id.split(":")
    if lib not in _lib_cache:
        with open(os.path.join(SYMDIR, lib + ".kicad_sym"), encoding="utf-8") as f:
            _lib_cache[lib] = f.read()
    raw = _find_block(_lib_cache[lib], name)
    tree = parse(raw)
    for item in tree:
        if isinstance(item, list) and item and item[0] == "extends":
            raise NotImplementedError("%s extends %s; pick the base symbol" % (lib_id, item[1]))
    raw = raw.replace('(symbol "%s"' % name, '(symbol "%s"' % lib_id, 1)
    return raw, tree


def symbol_pins(tree, unit=1):
    """{number: (x, y)} in symbol coords (Y up) for the given unit (unit 0 = shared)."""
    pins = {}
    name = tree[1]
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
                pins[num[1]] = (float(at[1]), float(at[2]))
    return pins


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


def _prop(name, value, at, hide=False, justify=None):
    j = "\n\t\t\t\t(justify %s)" % justify if justify else ""
    h = "\n\t\t\t(hide yes)" if hide else ""
    return ('\t\t(property %s %s\n\t\t\t(at %g %g 0)%s\n\t\t\t(effects\n\t\t\t\t(font\n'
            '\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)%s\n\t\t\t)\n\t\t)\n') % (q(name), q(value), at[0], at[1], h, j)


class Part:
    def __init__(self, sheet, lib_id, ref, value, at, rot, mirror, fp, unit, fields, pinmap):
        self.sheet, self.lib_id, self.ref, self.value = sheet, lib_id, ref, value
        self.at, self.rot, self.mirror, self.fp, self.unit = at, rot, mirror, fp, unit
        self.fields = fields
        self.pinmap = pinmap  # number -> symbol coords

    def pin(self, num):
        px, py = self.pinmap[str(num)]
        dx, dy = _xf(px, py, self.rot, self.mirror)
        return (round(self.at[0] + dx, 4), round(self.at[1] + dy, 4))

    def render(self, project, root_uuid):
        x, y = self.at
        is_pwr = self.ref.startswith("#")
        vertical = self.rot in (0, 180)
        if is_pwr:
            ref_at, val_at = (x, y + 5.08), (x, y + (3.81 if self.lib_id.endswith("GND") else -3.81))
        elif vertical:
            ref_at, val_at = (x + 3.81, y - 1.27), (x + 3.81, y + 1.27)
        else:
            ref_at, val_at = (x, y - 3.81), (x, y + 3.81)
        just = "left" if (vertical and not is_pwr) else None
        out = ["\t(symbol\n\t\t(lib_id %s)\n\t\t(at %g %g %d)\n" % (q(self.lib_id), x, y, self.rot)]
        if self.mirror:
            out.append("\t\t(mirror %s)\n" % self.mirror)
        out.append("\t\t(unit %d)\n\t\t(exclude_from_sim no)\n\t\t(in_bom %s)\n\t\t(on_board %s)\n"
                   "\t\t(dnp no)\n\t\t(uuid %s)\n" % (self.unit, "no" if is_pwr else "yes",
                                                     "no" if is_pwr else "yes", q(U())))
        out.append(_prop("Reference", self.ref, ref_at, hide=is_pwr, justify=just))
        out.append(_prop("Value", self.value, val_at, justify=just))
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

    def add(self, lib_id, ref, value, at, rot=0, mirror=None, fp=None, unit=1, **fields):
        raw, tree = lib_symbol(lib_id)
        self.libs[lib_id] = raw
        p = Part(self, lib_id, ref, value, at, rot, mirror, fp, unit, fields, symbol_pins(tree, unit))
        self.parts.append(p)
        return p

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

    def label(self, name, at, rot=0):
        just = "right bottom" if rot == 180 else "left bottom"
        self.items.append("\t(label %s\n\t\t(at %g %g %d)\n\t\t(effects\n\t\t\t(font\n"
                          "\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n\t\t\t(justify %s)\n\t\t)\n\t\t(uuid %s)\n\t)\n"
                          % (q(name), at[0], at[1], rot, just, q(U())))

    def text(self, s, at, size=1.27):
        self.items.append("\t(text %s\n\t\t(exclude_from_sim no)\n\t\t(at %g %g 0)\n\t\t(effects\n"
                          "\t\t\t(font\n\t\t\t\t(size %g %g)\n\t\t\t)\n\t\t\t(justify left top)\n\t\t)\n"
                          "\t\t(uuid %s)\n\t)\n" % (q(s), at[0], at[1], size, size, q(U())))

    def save(self, path):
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


def write_project(folder, name):
    """Minimal .kicad_pro; KiCad fills in defaults on first open."""
    import json
    pro = {"meta": {"filename": name + ".kicad_pro", "version": 3},
           "board": {"design_settings": {}}, "sheets": [], "boards": [], "text_variables": {}}
    with open(os.path.join(folder, name + ".kicad_pro"), "w", encoding="utf-8") as f:
        json.dump(pro, f, indent=2)
