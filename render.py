# SPDX-FileCopyrightText: 2025-2025, Thomas Larsson
#
# SPDX-License-Identifier: GPL-2.0-or-later

from .utils import *

#------------------------------------------------------------------------
#    Setup OpenPose
#------------------------------------------------------------------------

Resolutions = {
    "SDXL" : [
        (704, 1408), (704, 1344), (768, 1344), (768, 1280),
        (832, 1216), (832, 1152),  (896, 1152), (896, 1088),
        (896, 1088), (960, 1088), (960, 1024), (1024, 1024),
        (1024, 960), (1088, 960), (1088, 896), (1152, 896),
        (1152, 832), (1216, 832), (1280, 768), (1344, 768),
        (1344, 704), (1408, 704), (1472, 704), (1536, 640),
        (1600, 640), (1664, 576), (1728, 576)
    ]
}

def getResolutions(scn, context):
    enums = []
    for x,y in Resolutions["SDXL"]:
        enum = "%dx%d" % (x,y)
        enums.append((enum, enum, enum))
    return enums


class DAI_OT_SetupResolution(DAIPropsOperator):
    bl_idname = "dai.setup_resolution"
    bl_label = "Setup Resolution"
    bl_options = {'UNDO'}

    resolution : EnumProperty(
        items = getResolutions,
        name = "Resolution")

    def run(self, context):
        scn = context.scene
        self.set_resolution(scn)

    def set_resolution(self, scn):
        x,y = self.resolution.split("x")
        print("XY", x, y)
        scn.render.resolution_x = int(x)
        scn.render.resolution_y = int(y)


#------------------------------------------------------------------------
#    Setup Render
#------------------------------------------------------------------------

class SetupRender(DAIPropsOperator):
    def get_compositing_node_group(self, scn, gname):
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


    def set_objects_alpha(self, vly, value):
        for ob in vly.objects:
            if ob.type == 'MESH':
                for mat in ob.data.materials:
                    if mat and mat.node_tree:
                        for node in mat.node_tree.nodes:
                            if node.type == 'BSDF_PRINCIPLED':
                                node.inputs["Alpha"].default_value = value


    def set_world_color(self, scn, color):
        world = scn.world
        world.color = color
        if world.use_nodes:
            for node in world.node_tree.nodes:
                if node.type == 'BACKGROUND':
                    node.inputs["Color"].default_value[0:3] = color

#------------------------------------------------------------------------
#    Setup Standard
#------------------------------------------------------------------------

class DAI_OT_SetupStandard(SetupRender):
    bl_idname = "dai.setup_standard"
    bl_label = "Setup Standard Render"
    bl_options = {'UNDO'}

    def run(self, context):
        scn = context.scene
        vly = context.view_layer
        self.add_standard(scn, vly)
        self.add_standard_nodes(scn)

    def add_standard(self, scn, vly):
        scn.cycles.samples = 16
        scn.render.use_freestyle = False
        vly.use_pass_combined = True
        scn.use_nodes = False
        self.set_world_color(scn, (0.1, 0.1, 0.1))
        self.set_objects_alpha(vly, 1.0)

    def add_standard_nodes(self, scn):
        tree = self.get_compositing_node_group(scn, "Standard")
        rlayers = tree.nodes.new(type="CompositorNodeRLayers")
        rlayers.location = (0, 0)

        if BLENDER4:
            composite = tree.nodes.new(type="CompositorNodeComposite")
        else:
            composite = tree.nodes.new(type="NodeGroupOutput")
        composite.location = (300, 0)
        tree.links.new(rlayers.outputs["Image"], composite.inputs["Image"])

#------------------------------------------------------------------------
#    Setup OpenPose
#------------------------------------------------------------------------

class DAI_OT_SetupOpenPose(SetupRender):
    bl_idname = "dai.setup_openpose"
    bl_label = "Setup OpenPose"
    bl_options = {'UNDO'}

    def run(self, context):
        scn = context.scene
        add_open_pose(scn)

    def add_open_pose(scn):
        scn.cycles.samples = 64
        vly.use_pass_combined = True
        scn.use_nodes = False
        self.set_world_color(scn, (0,0,0))

#------------------------------------------------------------------------
#    Setup Depth Map
#------------------------------------------------------------------------

