from ursina import *
from ursina.editor.level_editor import LevelEditor, ClassSpawner
from hyposolus.player import Player
from hyposolus.third_person_controller import ThirdPersonController
from hyposolus.enemy import Enemy
from ursina.prefabs.first_person_controller import FirstPersonController
# from prefabs.enemy_placeholder import EnemyPlaceholder


app = Ursina()

level_editor = LevelEditor()
level_editor.class_menu.available_classes |= {'FirstPersonController':FirstPersonController, 'ThirdPersonController':ThirdPersonController, 'Player':Player, 'Enemy':Entity}
level_editor.goto_scene(0,0)
level_editor.edit_mode = False

app.run()
