"""
运行 Zemax 非序列光线追迹，读取体探测器各 Z 平面数据，逐层保存为截面图像（.png）。

使用方法:
    conda activate py_zemax
    python py_zemax_get_3Ddatafig.py

输出:
    fig/ 目录下，每个 Z 平面对应一张 .png 图像
"""

import mimetypes
mimetypes.init()  # 提前初始化，避免 panel 导入时卡住

import os
import matplotlib.pyplot as plt
import numpy as np
from zemax_api import PythonStandaloneApplication


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    zmx_file_path = os.path.join(script_dir, "Spot_Reconstruction.zos")
    output_dir = os.path.join(script_dir, "fig")

    # 确保输出目录存在
    os.makedirs(output_dir, exist_ok=True)

    # 初始化 ZOSAPI 连接
    zos = PythonStandaloneApplication()
    ZOSAPI = zos.ZOSAPI
    TheSystem = zos.TheSystem

    # 加载 Zemax 系统文件
    zos.open_file(zmx_file_path, save_if_needed=True)
    print(f"已加载文件: {zmx_file_path}")

    # --- 非序列光线追迹 ---
    nsc_ray_trace = TheSystem.Tools.OpenNSCRayTrace()
    nsc_ray_trace.SplitNSCRays = True
    nsc_ray_trace.ScatterNSCRays = False
    nsc_ray_trace.UsePolarization = True
    nsc_ray_trace.IgnoreErrors = True
    nsc_ray_trace.SaveRays = False
    nsc_ray_trace.ClearDetectors(0)

    print("开始光线追迹...")
    nsc_ray_trace.RunAndWaitForCompletion()
    print("光线追迹完成。")
    nsc_ray_trace.Close()

    # --- 获取探测器信息 ---
    DETECTOR_OBJECT = 3
    obj = TheSystem.NCE.GetObjectAt(DETECTOR_OBJECT)
    num_x_pixels = obj.ObjectData.NumberXPixels
    num_y_pixels = obj.ObjectData.NumberYPixels
    print(f"探测器: {num_x_pixels}x{num_y_pixels} 像素")

    # --- 逐层读取并保存为图片 ---
    z_planes = range(0, 201, 1)
    for z in z_planes:
        analysis = TheSystem.Analyses.New_Analysis(
            ZOSAPI.Analysis.AnalysisIDM.DetectorViewer
        )
        settings = analysis.GetSettings()
        settings.Detector.SetDetectorNumber(DETECTOR_OBJECT)
        settings.ShowAs = ZOSAPI.Analysis.DetectorViewerShowAsTypes.FalseColor
        settings.Smoothing = 0
        settings.Zplane = z
        analysis.ApplyAndWaitForCompletion()

        results = analysis.GetResults()
        values = results.GetDataGrid(0).Values
        analysis.Close()

        np_data = PythonStandaloneApplication.reshape(
            values, values.GetLength(0), values.GetLength(1)
        )

        plt.figure()
        plt.imshow(np.flipud(np_data), cmap="jet")
        plt.axis("off")
        plt.savefig(
            os.path.join(output_dir, f"{z}.png"),
            bbox_inches="tight",
            pad_inches=0,
        )
        plt.close()
        print(f"Z={z:3d} 截面图像已保存")

    print(f"\n所有截面图像已保存至: {output_dir}")


if __name__ == "__main__":
    main()
