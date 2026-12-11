# window.borderless = False
# window.always_on_top = True
# window.forced_aspect_ratio = 16/9
# window.position = (2000,0)
# window.fullscreen=True
# gamepad.main_gamepad_index = 1
# gamepad.connect_all()
# window.size = (1920,1080)
# window.position = (1154, 42-30)

from ursina import texture_importer
# texture_importer.textureless = True

# from ursina import mesh_importer
# from ursina.mesh_importer import load_model as _load_model

# def load_cube(name, folder=None, use_deepcopy=True):
#     return _load_model('cube')

# mesh_importer.load_model = load_cube


import builtins
from inspect import getframeinfo, stack
original_print = print
from ursina.input_handler import held_keys

def print_wrap(*args, **kwargs):
    if not held_keys['alt']:
        original_print(*args, **kwargs)
        return
    caller = getframeinfo(stack()[1][0])
    clickable_link = f"{caller.filename}:{caller.lineno}"  # Use column 1 as a default
    original_print(f"\033[90m{clickable_link}:\033[0m", *args, **kwargs)

builtins.print = print_wrap