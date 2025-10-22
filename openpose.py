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
        make_open_pose(context, context.object, context.collection)


def make_open_pose(context, rig, coll):
    struct = loadSettings("openpose")
    print("SS", struct.keys())
    joints = struct["joints"]
    links = struct["links"]

    def find_rig_data(rig, struct):
        for rigname,data in struct.items():
            match = True
            for idx,bname in data:
                match = match and (bname in rig.data.bones.keys())
            if match:
                print("MATCH", rigname)
                return rigname, data
        return None, []

    rigname,rigdata = find_rig_data(rig, struct["rigs"])
    if not rigname:
        raise DAIError("No matching rig found")

    coords = {}
    orgnames = {}
    for idx,bname in rigdata:
        bone = rig.data.bones[bname]
        coords[idx] = bone.head_local.copy()
        orgnames[idx] = bname

    amt = bpy.data.armatures.new("%s_OpenPose" % rig.data.name)
    oprig = bpy.data.objects.new("%s_OpenPose" % rig.name, amt)
    coll.objects.link(oprig)
    activateObject(context, oprig)
    setMode('EDIT')
    for head,tail,bname,color in struct["links"]:
        eb = oprig.data.edit_bones.new(bname)
        eb.head = coords[head]
        eb.tail = coords[tail]
    setMode('OBJECT')

    for head,tail,bname,color in struct["links"]:
        pb = oprig.pose.bones[bname]
        cns = copyLocation(pb, orgnames[head], rig)
        cns = stretchTo(pb, orgnames[tail], rig)



def copyLocation(pb, target, rig, space='WORLD'):
    cns = pb.constraints.new('COPY_LOCATION')
    cns.name = "Copy Location %s" % target
    cns.target = rig
    cns.subtarget = target
    cns.owner_space = space
    cns.target_space = space
    return cns


def stretchTo(pb, target, rig):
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
        print("REG", cls)
        bpy.utils.register_class(cls)

def unregister():
    for cls in classes:
        bpy.utils.unregister_class(cls)
