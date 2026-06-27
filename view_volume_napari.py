"""
读取已保存的 .npy 三维体数据，使用 napari 进行交互式三维可视化。

注意: napari 会启动 GUI 窗口，运行后脚本将阻塞，关闭窗口后继续。

使用方法:
    conda activate py_zemax
    python view_volume_napari.py
"""

import os
import numpy as np
import napari


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    npy_path = os.path.join(script_dir, "Test_3ddata.npy")

    volume_3d = np.load(npy_path)
    print(f"已加载: {npy_path}")
    print(f"数据形状 (Z, Y, X): {volume_3d.shape}")

    viewer = napari.Viewer()
    viewer.add_image(volume_3d, name="3D Light Intensity", scale=(1, 1, 1))

    # 如需切换 3D 视图并设置相机角度，可取消注释以下代码
    # viewer.dims.ndisplay = 3
    # viewer.camera.angles = (42.75, -47.56, 128.27)

    napari.run()


if __name__ == "__main__":
    main()
