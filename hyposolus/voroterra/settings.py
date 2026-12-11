# window.borderless = False
# window.always_on_top = True
# window.forced_aspect_ratio = 16/9
# window.position = (2000,0)
from ursina import window
# window.size = (1920,1080)
# window.position = (1154, 42-30)

import builtins
from inspect import getframeinfo, stack
from ursina import held_keys
original_print = print

def print_wrap(*args, **kwargs):
    if not held_keys['alt']:
        original_print(*args, **kwargs)
        return
    caller = getframeinfo(stack()[1][0])
    clickable_link = f"{caller.filename}:{caller.lineno}"  # Use column 1 as a default
    original_print(f"\033[90m{clickable_link}:\033[0m", *args, **kwargs)
    
builtins.print = print_wrap