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
                 ('DEPTH', "Depth", "Depth"),
                 ('LINES', "Lines", "Line art")],
        name = "Type",
        default = 'LINES')

    size : EnumProperty(
        items = [('512x512', "512x512", "512x512"),
                 ('1024x1024', "1024x1024", "1024x1024"),
                 ('1280x768', "1280x768", "1280x768"),
                 ('768x1280', "768x1280", "768x1280")],
        name = "Size")

    def run(self, context):
        if self.type == 'OPEN_POSE':
            add_open_pose(context)
        elif self.type == 'DEPTH':
            add_depth_nodes(context)
        elif self.type == 'LINES':
            add_line_nodes(context)
        scn = context.scene
        x,y = self.size.split("x")
        scn.render.resolution_x = int(x)
        scn.render.resolution_y = int(y)


def add_open_pose(context):
    scn = context.scene
    scn.cycles.samples = 64
    vly.use_pass_combined = True
    scn.use_nodes = False
    scn.world.color = (0,0,0)


def get_compositing_node_group(scn, gname):
    if BLENDER4:
        scn.use_nodes = True
        tree = scn.node_tree
    else:
        if gname not in bpy.data.node_groups.keys():
            bpy.ops.node.new_compositing_node_group(name=gname)
        tree = bpy.data.node_groups[gname]
        scn.compositing_node_group = tree
    tree.nodes.clear()
    return tree


def add_depth_nodes(context):
    scn = context.scene
    vly = context.view_layer
    scn.cycles.samples = 1
    scn.render.use_freestyle = False
    vly.use_pass_combined = False
    set_objects_alpha(vly, 1.0)
    tree = get_compositing_node_group(scn, "Depth")

    rlayers = tree.nodes.new(type="CompositorNodeRLayers")
    rlayers.location = (0, 0)

    norm = tree.nodes.new(type="CompositorNodeNormalize")
    norm.location = (300, 0)
    tree.links.new(rlayers.outputs["Depth"], norm.inputs["Value"])

    #invert = tree.nodes.new(type="CompositorNodeInvert")
    #invert.location = (600, 0)
    #tree.links.new(norm.outputs["Value"], invert.inputs["Color"])

    rgb =  tree.nodes.new(type="CompositorNodeCurveRGB")
    rgb.location = (500, 0)
    cu = rgb.mapping.curves[3]
    cu.points[0].location = (1, 0)
    cu.points[-1].location = (0, 1)
    cu.points.new(0.5, 0.25)
    tree.links.new(norm.outputs["Value"], rgb.inputs["Image"])

    if BLENDER4:
        composite = tree.nodes.new(type="CompositorNodeComposite")
    else:
        composite = tree.nodes.new(type="NodeGroupOutput")
    composite.location = (800, 0)
    tree.links.new(rgb.outputs["Image"], composite.inputs["Image"])


def add_line_nodes(context):
    scn = context.scene
    vly = context.view_layer
    scn.cycles.samples = 1
    scn.render.use_freestyle = True
    set_objects_alpha(vly, 0.0)
    vly.use_pass_combined = True
    tree = get_compositing_node_group(scn, "Lineart")

    rlayers = tree.nodes.new(type="CompositorNodeRLayers")
    rlayers.location = (0, 0)

    norm = tree.nodes.new(type="CompositorNodeNormalize")
    norm.location = (300, 0)
    tree.links.new(rlayers.outputs["Image"], norm.inputs["Value"])

    rgb =  tree.nodes.new(type="CompositorNodeCurveRGB")
    rgb.location = (500, 0)
    cu = rgb.mapping.curves[3]
    cu.points[0].location = (0, 0)
    cu.points[-1].location = (1, 1)
    cu.points.new(0.4, 0.0)
    cu.points.new(0.6, 1.0)
    for pt in cu.points:
        pt.handle_type = 'VECTOR'
    tree.links.new(norm.outputs["Value"], rgb.inputs["Image"])

    if BLENDER4:
        composite = tree.nodes.new(type="CompositorNodeComposite")
    else:
        composite = tree.nodes.new(type="NodeGroupOutput")
    composite.location = (800, 0)
    tree.links.new(rgb.outputs["Image"], composite.inputs["Image"])


def set_objects_alpha(vly, value):
    for ob in vly.objects:
        if ob.type == 'MESH' and ob.select_get():
            for mat in ob.data.materials:
                if mat and mat.node_tree:
                    for node in mat.node_tree.nodes:
                        if node.type == 'BSDF_PRINCIPLED':
                            node.inputs["Alpha"].default_value = value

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
