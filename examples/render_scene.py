"""Run inside Blender with --factory-startup."""
import bpy
s = bpy.context.scene
s.render.engine = 'CYCLES'
s.cycles.device = 'CPU'
s.cycles.samples = 4
s.cycles.use_denoising = False
s.render.resolution_x = 320
s.render.resolution_y = 180
s.render.resolution_percentage = 100
cube = bpy.data.objects['Cube']
for frame, angle in [(1, 0.0), (12, 1.0)]:
    cube.rotation_euler.z = angle
    cube.keyframe_insert(data_path='rotation_euler', frame=frame)
