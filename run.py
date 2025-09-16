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

color2face={
    "white": "D",   
    "yellow": "U", 
    "red": "F",
    "green": "R",
    "blue": "L",
    "orange": "B",
}

code_map={
    "DBL":"",
    "DRB":"RST",
    "DLF":"WMN",
    "DFR":"XYZ",
    #
    "UFL":"ABC",
    "URF":"JKL",   
    "ULB":"DEF",
    "UBR":"GHI",
}


class CubeEncoder(object):
    def __init__(self,cube) -> None:
        self.cube=cube
    def reorder(self,position):
        for key in code_map.keys():
            if sorted(key)==sorted(position):
                return key
        return None
    def get_next_corner_info(self,curr_corner,curr_square):
        next_corner=""
        for square_item in self.cube[curr_corner]:
            square=square_item[0]
            color=default_color_map[square_item[1].colour]

            face=color2face[color]
            next_corner+=face
            if square==curr_square:
                next_square=face
        next_corner=self.reorder(next_corner)

        if next_corner:
            hue=next_corner.index(next_square)
            if code_map[next_corner]!="":
                next_code=code_map[next_corner][hue]
            else:
                next_code=""
        else:
            raise ValueError
        return {"corner":next_corner,"square":next_square,"code":next_code,"hue":hue}

    def encode_corner(self,curr_corner_info={"corner":"DBL","square":"D","code":"","hue":0}):
        trajectory=[]
        hue_ls=[]
        end_corner="DBL"
        traversed_set=set()
        while len(traversed_set)<8:
            trajectory.append(curr_corner_info)
            traversed_set.add(curr_corner_info["corner"])

            next_corner_info=self.get_next_corner_info(curr_corner_info["corner"],curr_corner_info["square"])

            if next_corner_info["corner"]==end_corner:
                trajectory.append(next_corner_info)
                #查看是否有没有遍历的块
                for corner in code_map.keys():
                    if corner not in traversed_set:
                        #看是否归位 位置
                        next_info_tmp=self.get_next_corner_info(corner,corner[0])
                        if next_info_tmp["corner"]==corner:#位置正确
                            traversed_set.add(corner)
                            if next_info_tmp["hue"]!=0:
                                #色相错误
                                hue_ls.append(next_info_tmp)
                        else:
                            #开始小循环
                            hue=next_corner_info["hue"]
                            curr_corner_info={"corner":corner,"square":corner[hue],"code":code_map[corner][hue],"hue":hue}
                            end_corner=corner
                            break
            else:
                curr_corner_info=next_corner_info
        #查看end_corner的色相
        if next_corner_info["hue"]!=0:
            hue_ls.append({"corner":"DBL","square":"D","code":"","hue":next_corner_info["hue"]})

        encoded_corner_str=""
        for corner_info in trajectory:
            encoded_corner_str+=corner_info["code"] 
        

        encoded_corner_ls=[]
        for i in range(0,len(encoded_corner_str),2):
            if i+2>len(encoded_corner_str):
                encoded_corner_ls.append(encoded_corner_str[i:])
            else:    
                encoded_corner_ls.append(encoded_corner_str[i:i+2])
        
        self.encoded_corner_ls=encoded_corner_ls

        print("路径:")
        for item in trajectory:
            print(item)
        print("需要翻色的块:")
        print(hue_ls)
        # print(encoded_corner_split)


class CubeGLWidget(QGLWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.cube = pc.Cube()
        self.scramble_formula = None
        self.randomize_callback = None  # 用于更新公式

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
            cube_encoder=CubeEncoder(self.cube)
            cube_encoder.encode_corner()
            self.randomize_callback(str(self.scramble_formula)," | ".join(cube_encoder.encoded_corner_ls))
            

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
        self.label_formula.setFixedHeight(20)

        # 显示公式的 QLabel
        self.label_corner_code = QLabel("角块编码: ")
        self.label_corner_code.setWordWrap(True)
        self.label_corner_code.setFixedHeight(20)

        # OpenGL 魔方
        self.glWidget = CubeGLWidget()
        self.glWidget.randomize_callback = self.update_formula  # 设置回调
        

        # 随机打乱按钮
        self.button = QPushButton("随机打乱")
        self.button.clicked.connect(self.glWidget.randomize_cube)

        # 布局
        layout = QVBoxLayout()
        layout.addWidget(self.label_formula)
        layout.addWidget(self.label_corner_code)

        layout.addWidget(self.glWidget)
        layout.addWidget(self.button)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def update_formula(self, formula_text,corner_code):
        self.label_formula.setText(f"打乱公式: {formula_text}")
        self.label_corner_code.setText(f"角块编码: {corner_code}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.resize(800, 600)
    window.show()
    sys.exit(app.exec_())
