bl_info = {
    "name": "VRM Shapekey Utils",
    "author": "nwkarste",
    "version": (2, 0, 0),
    "blender": (5, 0, 1),
    "description": "Adds operators: 'Copy and mirror shapekey' and 'Copy all shapekeys to VRM' and assign materials from vertex groups",
    "warning": "",
    "wiki_url": "",
    "category": "'Mesh",
}

import bpy
import bmesh
import time


arkitShapes = [
    "browDownLeft",
    "browDownRight",
    "browInnerUp",
    "browOuterUpLeft",
    "browOuterUpRight",
    "cheekPuff",
    "cheekSquintLeft",
    "cheekSquintRight",
    "eyeBlinkLeft",
    "eyeBlinkRight",
    "eyeLookDownLeft",
    "eyeLookDownRight",
    "eyeLookInLeft",
    "eyeLookInRight",
    "eyeLookOutLeft",
    "eyeLookOutRight",
    "eyeLookUpLeft",
    "eyeLookUpRight",
    "eyeSquintLeft",
    "eyeSquintRight",
    "eyeWideLeft",
    "eyeWideRight",
    "jawForward",
    "jawLeft",
    "jawOpen",
    "jawRight",
    "mouthClose",
    "mouthDimpleLeft",
    "mouthDimpleRight",
    "mouthFrownLeft",
    "mouthFrownRight",
    "mouthFunnel",
    "mouthLeft",
    "mouthLowerDownLeft",
    "mouthLowerDownRight",
    "mouthPressLeft",
    "mouthPressRight",
    "mouthPucker",
    "mouthRight",
    "mouthRollLower",
    "mouthRollUpper",
    "mouthShrugLower",
    "mouthShrugUpper",
    "mouthSmileLeft",
    "mouthSmileRight",
    "mouthStretchLeft",
    "mouthStretchRight",
    "mouthUpperUpLeft",
    "mouthUpperUpRight",
    "noseSneerLeft",
    "noseSneerRight",
    "tongueOut",
]

vrmShapes = [
    "A",
    "I",
    "U",
    "E",
    "O",
    "Blink",
    "Joy",
    "Angry",
    "Sorrow",
    "Fun",
    "Look Up",
    "Look Down",
    "Look Left",
    "Look Right",
    "Blink_L",
    "Blink_R"
]


class MESH_OT_AddArkitShapekeys(bpy.types.Operator):
    """Adds empty Arkit shapekeys to the mesh"""
    bl_idname = "mesh.arkit_shapekeys"
    bl_label = "Add Arkit Shapekeys"


    @classmethod
    def poll(cls, context):
        obj = context.active_object
        return obj is not None and obj.type == 'MESH'


    def execute(self, context):
        if not bpy.context.object.data.shape_keys:
            bpy.context.active_object.shape_key_add(name="Basis")
        for shapekey in arkitShapes:
            bpy.context.active_object.shape_key_add(name=shapekey)
        self.report({'INFO'},"52 ARKIT SHAPEKEYs ADDED!")

        return{'FINISHED'}


class MESH_OT_ShapeKeyCopyMirror(bpy.types.Operator):
    """Creates a shapekeys based on selected shapekey and mirrors"""
    bl_idname = "mesh.shapekey_copy_mirror"
    bl_label = "Copy and mirror"


    @classmethod
    def poll(cls, context):
            return context.active_object.active_shape_key is not None

    def execute(self, context):
        context = bpy.context
        obj = context.object
        shape_name = obj.active_shape_key.name
        target_idx = obj.active_shape_key_index+1
        bpy.ops.object.shape_key_copy()
        obj.data.shape_keys.key_blocks[target_idx].name = self.mirrorName(str(shape_name))
        bpy.ops.object.shape_key_mirror()
        self.report({'INFO'},"MIRRORED SHAPE KEY ADDED!")

        return{'FINISHED'}

    def mirrorName(self, name: str):
        pairs = [
            ("Left", "Right"),
            ("_L", "_R"),
            ("_l", "_r")
            ]
        for pair in pairs:
            left = pair[0]
            right = pair[1]
            if name.endswith(left):
                return right.join(name.rsplit(left, 1))
            if name.endswith(right):
                return left.join(name.rsplit(right, 1))
        return name


    def moveShapekeyToPosition(self, idx: int):
        current = bpy.context.object.active_shape_key_index
        direction = 'UP'
        if idx > current:
            direction = 'DOWN'
        for i in range(abs(idx-current)):
            bpy.ops.object.shape_key_move(type=direction)


