import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton, QVBoxLayout, QWidget, QLabel
from PyQt5.QtOpenGL import QGLWidget
from PyQt5.QtCore import Qt
from OpenGL.GL import *
from OpenGL.GLU import *
import pycuber as pc

# 魔方面颜色映射
color_map = {
    "yellow": (1, 1, 0),
    "white":  (1, 1, 1),
    "red":    (1, 0, 0),
    "blue":   (0, 0, 1),
    "green":  (0, 0.5, 0),
    "orange": (1, 0.5, 0),
}

# PyCuber 的默认颜色
default_color_map = {
    "white": "white",   
    "yellow": "yellow", 
    "red": "blue",
    "green": "red",
    "blue": "orange",
    "orange": "green",
}

class CubeGLWidget(QGLWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.cube = pc.Cube()
        self.scramble_formula = None
        self.randomize_callback = None  # 用于更新公式
        self.randomize_cube()

        self.xRot = 30
        self.yRot = -40
        self.lastPos = None

    def initializeGL(self):
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_CULL_FACE)
        glClearColor(0.95, 0.95, 0.95, 1)

    def resizeGL(self, w, h):
        glViewport(0, 0, w, h)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(45.0, w / h if h != 0 else 1.0, 1.0, 100.0)
        glMatrixMode(GL_MODELVIEW)

    def paintGL(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        glTranslatef(0.0, 0.0, -10.0)
        glRotatef(self.xRot, 1.0, 0.0, 0.0)
        glRotatef(self.yRot, 0.0, 1.0, 0.0)
        self.draw_cube()

    def randomize_cube(self):
        self.scramble_formula = pc.formula.Formula()
        self.scramble_formula.random()
        self.cube = pc.Cube()
        self.cube(self.scramble_formula)
        print(self.cube)
        self.update()
        if self.randomize_callback:
            self.randomize_callback(str(self.scramble_formula))

    def draw_face(self, color, vertices):
        glColor3fv(color)
        glBegin(GL_QUADS)
        for v in vertices:
            glVertex3fv(v)
        glEnd()

    def draw_cubie(self, x, y, z, stickers):
        size = 0.95
        half = size / 2
        faces = {
            "F": [(x-half,y-half,z+half), (x+half,y-half,z+half),
                  (x+half,y+half,z+half), (x-half,y+half,z+half)],
            "B": [(x+half,y-half,z-half), (x-half,y-half,z-half),
                  (x-half,y+half,z-half), (x+half,y+half,z-half)],
            "U": [(x-half,y+half,z+half), (x+half,y+half,z+half),
                  (x+half,y+half,z-half), (x-half,y+half,z-half)],
            "D": [(x-half,y-half,z-half), (x+half,y-half,z-half),
                  (x+half,y-half,z+half), (x-half,y-half,z+half)],
            "L": [(x-half,y-half,z-half), (x-half,y-half,z+half),
                  (x-half,y+half,z+half), (x-half,y+half,z-half)],
            "R": [(x+half,y-half,z+half), (x+half,y-half,z-half),
                  (x+half,y+half,z-half), (x+half,y+half,z+half)]
        }
        for face, verts in faces.items():
            if face in stickers:
                self.draw_face(color_map[stickers[face]], verts)
    
    def draw_cube(self):
        for face in "UDFBLR":
            face_matrix = self.cube.get_face(face)
            for i in range(3):
                for j in range(3):
                    color = default_color_map[face_matrix[i][j].colour]
                    if face == "F":
                        self.draw_cubie(j-1, 1-i, 1, {"F": color})
                    elif face == "B":
                        self.draw_cubie(1-j, 1-i, -1, {"B": color})
                    elif face == "U":
                        self.draw_cubie(j-1, 1, i-1, {"U": color})
                    elif face == "D":
                        self.draw_cubie(j-1, -1, 1-i, {"D": color})
                    elif face == "L":
                        self.draw_cubie(-1, 1-i, j-1, {"L": color})
                    elif face == "R":
                        self.draw_cubie(1, 1-i, 1-j, {"R": color})

    # 鼠标事件处理
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.lastPos = event.pos()

    def mouseMoveEvent(self, event):
        if self.lastPos is None:
            return
        dx = event.x() - self.lastPos.x()
        dy = event.y() - self.lastPos.y()
        self.xRot += dy
        self.yRot += dx
        self.lastPos = event.pos()
        self.update()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("3D Rubik's Cube")

        # 显示公式的 QLabel
        self.label_formula = QLabel("打乱公式: ")
        self.label_formula.setWordWrap(True)
        self.label_formula.setFixedHeight(50)

        # OpenGL 魔方
        self.glWidget = CubeGLWidget()
        self.glWidget.randomize_callback = self.update_formula  # 设置回调
        self.glWidget.randomize_callback(self.glWidget.scramble_formula)

        # 随机打乱按钮
        self.button = QPushButton("随机打乱")
        self.button.clicked.connect(self.glWidget.randomize_cube)

        # 布局
        layout = QVBoxLayout()
        layout.addWidget(self.label_formula)
        layout.addWidget(self.glWidget)
        layout.addWidget(self.button)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def update_formula(self, formula_text):
        self.label_formula.setText(f"打乱公式: {formula_text}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.resize(800, 600)
    window.show()
    sys.exit(app.exec_())
