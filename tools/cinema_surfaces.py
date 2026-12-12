"""Native Cycles materials for Lacuna's editable cinema set. Units are metres."""

# Nominal roughness, relief depth and relief strength.
MASONRY = {
    "stone":   (.54, .0060, .35),
    "brick":   (.71, .0052, .37),
    "plaster": (.76, .0045, .45),
    "granite": (.41, .0028, .26),
    "marble":  (.23, .0011, .14),
}

# Clean reflectance, surface deposit, coverage, clean and dirty roughness.
ALLOYS = {
    "bronze": ((.65, .38, .20), (.028, .167, .123), .88, .29, .57),
    "brass":  ((.87, .55, .20), (.048, .096, .074), .57, .22, .46),
    "gold":   ((.98, .73, .34), (.162, .080, .027), .20, .16, .30),
    "iron":   ((.37, .33, .30), (.141, .049, .021), .70, .38, .67),
}


class Finish:
    """Replace the simple surface texture while retaining its mesh pigments."""

    def __init__(self, mat):
        self.tree = mat.node_tree
        nodes = self.tree.nodes
        self.shader = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
        self.output = next(n for n in nodes if n.type == 'OUTPUT_MATERIAL')
        pigment = next(n for n in nodes if n.type == 'VERTEX_COLOR')
        for n in list(nodes):
            if n not in (pigment, self.shader, self.output):
                nodes.remove(n)
        self.paint = pigment.outputs["Color"]
        self.p = self.node("TexCoord", "Object coordinates").outputs["Object"]

    def node(self, kind, label):
        n = self.tree.nodes.new("ShaderNode" + kind)
        n.label = label
        n.width = max(n.width, 185)
        return n

    def feed(self, output, target):
        if hasattr(output, "is_output"):
            self.tree.links.new(output, target)
        else:
            if isinstance(output, tuple) and len(output) == 3:
                output = (*output, 1.0) if target.type == "RGBA" else output
            target.default_value = output

    def noise(self, name, scale, detail, stretch=None, distortion=.16):
        coords = self.p
        if stretch:
            m = self.node("VectorMath", name + " • spacing")
            m.operation = 'MULTIPLY'
            self.feed(coords, m.inputs[0])
            self.feed(stretch, m.inputs[1])
            coords = m.outputs[0]
        n = self.node("TexNoise", name)
        self.feed(coords, n.inputs["Vector"])
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = .54
        n.inputs["Distortion"].default_value = distortion
        return n.outputs["Fac"]

    def remap(self, name, field, lo, hi, a=0, b=1):
        m = self.node("MapRange", name)
        m.interpolation_type = 'SMOOTHSTEP'
        for i, x in enumerate((field, lo, hi, a, b)):
            self.feed(x, m.inputs[i])
        return m.outputs[0]

    def mix(self, name, weight, a, b, mode='MIX'):
        m = self.node("MixRGB", name)
        m.blend_type = mode
        for i, x in enumerate((weight, a, b)):
            self.feed(x, m.inputs[i])
        return m.outputs[0]

    def damp(self, grain, low, high):
        # The waterline stays level as the skiff heels and rocks.
        point = self.node("NewGeometry", "World position")
        xyz = self.node("SeparateXYZ", "Height above water")
        self.feed(point.outputs["Position"], xyz.inputs[0])
        jitter = self.remap("Tide edge", grain, .26, .74, -.048, .048)
        edge = self.node("Math", "Wicking")
        edge.operation = 'ADD'
        self.feed(xyz.outputs["Z"], edge.inputs[0])
        self.feed(jitter, edge.inputs[1])
        return self.remap("Damp band", edge.outputs[0], low, high, 1, 0)

    def bump(self, name, field, depth, strength, normal=None):
        n = self.node("Bump", name)
        n.inputs["Distance"].default_value = depth
        n.inputs["Strength"].default_value = strength
        self.feed(field, n.inputs["Height"])
        if normal is not None:
            self.feed(normal, n.inputs["Normal"])
        return n.outputs[0]

    def masonry(self, kind):
        rough, depth, strength = MASONRY[kind]
        seep = self.noise("Vertical seepage", 2.8, 4, (1, 1, .19), .33)
        wet = self.damp(seep, .065, .42)
        stain = self.remap("Mineral runnels", seep, .28, .54, .53, 1.0)
        base = self.mix("Absorbed pigments", .85, self.paint, stain, 'MULTIPLY')
        if kind == "marble":
            folds = self.noise("Calcite folds", 1.44, 5, (1.1, .71, 2.1), .94)
            vein = self.node("ValToRGB", "Iron and quartz veins")
            ramp = vein.color_ramp
            ramp.elements[0].color = (.74, .75, .79, 1)
            for x, rgb in ((.42, (.90, .85, .79)), (.449, (.38, .28, .21)),
                           (.458, (.96, .91, .82)), (.47, (.84, .83, .81))):
                ramp.elements.new(x).color = (*rgb, 1)
            self.feed(folds, vein.inputs[0])
            base = self.mix("Veined marble", .80, base, vein.outputs[0], 'MULTIPLY')
        scale, stretch = {
            "stone": (10, (1, 1, 4.2)), "brick": (22, (1, 1, 1.8)),
            "marble": (19, (1, 1.4, 1)), "plaster": (12, None),
            "granite": (62, None),
        }[kind]
        pores = self.noise("Quarried grain", scale, 3.2, stretch)
        grain = self.remap("Cavities", pores, .30, .57, .55, 1.08)
        base = self.mix("Cut surface", .26 if kind == 'marble' else .75,
                        base, grain, 'MULTIPLY')
        color = self.mix("Wet edge", wet, base, (.49, .56, .48), 'MULTIPLY')
        polish = self.remap("Patchy polish", pores, .27, .73, rough+.09, rough-.065)
        r = self.mix("Wet reflection", wet, polish, (.17, .17, .17))
        normal = self.bump("Stone relief", grain, depth, strength)
        grit = self.noise("Pores", 143, 1.6)
        normal = self.bump("Mineral grains", grit, .0011, .44*strength, normal)
        return color, r, normal

    def alloy(self, kind):
        clean, deposit, share, rough, patina = ALLOYS[kind]
        aging = self.noise("Tarnish islands", 5.2, 5, distortion=.53)
        planish = self.noise("Hammered surface", 41, 2.3)
        cuts = self.noise("Polishing lines", 27, 1.8, (.81, 1, 19), .08)
        coverage = self.mix("Broken margins", .28, aging, planish)
        mask = self.remap("Surface deposit", coverage, .338, .535, share, 0)
        # Keep the original blue-green borders legible on the clock.
        base = self.mix("Burnished alloy", .20 if kind == "bronze" else .48,
                        self.paint, clean)
        color = self.mix("Oxide" if kind != "gold" else "Recess dirt", mask, base, deposit)
        exposed = self.remap("Exposed metal", mask, 0, 1, .985, .035)
        self.feed(exposed, self.shader.inputs["Metallic"])
        polish = self.remap("Local polish", cuts, .26, .74, rough+.095, rough-.04)
        r = self.mix("Tarnished reflection", mask, polish, (patina,)*3)
        normal = self.bump("Planishing", planish, .0018, .21)
        normal = self.bump("Scores", cuts, .00019, .12, normal)
        return color, r, normal

    def wood(self):
        annual = self.noise("Growth bands", 3.1, 3.4, (9, .56, 13), .64)
        fibers = self.noise("Longitudinal fibres", 17, 2.6, (8, .8, 19), .13)
        wet = self.damp(annual, .041, .154)
        tone = self.remap("Latewood", annual, .28, .65, .54, 1.22)
        fine = self.remap("Torn pores", fibers, .34, .57, .57, 1.15)
        base = self.mix("Heartwood", .84, self.paint, tone, 'MULTIPLY')
        base = self.mix("Fine grain", .65, base, fine, 'MULTIPLY')
        color = self.mix("Wet timbers", wet, base, (.54, .51, .42), 'MULTIPLY')
        gloss = self.remap("Worn varnish", annual, .31, .68, .47, .28)
        r = self.mix("Damp varnish", wet, gloss, (.18, .18, .18))
        self.shader.inputs["Coat Weight"].default_value = .16
        self.shader.inputs["Coat Roughness"].default_value = .28
        normal = self.bump("Annual ridges", annual, .0023, .19)
        normal = self.bump("Split fibres", fibers, .00063, .21, normal)
        self.feed(normal, self.shader.inputs["Coat Normal"])
        return color, r, normal

    def connect(self, color, roughness, normal):
        self.feed(color, self.shader.inputs["Base Color"])
        self.feed(roughness, self.shader.inputs["Roughness"])
        self.feed(normal, self.shader.inputs["Normal"])
        # Align by longest distance to the output, with shared sources on the
        # left. Leave extra vertical space for the texture controls.
        levels = {}
        def visit(n, depth):
            if levels.get(n, -1) >= depth:
                return
            levels[n] = depth
            for port in n.inputs:
                for link in port.links:
                    visit(link.from_node, depth+1)
        visit(self.output, 0)
        rows = {}
        for n, col in levels.items():
            n.location = (480 - 305*col, -rows.get(col, 0))
            rows[col] = rows.get(col, 0) + {
                'TEX_NOISE': 480, 'NEW_GEOMETRY': 425, 'TEX_COORD': 330,
                'VALTORGB': 355, 'BSDF_PRINCIPLED': 800,
            }.get(n.type, 335)


def finish_materials(library):
    """Apply finishes to the shared material library after mesh import."""
    for kind, mat in library.items():
        if kind in MASONRY:
            f = Finish(mat)
            f.connect(*f.masonry(kind))
        elif kind in ALLOYS:
            f = Finish(mat)
            f.connect(*f.alloy(kind))
        elif kind == 'wood':
            f = Finish(mat)
            f.connect(*f.wood())
        elif kind in ('rope', 'cloth', 'leaf', 'water'):
            nodes = mat.node_tree.nodes
            shader = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
            if kind == "water":
                shader.inputs["Transmission Weight"].default_value = .72
                shader.inputs["Roughness"].default_value = .077
                for n in nodes:
                    if n.type == 'BUMP':
                        n.inputs["Strength"].default_value = .23
                        n.inputs["Distance"].default_value = .012
            elif kind == "leaf":
                shader.inputs["Roughness"].default_value = .39
                shader.inputs["Subsurface Weight"].default_value = .08
                shader.inputs["Subsurface Scale"].default_value = .0011
            else:
                shader.inputs["Sheen Weight"].default_value = .20 if kind == 'cloth' else .13
                shader.inputs["Roughness"].default_value = .74 if kind == 'cloth' else .65
