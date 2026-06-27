"""
读取已保存的 .npy 三维体数据，使用 PyVista 弹出窗口显示体渲染。

注意: 该脚本会弹出 PyVista 渲染窗口，运行后脚本将阻塞，关闭窗口后继续。

使用方法:
    conda activate py_zemax
    python view_volume_pyvista.py
"""

import os
import numpy as np
import pyvista as pv


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    npy_path = os.path.join(script_dir, "Test_3ddata.npy")

    volume_3d = np.load(npy_path)
    print(f"已加载: {npy_path}")
    print(f"数据形状 (Z, Y, X): {volume_3d.shape}")

    # 创建 ImageData 网格
    grid = pv.ImageData()
    grid.dimensions = volume_3d.shape[::-1]  # (nx, ny, nz)
    grid.spacing = (1, 1, 1)
    grid.point_data["intensity"] = volume_3d.flatten(order="F")

    # 创建绘图器并添加体渲染
    plotter = pv.Plotter()
    plotter.add_volume(grid, cmap="hot", opacity="linear")
    plotter.show()


if __name__ == "__main__":
    main()
