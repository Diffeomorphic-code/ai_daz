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

    scale : FloatVectorProperty(
        name = "Scale",
        default = (1,1,1))

    def run(self, context):
        coll = context.collection
        ob = load_mesh(self.mtype, self.mtype, Matrix(), Vector((0,0,0)), self.scale)
        coll.objects.link(ob)


def load_mesh(mtype, name, mat=None, head=None, scale=None):
    struct = load_settings(mtype)
    verts = struct["verts"]
    faces = struct["faces"]
    if mat:
        diag = Matrix.Diagonal(scale)
        mat = diag @ mat.to_3x3()
        verts = [mat@Vector(co) + head for co in verts]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for f in me.polygons:
        f.use_smooth = True
    return bpy.data.objects.new(name, me)


#------------------------------------------------------------------------
#    Make bone mesh
#------------------------------------------------------------------------

class DAI_OT_MakeMeshes(DAIPropsOperator):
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
        s = pb.bone.length
        scale = (s,s,s)
        mtype = "bone"
    elif btype == "joint":
        matrix = Matrix()
        center = pb.bone.head_local
        scale = (0.02, 0.02, 0.02)
        mtype = "ball"
    elif btype == "end":
        matrix = Matrix()
        center = pb.bone.tail_local
        scale = (0.02, 0.02, 0.02)
        mtype = "ball"
    ob = load_mesh(mtype, "%s:%s" % (pb.name, btype), matrix, center, scale)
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

class DAI_OT_MakeMaterial(DAIPropsOperator):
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
#    Setup Render
#------------------------------------------------------------------------

class DAI_OT_SetupRender(DAIOperator):
    bl_idname = "dai.setup_render"
    bl_label = "Setup Render"
    bl_description = "Setup render"
    bl_options = {'UNDO'}

    def run(self, context):
        scn = context.scene
        scn.world.color = (0,0,0)



#------------------------------------------------------------------------
#    Initialize
#------------------------------------------------------------------------

classes = [
    DAI_OT_SaveMesh,
    DAI_OT_LoadMesh,
    DAI_OT_MakeMeshes,
    DAI_OT_MakeMaterial,
    DAI_OT_SetupRender,
]

def register():
    for cls in classes:
        print("REG", cls)
        bpy.utils.register_class(cls)

def unregister():
    for cls in classes:
        bpy.utils.unregister_class(cls)
