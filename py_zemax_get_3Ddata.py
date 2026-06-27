"""
运行 Zemax 非序列光线追迹，读取体探测器各 Z 平面数据，构建三维体数据并保存为 .npy 文件。

使用方法:
    conda activate py_zemax
    python py_zemax_get_3Ddata.py

输出:
    Test_3ddata.npy - 三维强度体数据 (Z, Y, X)
"""

import mimetypes
mimetypes.init()  # 提前初始化，避免 panel 导入时卡住

import os
import numpy as np
from zemax_api import PythonStandaloneApplication


def main():
    # 脚本所在目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    zmx_file_path = os.path.join(script_dir, "Spot_Reconstruction.zos")

    # 初始化 ZOSAPI 连接
    zos = PythonStandaloneApplication()

    ZOSAPI = zos.ZOSAPI
    TheSystem = zos.TheSystem

    # 加载 Zemax 系统文件
    zos.open_file(zmx_file_path, save_if_needed=True)
    print(f"已加载文件: {zmx_file_path}")

    # --- 非序列光线追迹 ---
    TheNCE = TheSystem.NCE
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
    obj = TheNCE.GetObjectAt(DETECTOR_OBJECT)
    num_x_pixels = obj.ObjectData.NumberXPixels
    num_y_pixels = obj.ObjectData.NumberYPixels
    half_width_x = obj.ObjectData.XHalfWidth
    half_width_y = obj.ObjectData.YHalfWidth

    print(
        f"探测器: {num_x_pixels}x{num_y_pixels} 像素, "
        f"尺寸 {2 * half_width_x}x{2 * half_width_y}"
    )

    # --- 逐层读取 Z 平面数据 ---
    z_planes = range(1, 201, 1)
    total_slices = len(z_planes)
    volume_3d = np.zeros((total_slices, num_y_pixels, num_x_pixels), dtype=np.float64)

    for idx, z in enumerate(z_planes):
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
        volume_3d[idx, :, :] = np_data
        print(f"Z={z:3d} 平面数据已获取, 进度: {idx + 1}/{total_slices}")

    print("\n三维数据体构建完成！")
    print(f"三维数组形状 (Z, Y, X): {volume_3d.shape}")
    print(f"数据范围: [{np.min(volume_3d):.4e}, {np.max(volume_3d):.4e}]")

    # --- 保存为 .npy 文件 ---
    output_path = os.path.join(script_dir, "Test_3ddata.npy")
    np.save(output_path, volume_3d)
    print(f"三维数据已保存: {output_path}")


if __name__ == "__main__":
    main()
