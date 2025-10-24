# SPDX-FileCopyrightText: 2025-2025, Thomas Larsson
#
# SPDX-License-Identifier: GPL-2.0-or-later

import bpy
from .utils import *

#------------------------------------------------------------------------
#    OpenPose
#------------------------------------------------------------------------

class DAI_OT_MakeOpenPose(DAIOperator, IsArmature):
    bl_idname = "dai.make_open_pose"
    bl_label = "Make OpenPose"
    bl_description = "Create an OpenPose rig for the active rig"
    bl_options = {'UNDO'}

    def run(self, context):
        rig = context.object
        coll = bpy.data.collections.new(name=rig.name)
        context.collection.children.link(coll)
        make_open_pose(context, rig, coll)


def make_open_pose(context, rig, coll):
    def find_rig_data(rig):
        for file in get_settings_files("rigs"):
            struct = load_settings(file)
            match = True
            for idx,bname in struct["joints"]:
                match = match and (bname in rig.data.bones.keys())
            if match:
                print("MATCH", file)
                return struct["name"], struct["joints"]
        return None, []

    rigname,rigdata = find_rig_data(rig)
    if not rigname:
        raise DAIError("No matching rig found")

    struct = load_settings("openpose")
    coords = {}
    orgnames = {}
    for idx,bname in rigdata:
        bone = rig.data.bones[bname]
        coords[idx] = bone.head_local.copy()
        orgnames[idx] = bname

    amt = bpy.data.armatures.new("%s_OpenPose" % rig.data.name)
    oprig = bpy.data.objects.new("%s_OpenPose" % rig.name, amt)
    coll.objects.link(oprig)
    activate_object(context, oprig)
    set_mode('EDIT')
    parents = {}
    for head,tail,bname,color in struct["links"]:
        eb = oprig.data.edit_bones.new(bname)
        eb.head = coords[head]
        eb.tail = coords[tail]
        eb.parent = parents.get(head)
        parents[tail] = eb
    set_mode('OBJECT')

    from .create import make_material
    materials = {}
    for color,rgb in struct["colors"].items():
        materials[color] = make_material(color, rgb)

    from .create import make_mesh
    joints = {}
    for head,tail,bname,color in struct["links"]:
        pb = oprig.pose.bones[bname]
        cns = copy_location(pb, orgnames[head], rig)
        cns = stretch_to(pb, orgnames[tail], rig)
        ob = make_mesh("bone", pb, oprig, coll)
        ob.data.materials.append(materials[color])
        if head not in joints.keys():
            ob = make_mesh("joint", pb, oprig, coll)
            joints[head] = ob
        if len(pb.children) == 0:
            ob = make_mesh("end", pb, oprig, coll)
            joints[tail] = ob

    for idx,color in struct["joints"]:
        ob = joints[idx]
        ob.data.materials.append(materials[color])
    oprig.hide_set(True)


def copy_location(pb, target, rig, space='WORLD'):
    cns = pb.constraints.new('COPY_LOCATION')
    cns.name = "Copy Location %s" % target
    cns.target = rig
    cns.subtarget = target
    cns.owner_space = space
    cns.target_space = space
    return cns


def stretch_to(pb, target, rig):
    cns = pb.constraints.new('STRETCH_TO')
    cns.name = "StretchTo %s" % target
    cns.target = rig
    cns.subtarget = target
    cns.volume = "NO_VOLUME"
    return cns

#------------------------------------------------------------------------
#    Initialize
#------------------------------------------------------------------------

classes = [
    DAI_OT_MakeOpenPose,
]

def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in classes:
        bpy.utils.unregister_class(cls)