class MESH_OT_SymmetrizeShapekey(bpy.types.Operator):
    """Symmetrize the shapekey"""
    bl_idname = "mesh.symmetrize_shapekey"
    bl_label = "Symmetrize shapekey"
    bl_options = {'REGISTER', 'UNDO'}

    # Operator properties for user selection in the UI
    direction: bpy.props.EnumProperty(
        name = "Direction",
        items=[
            ('NEGATIVE', "Negative", "Symmetrize the shapeky from left to right"),
            ('POSITIVE', "Positive", "Symmetrize the shapekey from right to left"),
        ],
        default='NEGATIVE',
        description="The direction along the axis for selection"
    )


    @classmethod
    def poll(cls, context):
        # Only enable the operator with an active object
        return context.active_object is not None


    def execute(self, context):
        # Find the first 3D View area and its window region
        current_mode = bpy.context.object.mode
        bpy.ops.object.mode_set(mode='OBJECT', toggle=False)
        obj = context.active_object
        current_idx = obj.active_shape_key_index
        temp_idx = current_idx+1
        bpy.ops.object.shape_key_copy()
        temp_key = obj.data.shape_keys.key_blocks[temp_idx]
        name = temp_key.name
        bpy.ops.object.shape_key_mirror()
        context.object.active_shape_key_index = current_idx
        bpy.ops.object.mode_set(mode='EDIT', toggle=False)
        direction = self.direction
        self.select_side_of_origin(context, 'X', direction)
        bpy.ops.mesh.blend_from_shape(shape=name, blend=1, add=False)
        bpy.ops.object.mode_set(mode='OBJECT', toggle=False)
        context.object.active_shape_key_index = temp_idx
        context.object.shape_key_remove(key=temp_key)
        bpy.ops.object.mode_set(mode=current_mode)
        self.report({'INFO'}, f"Symmetrized the shapekey on the {self.direction} X axis.")
        return {'FINISHED'}


    def select_side_of_origin(self, context, axis, direction):
        obj = context.active_object
        mesh = obj.data

        # Get object origin location in world space
        # Note: object.location is the origin's world position after transforms
        origin_world = obj.location
        
        # Get the inverse of the object's world matrix to transform world coords to local mesh coords
        world_to_local = obj.matrix_world.inverted()
        origin_local = world_to_local @ origin_world

        # Use bmesh for efficient vertex iteration in Edit Mode
        bm = bmesh.from_edit_mesh(mesh)
        
        # Define the axis index (0=X, 1=Y, 2=Z)
        axis_index = {'X': 0, 'Y': 1, 'Z': 2}[axis]
        
        # Define the selection condition
        is_positive = (direction == 'POSITIVE')
        
        selected_count = 0
        for vert in bm.verts:
            # Get the vertex coordinate in local space
            coord = vert.co
            
            # Check if the vertex is on the specified side of the local origin
            if is_positive:
                if coord[axis_index] > origin_local[axis_index]:
                    if not vert.select:
                        vert.select = True
                        selected_count += 1
            else:
                if coord[axis_index] < origin_local[axis_index]:
                    if not vert.select:
                        vert.select = True
                        selected_count += 1

        # Update the mesh in the viewport
        bmesh.update_edit_mesh(mesh)

        self.report({'INFO'}, f"Selected {selected_count} vertices on the {direction} {axis} axis relative to origin.")
        return {'FINISHED'}

