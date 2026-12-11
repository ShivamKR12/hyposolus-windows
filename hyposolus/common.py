import time
import random
import math
import sys
from pathlib import Path
from copy import copy, deepcopy

from ursina import Entity, load_blender_scene, Texture, Text, input_handler, Ursina, held_keys, color, Quad, generate_properties_for_class, every, scene, camera, hsv, copy, camel_to_snake, Tooltip, dedent, load_texture, rotate_around_point_2d, Vec2, Vec3, Animation, EditorCamera, mouse, Func, Sequence, Wait, application, curve, Audio, window, destroy, FrameAnimation3d, invoke, DirectionalLight, Sky, after, raycast, Cone, Circle, distance_xz, grid_layout, music_system, distance, duplicate, load_model, Array2D, enumerate_2d, distance_2d, lerp_exponential_decay, slerp_exponential_decay, LoopingList, Draggable, Array3D, enumerate_3d, lerp, make_gradient

from ursina import print_warning, print_on_screen

from ursina.prefabs.ursfx import ursfx
from ursina.prefabs.particle_system import ParticleSystem, play_particle_system
from ursina.prefabs.radial_menu import RadialMenu
from ursina.shaders import lit_with_shadows_shader, unlit_shader
from ursina.shaders.fresnel_shader import fresnel_shader
from ursina.shaders import transition_shader

from ursina import Button
from ursina.models.procedural.nine_slice import NineSlice
from ursina.physics import PhysicsEntity, physics_handler
# from hyposolus.hyposolus_button import JuicyButton as Button
from hyposolus.matcap_with_shadows_shader import matcap_shader
from hyposolus import savesystem
from hyposolus.elements import Elements