"""
读取已保存的 .npy 三维体数据，使用 PyVista + Panel 生成交互式 HTML 可视化文件。

该脚本无需 Zemax 环境，可在任意机器上运行（需安装 pyvista / panel）。

使用方法:
    conda activate py_zemax
    python render_volume_html.py

输入:
    Test_3ddata.npy - 由 py_zemax_get_3Ddata.py 生成的三维体数据

输出:
    Test_3ddata.html - 交互式三维体渲染页面
"""

import os
import numpy as np
import pyvista as pv
import panel as pn


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    npy_path = os.path.join(script_dir, "Test_3ddata.npy")
    html_path = os.path.join(script_dir, "Test_3ddata.html")

    # 加载体数据
    volume_3d = np.load(npy_path)
    print(f"已加载: {npy_path}")
    print(f"数据形状 (Z, Y, X): {volume_3d.shape}")

    # 创建 PyVista 网格
    grid = pv.ImageData()
    grid.dimensions = volume_3d.shape[::-1]  # (nx, ny, nz)
    grid.spacing = (1, 1, 1.5)
    grid.point_data["intensity"] = volume_3d.flatten(order="F")

    # 创建离屏渲染器并添加体渲染
    plotter = pv.Plotter(off_screen=True)
    plotter.add_volume(grid, cmap="hot", opacity="linear")

    # 嵌入 Panel 面板
    panel = pn.panel(
        plotter.ren_win, orientation_widget=True, sizing_mode="stretch_both"
    )

    # 居中容器
    centered_container = pn.Column(
        pn.Row(panel),
        sizing_mode="stretch_both",
        styles={
            "display": "flex",
            "justify-content": "center",
            "align-items": "center",
            "height": "100vh",
        },
    )

    # 保存为 HTML
    centered_container.save(html_path, embed=True)
    print(f"交互式 HTML 已保存: {html_path}")


if __name__ == "__main__":
    main()