class MESH_OT_select_side_of_origin(bpy.types.Operator):
    """Select vertices on one side of the object origin"""
    bl_idname = "mesh.select_side_of_origin"
    bl_label = "Side of Active based on Origin"
    bl_options = {'REGISTER', 'UNDO'}

    # Operator properties for user selection in the UI
    axis: bpy.props.EnumProperty(
        name = "Axis",
        items=[
            ('X', "X", "Select based on the X axis"),
            ('Y', "Y", "Select based on the Y axis"),
            ('Z', "Z", "Select based on the Z axis"),
        ],
        default='X',
        description="The axis to use for selection"
    )
    direction: bpy.props.EnumProperty(
        name = "Direction",
        items=[
            ('POSITIVE', "Positive", "Select vertices with a positive coordinate on the chosen axis relative to the origin"),
            ('NEGATIVE', "Negative", "Select vertices with a negative coordinate on the chosen axis relative to the origin"),
        ],
        default='POSITIVE',
        description="The direction along the axis for selection"
    )

    @classmethod
    def poll(cls, context):
        # Only enable the operator in Edit Mode and with an active object
        return context.mode == 'EDIT_MESH' and context.active_object is not None

    def execute(self, context):
        obj = context.active_object
        mesh = obj.data
        
        # Ensure we are in Edit Mode
        if context.mode != 'EDIT_MESH':
            self.report({'ERROR'}, "Operator needs Edit Mode enabled")
            return {'CANCELLED'}

        # Get object origin location in world space
        # Note: object.location is the origin's world position after transforms
        origin_world = obj.location
        
        # Get the inverse of the object's world matrix to transform world coords to local mesh coords
        world_to_local = obj.matrix_world.inverted()
        origin_local = world_to_local @ origin_world

        # Use bmesh for efficient vertex iteration in Edit Mode
        bm = bmesh.from_edit_mesh(mesh)
        
        # Define the axis index (0=X, 1=Y, 2=Z)
        axis_index = {'X': 0, 'Y': 1, 'Z': 2}[self.axis]
        
        # Define the selection condition
        is_positive = (self.direction == 'POSITIVE')
        
        selected_count = 0
        for vert in bm.verts:
            # Get the vertex coordinate in local space
            coord = vert.co
            
            # Check if the vertex is on the specified side of the local origin
            if is_positive:
                if coord[axis_index] > origin_local[axis_index]:
                    if not vert.select:
                        vert.select = True
                        selected_count += 1
            else:
                if coord[axis_index] < origin_local[axis_index]:
                    if not vert.select:
                        vert.select = True
                        selected_count += 1

        # Update the mesh in the viewport
        bmesh.update_edit_mesh(mesh)

        self.report({'INFO'}, f"Selected {selected_count} vertices on the {self.direction} {self.axis} axis relative to origin.")
        return {'FINISHED'}


class MESH_OT_BlendFromBasisAllShapekeys(bpy.types.Operator):
    """Resets selected vertices to basis position in all shapekeys"""
    bl_idname = "mesh.blend_from_basis_all_shapekeys"
    bl_label = "reset vertices in all unmuted shapekeys"


    @classmethod
    def poll(cls, context):
            active_object = bpy.context.object
            return active_object and context.active_object.type == 'MESH' and active_object.data.shape_keys

    def execute(self, context):
        shapekeys = bpy.context.object.data.shape_keys
        current_shapekey = bpy.context.object.active_shape_key_index
        current_mode = bpy.context.object.mode
        bpy.ops.object.mode_set(mode='EDIT', toggle=False)
        for index, shapekey in enumerate(shapekeys.key_blocks):
            if shapekey.name != "Basis" and not shapekey.lock_shape:
                context.object.active_shape_key_index = index
                bpy.ops.mesh.blend_from_shape(shape='Basis', blend=1, add=False)

        context.object.active_shape_key_index = current_shapekey
        bpy.ops.object.mode_set(mode=current_mode, toggle=False)
        self.report({'INFO'},"RESET SELECTED VERTICES TO BASIS")
        return{'FINISHED'}


