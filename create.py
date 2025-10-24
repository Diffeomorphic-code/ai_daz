# SPDX-FileCopyrightText: 2025-2025, Thomas Larsson
#
# SPDX-License-Identifier: GPL-2.0-or-later

from .utils import *
from mathutils import Vector, Matrix

#------------------------------------------------------------------------
#    Save mesh
#------------------------------------------------------------------------

class DAI_OT_SaveMesh(DAIOperator, IsMesh):
    bl_idname = "dai.save_mesh"
    bl_label = "Save Mesh"
    bl_description = "Save active mesh data"
    bl_options = {'UNDO'}

    def run(self, context):
        save_mesh(context.object)


def save_mesh(ob):
    struct = {}
    type = ob.name.lower()
    struct["name"] = type
    struct["verts"] = [tuple(v.co) for v in ob.data.vertices]
    struct["faces"] = [tuple(f.vertices) for f in ob.data.polygons]
    save_settings(name, struct)

#------------------------------------------------------------------------
#    Load mesh
#------------------------------------------------------------------------

class DAI_OT_LoadMesh(DAIPropsOperator):
    bl_idname = "dai.load_mesh"
    bl_label = "Load Mesh"
    bl_description = "Load a named mesh"
    bl_options = {'UNDO'}

    mtype : EnumProperty(
        items = [("bone", "bone", "bone"),
                 ("ball", "ball", "ball")],
        name = "Type")

    prescale : FloatProperty(
        name = "Prescale",
        default = 0.5)

    scale : FloatProperty(
        name = "Scale",
        default = 1.0)

    def run(self, context):
        coll = context.collection
        ob = load_mesh(self.mtype, self.mtype, Matrix(), Vector((0,0,0)), self.prescale, self.scale)
        coll.objects.link(ob)


def load_mesh(mtype, name, mat=None, head=None, prescale=None, scale=None):
    struct = load_settings(mtype)
    verts = struct["verts"]
    faces = struct["faces"]
    if prescale:
        diag = Matrix.Diagonal((prescale, 1, prescale))
        verts = [diag @ Vector(co) for co in verts]
    if mat:
        diag = Matrix.Diagonal((scale, scale, scale))
        mat = diag @ mat.to_3x3()
        verts = [mat@co + head for co in verts]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for f in me.polygons:
        f.use_smooth = True
    return bpy.data.objects.new(name, me)


#------------------------------------------------------------------------
#    Make bone mesh
#------------------------------------------------------------------------

class DAI_OT_MakeMeshes(DAIPropsOperator, IsArmature):
    bl_idname = "dai.make_meshes"
    bl_label = "Make Meshes"
    bl_description = "Make meshes for bones"
    bl_options = {'UNDO'}

    btype : EnumProperty(
        items = [("bone", "bone", "bone"),
                 ("joint", "joint", "joint"),
                 ("end", "end", "end")],
        name = "Type")

    def run(self, context):
        rig = context.object
        for pb in rig.pose.bones:
            make_mesh(self.btype, pb, rig, context.collection)


def make_mesh(btype, pb, rig, coll):
    if btype == "bone":
        matrix = pb.bone.matrix_local
        center = pb.bone.head_local
        scale = pb.bone.length
        prescale = 0.5/scale**0.5
        mtype = "bone"
    elif btype == "joint":
        matrix = Matrix()
        center = pb.bone.head_local
        prescale = 1
        scale = 0.02
        mtype = "ball"
    elif btype == "end":
        matrix = Matrix()
        center = pb.bone.tail_local
        prescale = 1
        scale = 0.02
        mtype = "ball"
    ob = load_mesh(mtype, "%s:%s" % (pb.name, btype), matrix, center, prescale, scale)
    coll.objects.link(ob)
    ob.parent = rig
    ob.parent_type = 'BONE'
    ob.parent_bone = pb.name
    ob.matrix_parent_inverse = pb.matrix.inverted()
    ob.matrix_world = Matrix()
    return ob

#------------------------------------------------------------------------
#    Make material
#------------------------------------------------------------------------

