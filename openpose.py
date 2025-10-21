# SPDX-FileCopyrightText: 2025-2025, Thomas Larsson
#
# SPDX-License-Identifier: GPL-2.0-or-later

import bpy
import json
import os
from .utils import *

def loadSettings(name):
    folder = os.path.dirname(__file__)
    print("FF", folder)
    path = os.path.join(folder, "data", "%s.json" % name)
    print("PP", path)
    with open(path) as fp:
        return json.load(fp)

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
        coll = context.collection
        struct = loadSettings("openpose")
        joints = struct["joints"]
        links = struct["links"]
        coords = {}
        orgnames = {}
        for idx,bname in struct["G38"]:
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