class MESH_OT_ShapeKeysToVrm(bpy.types.Operator):
    """Copies arkit shapekeys to vrm addon"""
    bl_idname = "mesh.shapekeys_to_vrm"
    bl_label = "shapekeystovrm"

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        # The vrm module name is not consistent
        potential_vrm_modules = {"bl_ext.user.default.vrm", "bl_ext.blender_org.vrm"}
        if obj is None:
            return False
        if not obj.modifiers:
            return False
        enablelist = [addon.module for addon in bpy.context.preferences.addons]
        return not set(enablelist).isdisjoint(potential_vrm_modules)

    def execute(self, context):
        armature = self.get_armature()
        shapekeys = self.get_shapekeys()

        if armature is None:
            self.report({'INFO'},"Selected object has no valid armature")
            return{'CANCELLED'}

        if shapekeys is None:
            self.report({'INFO'},"Selected object has no shapekeys")
            return{'CANCELLED'}

        is_vrm0 = bpy.data.armatures[armature.data.name].vrm_addon_extension.spec_version == "0.0"
        idx = 0
        vrm_blendshape_names = set()
        if is_vrm0:
            idx = len(bpy.data.armatures.get(armature.data.name).vrm_addon_extension.vrm0.blend_shape_master.blend_shape_groups)
            vrm_blendshape_names = self.get_vrm0_blendshape_names(armature=armature)
        else:
            idx = len(bpy.data.armatures.get(armature.data.name).vrm_addon_extension.vrm1.expressions.custom)
            vrm_blendshape_names = self.get_vrm1_blendshape_names(armature=armature)

        preset_blendshapes = set(vrmShapes)

        vrm_shapekey_set = set(arkitShapes + vrmShapes)
        for shapekey in shapekeys.key_blocks:
            shapekey_name = shapekey.name
            if shapekey_name != "Basis" and shapekey_name not in vrm_blendshape_names:
                if shapekey_name in vrm_shapekey_set:
                    if bpy.data.armatures[armature.data.name].vrm_addon_extension.spec_version == "0.0":
                        self.copy_shapekey_to_vrm0(armature, idx, shapekey_name, preset_blendshapes)
                    else:
                        self.copy_shapekey_to_vrm1(armature, idx, shapekey_name, preset_blendshapes)
                    idx+=1

        self.report({'INFO'},"Shapekeys copied to vrm blendshapes")


        return{'FINISHED'}

    def get_armature(self):
        active_object = bpy.context.object

        # Check if an object is selected
        if active_object is not None:
            # Check if the active object has modifiers
            if active_object.modifiers:
                # Iterate through the modifiers
                for modifier in active_object.modifiers:
                    # Check if the modifier is an Armature modifier
                    if modifier.type == 'ARMATURE':
                        # Get the armature object from the modifier
                        armature_object = modifier.object

                        # Check if the armature object exists
                        if armature_object is not None and armature_object.type == 'ARMATURE':
                            # Access the armature data
                            armature_data = armature_object.data
                            print("Active object's armature:", armature_object.name)
                            if armature_data is not None:
                                return armature_object


    def get_shapekeys(self):
        active_object = bpy.context.object
        if active_object and active_object.type == 'MESH' and active_object.data.shape_keys:
            return active_object.data.shape_keys
        return None

    def get_vrm0_blendshape_names(self, armature):
        armature_data_name = armature.data.name
        blendshapes = bpy.data.armatures.get(armature_data_name).vrm_addon_extension.vrm0.blend_shape_master.blend_shape_groups
        vrm_blendshapes = set()
        for blendshape in blendshapes:
            vrm_blendshapes.add(blendshape.name)
        return vrm_blendshapes

    def get_vrm1_blendshape_names(self, armature):
        armature_data_name = armature.data.name
        blendshapes = bpy.data.armatures.get(armature_data_name).vrm_addon_extension.vrm1.expressions.all_name_to_expression_dict().keys()
        return blendshapes

    def copy_shapekey_to_vrm0(self, armature, idx, shapekey_name, preset_blendshapes):
        object = bpy.context.object
        armature_name = armature.name
        armature_data_name = armature.data.name
        bpy.ops.vrm.add_vrm0_blend_shape_group(armature_object_name=armature_name, name=shapekey_name)
        bpy.ops.vrm.add_vrm0_blend_shape_bind(armature_object_name=armature_name, blend_shape_group_index=idx)
        blend_shape_group = bpy.data.armatures.get(armature_data_name).vrm_addon_extension.vrm0.blend_shape_master.blend_shape_groups[idx]
        blend_shape_group.binds[0].mesh.bpy_object=object
        blend_shape_group.binds[0].index=shapekey_name
        if shapekey_name in preset_blendshapes:
            blend_shape_group.preset_name=shapekey_name.lower()


    def copy_shapekey_to_vrm1(self, armature, idx, shapekey_name, preset_blendshapes):
        object = bpy.context.object
        armature_name = armature.name
        armature_data_name = armature.data.name
        bpy.ops.vrm.add_vrm1_expressions_custom_expression(armature_object_name=armature_name, custom_expression_name=shapekey_name)
        bpy.ops.vrm.add_vrm1_expression_morph_target_bind(armature_object_name=armature_name, expression_name=shapekey_name)
        morph_target_binds = bpy.data.armatures.get(armature_data_name).vrm_addon_extension.vrm1.expressions.custom[idx].morph_target_binds
        morph_target_binds[0].node.bpy_object=object
        morph_target_binds[0].index=shapekey_name



