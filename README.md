# Cube Scramble

点击按钮打乱，拖动魔方进行查看

<img src="./main.png" alt="效果" width="300">

## 渲染流程
1. 分六个面进行渲染
2. 确定中心点的位置
3. 计算四个顶点的位置
4. 渲染

face_matrix到实际中心点的坐标映射如图示例

<img src="./coordinate.jpg" alt="坐标系" width="300">

## 颜色映射
pycuber默认上黄下白绿前，需要将颜色映射到上黄下白红前

## 贡献
由GPT5完成，但是颜色不对，pycuber是展开魔方得到face_matrix的，可能GPT5不知道该映射关系，手动调整正确。
