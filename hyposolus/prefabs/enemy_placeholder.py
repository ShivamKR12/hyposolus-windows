from ursina import *
from ursina.editor.level_editor import LevelEditor, ClassSpawner

class EnemyPlaceholder(ClassSpawner):
    default_values = ClassSpawner.default_values | dict(model='sphere', color=color.violet, origin_y=-.5, scale=1.5, collider='box')
    def __init__(self, **kwargs):
        super().__init__(**__class__.default_values | kwargs)


if __name__ == '__main__':
    app = Ursina()

    EnemyPlaceholder()
    EditorCamera()

    app.run()
