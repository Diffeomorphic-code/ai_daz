# SPDX-FileCopyrightText: 2025-2025, Thomas Larsson
#
# SPDX-License-Identifier: GPL-2.0-or-later

from .utils import *

#------------------------------------------------------------------------
#    Setup Render
#------------------------------------------------------------------------

class DAI_OT_SetupRender(DAIPropsOperator):
    bl_idname = "dai.setup_render"
    bl_label = "Setup Render"
    bl_description = "Setup render"
    bl_options = {'UNDO'}

    type : EnumProperty(
        items = [('OPEN_POSE', "OpenPose", "OpenPose"),
                 ('DEPTH', "Depth", "Depth")],
        name = "Type")

    size : EnumProperty(
        items = [('512x512', "512x512", "512x512"),
                 ('1024x1024', "1024x1024", "1024x1024"),
                 ('1280x768', "1280x768", "1280x768"),
                 ('768x1280', "768x1280", "768x1280")],
        name = "Size")

    def run(self, context):
        scn = context.scene
        vly = context.view_layer
        if self.type == 'OPEN_POSE':
            scn.cycles.samples = 64
            vly.use_pass_combined = True
            scn.use_nodes = False
            scn.world.color = (0,0,0)
        elif self.type == 'DEPTH':
            scn.cycles.samples = 1
            vly.use_pass_combined = False
            add_depth_nodes(scn)
        x,y = self.size.split("x")
        scn.render.resolution_x = int(x)
        scn.render.resolution_y = int(y)


def add_depth_nodes(scn):
    scn.use_nodes = True
    tree = scn.node_tree
    tree.nodes.clear()
    rlayers = tree.nodes.new(type="CompositorNodeRLayers")
    rlayers.location = (0, 0)
    norm = tree.nodes.new(type="CompositorNodeNormalize")
    norm.location = (400, 0)
    tree.links.new(rlayers.outputs["Depth"], norm.inputs["Value"])
    invert = tree.nodes.new(type="CompositorNodeInvert")
    invert.location = (600, 0)
    tree.links.new(norm.outputs["Value"], invert.inputs["Color"])
    composite = tree.nodes.new(type="CompositorNodeComposite")
    composite.location = (800, 0)
    tree.links.new(invert.outputs["Color"], composite.inputs["Image"])

#------------------------------------------------------------------------
#    Initialize
#------------------------------------------------------------------------

classes = [
    DAI_OT_SetupRender,
]

def register():
    for cls in classes:
        print("REG", cls)
        bpy.utils.register_class(cls)

def unregister():
    for cls in classes:
        bpy.utils.unregister_class(cls)