class DAI_OT_MakeMaterial(DAIPropsOperator, IsMesh):
    bl_idname = "dai.make_material"
    bl_label = "Make Material"
    bl_description = "Make material"
    bl_options = {'UNDO'}

    mname : StringProperty(
        name = "Name",
        default = "Material")

    rgb : FloatVectorProperty(
        name = "RGB",
        default = (1,0,0))

    def run(self, context):
        mat = make_material(self.mname, self.rgb)
        print(mat)
        ob = context.object
        if ob:
            ob.data.materials.append(mat)


def make_material(mname, rgb):
    color = list(rgb) + [1]
    mat = bpy.data.materials.new(mname)
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    mat.diffuse_color = color
    emit = tree.nodes.new(type = "ShaderNodeEmission")
    emit.inputs["Color"].default_value = color
    emit.inputs["Strength"].default_value = 0.5
    output = tree.nodes.new(type = "ShaderNodeOutputMaterial")
    tree.links.new(emit.outputs[0], output.inputs["Surface"])
    return mat


#------------------------------------------------------------------------
#    Save masks
#------------------------------------------------------------------------

class DAI_OT_SaveMasks(DAIOperator, IsMesh):
    bl_idname = "dai.save_masks"
    bl_label = "Save Masks"
    bl_options = {'UNDO'}

    def run(self, context):
        ob = context.object

        struct = {}
        struct["name"] = ob.data.name
        struct["fingerprint"] = [len(ob.data.vertices), len(ob.data.edges), len(ob.data.polygons)]
        groups = struct["groups"] = {}
        for vgname in ["Left Hand", "Right Hand"]:
            index = ob.vertex_groups[vgname].index
            vnums = [v.index for v in ob.data.vertices for g in v.groups if g.group == index]
            print(vgname, len(vnums))
            groups[vgname] = vnums
        path = "meshes/%s" % ob.data.name.replace(" ", "_").lower()
        save_settings(path, struct)

#------------------------------------------------------------------------
#    Create masks
#------------------------------------------------------------------------

class DAI_OT_MakeMasks(DAIOperator, IsMesh):
    bl_idname = "dai.make_masks"
    bl_label = "Make Masks"
    bl_options = {'UNDO'}

    def run(self, context):
        make_masks(context.object)


def make_masks(ob):
    def find_mesh_data(ob):
        for file in get_settings_files("meshes"):
            struct = load_settings(file)
            finger = struct["fingerprint"]
            if (finger[0] == len(ob.data.vertices) and
                finger[1] == len(ob.data.edges) and
                finger[2] == len(ob.data.polygons)):
                return struct

    struct = find_mesh_data(ob)
    if struct is None:
        raise DAIError("Unknown mesh type")
    print("Found mesh", struct["name"])

    def add_mask(gname, vnums):
        vgrp = ob.vertex_groups.new(name=gname)
        for vn in vnums:
            vgrp.add([vn], 1.0, 'REPLACE')
        mod = ob.modifiers.new(gname, 'MASK')
        mod.vertex_group = gname
        return mod

    vnumsall = []
    for gname, vnums in struct["groups"].items():
        mod = add_mask(gname, vnums)
        mod.show_viewport = mod.show_render = False
        vnumsall += vnums
    nverts = len(ob.data.vertices)
    vnums = [vn for vn in range(nverts) if vn not in vnumsall]
    mod = add_mask("Body", vnums)
    mod.invert_vertex_group = True



#------------------------------------------------------------------------
#    Initialize
#------------------------------------------------------------------------

classes = [
    DAI_OT_SaveMesh,
    DAI_OT_LoadMesh,
    DAI_OT_MakeMeshes,
    DAI_OT_MakeMaterial,
    DAI_OT_SaveMasks,
    DAI_OT_MakeMasks,
]

def register():
    for cls in classes:
        print("REG", cls)
        bpy.utils.register_class(cls)

def unregister():
    for cls in classes:
        bpy.utils.unregister_class(cls)
