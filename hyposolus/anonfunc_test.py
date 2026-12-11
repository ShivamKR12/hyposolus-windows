# -*- coding: anonfunc -*-
from ursina import *


app = Ursina()

button.on_click = def():
    print("Clicked!")

app.run()