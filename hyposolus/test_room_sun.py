from hyposolus.common import *
from ursina.editor.level_editor import LevelEditor



app = Ursina()

level_editor = LevelEditor(enabled=False)
level_editor.goto_scene(1,0)
# level_editor.edit_mode = False


app.run()
