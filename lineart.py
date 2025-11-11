# SPDX-FileCopyrightText: 2025-2025, Thomas Larsson
#
# SPDX-License-Identifier: GPL-2.0-or-later

from .utils import *

#------------------------------------------------------------------------
#    Setup Render
#------------------------------------------------------------------------

class DAI_OT_MakeLineartMaterial(DAIPropsOperator):
    bl_idname = "dai.make_lineart_material"
    bl_label = "Make Lineart Material"
    bl_description = "Make lineart material and assign it to selected objects"

    color : FloatVectorProperty(
        name = "Color",
        subtype = "COLOR",
        size = 4,
        min = 0.0,
        max = 1.0,
        default = (0.1, 0.1, 0.5, 1)
    )

    def draw(self, context):
        self.layout.prop(self, "color")

    def run(self, context):
        vly = context.view_layer
        for ob in vly.objects:
            if ob.type == 'MESH' and ob.select_get():
                assign_lineart_material(ob, self.color)


def assign_lineart_material(ob, color):
    ob.data.materials.clear()
    mat = bpy.data.materials.new("%s Lines" % ob.name)
    mat.diffuse_color = color
    mat.use_nodes = True
    if mat and mat.node_tree:
        for node in mat.node_tree.nodes:
            if node.type == 'BSDF_PRINCIPLED':
                node.inputs["Base Color"].default_value = color
    ob.data.materials.append(mat)

#------------------------------------------------------------------------
#    Initialize
#------------------------------------------------------------------------

classes = [
    DAI_OT_MakeLineartMaterial,
]

def register():
    for cls in classes:
        print("REG", cls)
        bpy.utils.register_class(cls)

def unregister():
    for cls in classes:
        bpy.utils.unregister_class(cls)