class AssignMaterials:
    def assignMaterial(self, prefix):
        obj = bpy.context.object

        materials = {}
        for x, slot in enumerate(obj.material_slots):
            material = slot.material
            if material:
                materials[material.name] = x

        current_mode = obj.mode
        bpy.ops.object.mode_set(mode='EDIT', toggle=False)
        for x, group in enumerate(obj.vertex_groups):
            print("Vertex Group:", group.name)
            if group.name.startswith(prefix):
                if group.name in materials:
                    obj.vertex_groups.active_index=x
                    bpy.ops.object.vertex_group_select()
                    obj.active_material_index = materials[group.name]
                    bpy.ops.object.material_slot_assign()
                    bpy.ops.object.vertex_group_deselect()

        bpy.ops.object.mode_set(mode=current_mode)
        return 'FINISHED'

def menu_func(self, context):
    self.layout.operator(MESH_OT_ShapeKeyCopyMirror.bl_idname)
    self.layout.operator(MESH_OT_SymmetrizeShapekey.bl_idname)

# ADD PANEL
class PT_VrmUtils(bpy.types.Panel):
    """Creates a Panel in the object data properties window"""
    bl_label = "Vrm Utils"
    bl_idname = "MESH_PT_vrm_util"
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = "data"


    @classmethod
    def poll(cls, context):
        return bpy.context.active_object.type == 'MESH'


    def draw(self, context):
        self.layout.separator()
        self.layout.operator(MESH_OT_AddArkitShapekeys.bl_idname, text="Add 52 arkit shapekeys", icon="DOT")
        self.layout.operator(MESH_OT_ShapeKeysToVrm.bl_idname, text="Map shapekeys to vrm blendshapes", icon="DOT")
        self.layout.operator(MESH_OT_BlendFromBasisAllShapekeys.bl_idname, text="Reset selected vertices to basis in all blendshapes", icon="DOT")


classes = (
    MESH_OT_AddArkitShapekeys,
    MESH_OT_ShapeKeyCopyMirror,
    MESH_OT_SymmetrizeShapekey,
    MESH_OT_BlendFromBasisAllShapekeys,
    MESH_OT_ShapeKeysToVrm,
    PT_VrmUtils,
)


def register():
    from bpy.utils import register_class
    for cls in classes:
        register_class(cls)
    bpy.types.MESH_MT_shape_key_context_menu.append(menu_func)


def unregister():
    from bpy.utils import unregister_class
    for cls in reversed(classes):
        unregister_class(cls)
    bpy.types.MESH_MT_shape_key_context_menu.remove(menu_func)


if __name__ == "__main__":
    register()
