#  DAZ AI Tools
#  Copyright (c) 2025-2025, Thomas Larsson
#
#  This program is free software: you can redistribute it and/or modify
#  it under the terms of the GNU General Public License as published by
#  the Free Software Foundation, either version 2 of the License, or
#  (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#
#  You should have received a copy of the GNU General Public License
#  along with this program.  If not, see <https://www.gnu.org/licenses/>.

bl_info = {
    "name": "DAZ AI Tools",
    "author": "Thomas Larsson",
    "version": (5,0,0),
    "blender": (5,0,0),
    "location": "UI > DAZAI",
    "description": "AI tools for DAZ characters",
    "warning": "",
    "doc_url": "https://bitbucket.org/Diffeomorphic/ai_daz/wiki/Home",
    "tracker_url": "https://bitbucket.org/Diffeomorphic/import_daz/issues?status=new&status=open",
    "category": "General"}

Modules = ["utils", "panel", "openpose", "create", "lineart", "render"]

Register = ["panel", "openpose", "create", "lineart", "render"]

if "bpy" in locals():
    print("Reloading DAZ AI Tools v %d.%d.%d" % bl_info["version"])
    if bpy.app.version < (5,0,0):
        import imp
    else:
        import importlib as imp
    for modname in Modules:
        exec("imp.reload(%s)" % modname)
else:
    print("Loading DAZ AI Tools v %d.%d.%d" % bl_info["version"])
    import bpy
    for modname in Modules:
        exec("from . import %s" % modname)

#----------------------------------------------------------
#   Register
#----------------------------------------------------------

classes = [
    utils.ErrorOperator,
    utils.MessageOperator,
]

def register():
    for modname in Register:
        exec("%s.register()" % modname)
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for modname in Register:
        exec("%s.unregister()" % modname)
    for cls in classes:
        bpy.utils.unregister_class(cls)

if __name__ == "__main__":
    register()

print("DAZ AI Tools loaded")
