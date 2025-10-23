# SPDX-FileCopyrightText: 2025-2025, Thomas Larsson
#
# SPDX-License-Identifier: GPL-2.0-or-later

import bpy
from .utils import *
from .buildnumber import BUILD

#------------------------------------------------------------------------
#    DAI Main Panel
#------------------------------------------------------------------------

class DAI_PT_Main(bpy.types.Panel):
    bl_label = "DAZ AI (version 5.0.0.%04d)" % BUILD
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "DAI"
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        return


    def draw(self, context):
        rig = context.object
        scn = context.scene

        self.layout.operator("dai.make_open_pose")
        self.layout.operator("dai.setup_render")
        self.layout.separator()
        self.layout.operator("dai.save_mesh")
        self.layout.operator("dai.load_mesh")
        self.layout.operator("dai.make_meshes")
        self.layout.operator("dai.make_material")

#-------------------------------------------------------------
#   Initialize
#-------------------------------------------------------------

classes = [
    DAI_PT_Main,
]


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in classes:
        bpy.utils.unregister_class(cls)