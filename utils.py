# SPDX-FileCopyrightText: 2016-2025, Thomas Larsson
#
# SPDX-License-Identifier: GPL-2.0-or-later

import bpy
import os
import json
from math import pi

D = pi/180


def load_settings(name):
    folder = os.path.dirname(__file__)
    print("FF", folder)
    path = os.path.join(folder, "data", "%s.json" % name)
    print("PP", path)
    with open(path) as fp:
        return json.load(fp)


def save_settings(name, struct):
    folder = os.path.dirname(__file__)
    path = os.path.join(folder, "data", "%s.json" % name)
    with open(path, 'w', encoding='utf-8') as fp:
        json.dump(struct, fp)
    print("%s saved" % path)

#-------------------------------------------------------------
#   Utility functions
#-------------------------------------------------------------

def propRef(prop):
    return '["%s"]' % prop

def isPropRef(prop):
    return (prop[0:2] == '["' and prop[-2:] == '"]')

def baseRef(prop):
    if isPropRef(prop):
        return prop[2:-2]
    else:
        return prop

def isKeyed(rig, pb, path):
    if rig.animation_data:
        act = rig.animation_data.action
        if act:
            if pb:
                path = ('pose.bones["%s"].%s' % (pb.name, path))
            for fcu in act.fcurves:
                if fcu.data_path == path:
                    return True
    return False


def isDrvBone(string):
    return (string[-3:] == "Drv" or string[-5:] == "(drv)")


def activateObject(context, ob):
    if ob is None:
        return False
    try:
        ob.hide_viewport = False
        ob.hide_set(False)
        context.view_layer.objects.active = ob
        bpy.ops.object.mode_set(mode='OBJECT')
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        return True
    except:
        print("Could not activate", ob.name)
        return False


def setMode(mode):
    try:
        bpy.ops.object.mode_set(mode=mode)
    except RuntimeError as err:
        from .error import DazError
        raise DAIError(str(err))

#-------------------------------------------------------------
#   Progress
#-------------------------------------------------------------

def startProgress(string):
    print(string + " (0%)")
    wm = bpy.context.window_manager
    wm.progress_begin(0, 100)

def endProgress(string):
    print(string + " (100%)")
    wm = bpy.context.window_manager
    wm.progress_end()

def showProgress(n, frame, nFrames, step=20):
    pct = (100.0*n)/nFrames
    if n % step == 0:
        print("%d (%.1f " % (int(frame), pct) + "%)")
    wm = bpy.context.window_manager
    wm.progress_update(int(pct))

#-------------------------------------------------------------
#   Error handling
#-------------------------------------------------------------

def clearErrorMessage():
    global theMessage, theErrorLines
    theMessage = ""
    theErrorLines = []

clearErrorMessage()

def getErrorMessage():
    """getErrorMessage()

    Returns:
    The error message from previous operator invokation if it raised
    an error, or the empty string if the operator exited without errors.
    """
    global theMessage
    return theMessage


class DAIError(Exception):
    def __init__(self, value):
        global theErrorLines, theMessage
        theMessage = value
        theErrorLines = (
            theMessage.split("\n")
            )
        print("*** DAI Error ***")
        for line in theErrorLines:
            print(line)

    def __str__(self):
        return repr(theMessage)


class DAIMessage(Exception):
    def __init__(self, value):
        global theErrorLines, theMessage
        theMessage = value
        theErrorLines = theMessage.split("\n")
        print(theMessage)


def displayMessage(msg):
    #raise DAIMessage(msg)
    print(msg)


class DAIPopup(bpy.types.Operator):
    def execute(self, context):
        return {'RUNNING_MODAL'}

    def invoke(self, context, event):
        wm = context.window_manager
        wm.progress_end()
        return wm.invoke_props_dialog(self)

    def draw(self, context):
        global theErrorLines
        for line in theErrorLines:
            self.layout.label(text=line)


class ErrorOperator(DAIPopup):
    bl_idname = "dai.error"
    bl_label = "DAI Error"


class MessageOperator(DAIPopup):
    bl_idname = "dai.message"
    bl_label = "DAI"


def checkVisible(rig):
    if not (rig and rig.visible_get()):
        raise DAIError("%s is not visible in viewport" % rig.name)


def setMode(mode, errmsg=None):
    try:
        bpy.ops.object.mode_set(mode=mode)
    except RuntimeError as err:
        if errmsg:
            err = errmsg
        raise DAIError(str(err))

#-------------------------------------------------------------
#   Execute
#-------------------------------------------------------------

print("XX", "UTIL")

class IsMesh:
    @classmethod
    def poll(self, context):
        return (context.object and context.object.type == 'MESH')

class IsArmature:
    @classmethod
    def poll(self, context):
        return (context.object and context.object.type == 'ARMATURE')


class DAIOperator(bpy.types.Operator):
    def execute(self, context):
        clearErrorMessage()
        self.prequel(context)
        try:
            self.run(context)
        except DAIError:
            bpy.ops.dai.error('INVOKE_DEFAULT')
        except DAIMessage:
            bpy.ops.dai.message('INVOKE_DEFAULT')
        except KeyboardInterrupt:
            global theErrorLines
            theErrorLines = ["Keyboard interrupt"]
            bpy.ops.dai.error('INVOKE_DEFAULT')
        finally:
            self.sequel(context)
        return{'FINISHED'}

    def prequel(self, context):
        return None

    def sequel(self, context):
        pass

    def run(self, context):
        pass



class DAIPropsOperator(DAIOperator):
    def invoke(self, context, event):
        clearErrorMessage()
        wm = context.window_manager
        return wm.invoke_props_dialog(self)

