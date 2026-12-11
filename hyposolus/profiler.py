from panda3d.core import loadPrcFileData
loadPrcFileData("", "want-pstats #t")
loadPrcFileData("", "pstats-tcp-port 5185")
loadPrcFileData("", "pstats-python-profiler 1")

from direct.showbase.ShowBase import ShowBase
from panda3d.core import PStatClient

class MyApp(ShowBase):
    def __init__(self):
        super().__init__()
        PStatClient.connect('127.0.0.1', 5185)
        self.taskMgr.add(self.spinTask, "SpinTask")

    def spinTask(self, task):
        self.render.setH(self.render.getH() + 1)
        return task.cont

app = MyApp()
app.run()