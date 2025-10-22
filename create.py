# SPDX-FileCopyrightText: 2025-2025, Thomas Larsson
#
# SPDX-License-Identifier: GPL-2.0-or-later

import bpy
from .utils import *


class DAI_OT_SaveMesh(DAIOperator, IsMesh):
    bl_idname = "dai.save_mesh"
    bl_label = "Save Mesh"
    bl_description = "Save active mesh data"

    def run(self, context):
        save_mesh(context.object)


def save_mesh(ob):
    struct = {}
    name = ob.name.lower()
    struct["name"] = name
    struct["verts"] = [tuple(v.co) for v in ob.data.vertices]
    struct["faces"] = [tuple(f.vertices) for f in ob.data.polygons]
    save_settings(name, struct)

#------------------------------------------------------------------------
#    Initialize
#------------------------------------------------------------------------

classes = [
    DAI_OT_SaveMesh,
]

def register():
    for cls in classes:
        print("REG", cls)
        bpy.utils.register_class(cls)

def unregister():
    for cls in classes:
        bpy.utils.unregister_class(cls)