class MaskDepth(SetupRender):
    def run(self, context):
        scn = context.scene
        vly = context.view_layer
        self.setup_depthmap(scn, vly)
        self.add_depth_nodes(scn)


    def setup_depthmap(self, scn, vly):
        scn.cycles.samples = 1
        scn.render.use_freestyle = False
        vly.use_pass_combined = False
        self.set_objects_alpha(vly, 1.0)


    def add_depth_nodes(self, scn):
        tree = self.get_compositing_node_group(scn, "Depth")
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
        cu.points[0].location = self.points[0]
        cu.points[-1].location = self.points[-1]
        for x,y in self.points[1:-1]:
            cu.points.new(x, y)
        tree.links.new(norm.outputs["Value"], rgb.inputs["Image"])

        if BLENDER4:
            composite = tree.nodes.new(type="CompositorNodeComposite")
        else:
            composite = tree.nodes.new(type="NodeGroupOutput")
        composite.location = (800, 0)
        tree.links.new(rgb.outputs["Image"], composite.inputs["Image"])



class DAI_OT_SetupDepthMap(MaskDepth):
    bl_idname = "dai.setup_depthmap"
    bl_label = "Setup Depth Map"
    bl_options = {'UNDO'}

    points = [ (0, 1), (0.5, 0.25), (1, 0) ]


class DAI_OT_SetupMask(MaskDepth):
    bl_idname = "dai.setup_mask"
    bl_label = "Setup Mask"
    bl_options = {'UNDO'}

    points = [ (0, 1), (0.9, 1), (1, 0) ]

#------------------------------------------------------------------------
#    Setup Line Art
#------------------------------------------------------------------------

class DAI_OT_SetupLineart(SetupRender):
    bl_idname = "dai.setup_lineart"
    bl_label = "Setup Line Art"
    bl_options = {'UNDO'}

    use_invert : BoolProperty(
        name = "Invert",
        description = "White lines on black background",
        default = False)

    use_colors : BoolProperty(
        name = "Colors",
        description = "Use different colors for different characters",
        default = True)

    def draw(self, context):
        self.layout.prop(self, "use_invert")
        self.layout.prop(self, "use_colors")


    def run(self, context):
        scn = context.scene
        vly = context.view_layer
        self.set_freestyle(scn, vly)
        self.add_line_nodes(scn)


    def set_freestyle(self, scn, vly):
        scn.cycles.samples = 1
        scn.render.use_freestyle = True
        self.set_objects_alpha(vly, 0.0)
        wcolor = ((0,0,0) if self.use_invert else (1,1,1))
        self.set_world_color(scn, wcolor)
        vly.use_pass_combined = True

        lineset = vly.freestyle_settings.linesets.active
        print(lineset)
        linestyle = lineset.linestyle
        linestyle.color = (0,0,0)
        for mod in list(linestyle.color_modifiers):
            linestyle.color_modifiers.remove(mod)
        if self.use_colors:
            mod = linestyle.color_modifiers.new("Material", 'MATERIAL')
        print(mod)


    def add_line_nodes(self, scn):
        tree = self.get_compositing_node_group(scn, "Lineart")
        rlayers = tree.nodes.new(type="CompositorNodeRLayers")
        rlayers.location = (0, 0)

        if self.use_invert:
            norm = tree.nodes.new(type="CompositorNodeNormalize")
            norm.location = (300, 0)
            tree.links.new(rlayers.outputs["Image"], norm.inputs["Value"])

        rgb =  tree.nodes.new(type="CompositorNodeCurveRGB")
        rgb.location = (500, 0)
        cu = rgb.mapping.curves[3]
        if self.use_invert:
            cu.points[0].location = (0, 1)
            cu.points[-1].location = (1, 0)
            cu.points.new(0.4, 1.0)
            cu.points.new(0.6, 0.0)
        else:
            cu.points[0].location = (0, 0)
            cu.points[-1].location = (1, 1)
            cu.points.new(0.4, 0.0)
            cu.points.new(0.6, 1.0)
        for pt in cu.points:
            pt.handle_type = 'VECTOR'

        if self.use_invert:
            tree.links.new(norm.outputs["Value"], rgb.inputs["Image"])
        else:
            tree.links.new(rlayers.outputs["Image"], rgb.inputs["Image"])

        if BLENDER4:
            composite = tree.nodes.new(type="CompositorNodeComposite")
        else:
            composite = tree.nodes.new(type="NodeGroupOutput")
        composite.location = (800, 0)
        tree.links.new(rgb.outputs["Image"], composite.inputs["Image"])

#------------------------------------------------------------------------
#    Initialize
#------------------------------------------------------------------------

classes = [
    DAI_OT_SetupResolution,
    DAI_OT_SetupStandard,
    DAI_OT_SetupOpenPose,
    DAI_OT_SetupDepthMap,
    DAI_OT_SetupMask,
    DAI_OT_SetupLineart,
]

def register():
    for cls in classes:
        print("REG", cls)
        bpy.utils.register_class(cls)

def unregister():
    for cls in classes:
        bpy.utils.unregister_class(cls)
