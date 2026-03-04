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

    def draw(self, context):
        self.layout.operator("dai.make_open_pose")
        self.layout.operator("dai.make_lineart_material")
        self.layout.separator()
        self.layout.operator("dai.setup_resolution")
        self.layout.separator()
        self.layout.operator("dai.setup_standard")
        self.layout.operator("dai.setup_openpose")
        self.layout.operator("dai.setup_depthmap")
        self.layout.operator("dai.setup_mask")
        self.layout.operator("dai.setup_lineart")


class DAI_PT_Debug(bpy.types.Panel):
    bl_label = "Debug"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "DAI"
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        self.layout.operator("dai.save_mesh")
        self.layout.operator("dai.load_mesh")
        self.layout.operator("dai.make_meshes")
        self.layout.operator("dai.make_material")
        self.layout.operator("dai.save_masks")
        self.layout.operator("dai.make_masks")

#-------------------------------------------------------------
#   Initialize
#-------------------------------------------------------------

classes = [
    DAI_PT_Main,
    DAI_PT_Debug,
]


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in classes:
        bpy.utils.unregister_class(cls)