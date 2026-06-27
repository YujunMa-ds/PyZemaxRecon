# AGENTS.md — AI 助手开发说明

本文档供 AI 编程助手（如 Trae / Cursor / Copilot）理解项目结构和约定，确保代码修改的一致性和正确性。

## 项目名称

PyZemaxRecon

## 项目概览

PyZemaxRecon — Zemax OpticStudio 光斑三维重建工具。通过 ZOSAPI 连接 Zemax，读取体探测器逐层数据，构建三维体并可视化。

## 核心约定

### 1. 环境

- **Conda 环境**: `py_zemax`（位于 `D:\ProgramData\anaconda3\envs\py_zemax`）
- **Python**: 3.8.20
- **关键依赖**: pythonnet、numpy、pyvista、panel、matplotlib、napari

### 2. 架构

```
zemax_api.py  (共享基类)
     ├── py_zemax_get_3Ddata.py      # 需 Zemax + 许可证
     ├── py_zemax_get_3Ddatafig.py   # 需 Zemax + 许可证
     │
     └── *.npy  (数据文件，可移植)
              ├── render_volume_html.py     # 纯后处理，无需 Zemax
              ├── view_volume_pyvista.py    # 纯后处理，GUI 阻塞
              └── view_volume_napari.py     # 纯后处理，GUI 阻塞
```

### 3. 与 Zemax 交互规范

- 所有 ZOSAPI 连接统一使用 `zemax_api.PythonStandaloneApplication`
- 通过注册表 `HKEY_CURRENT_USER\Software\Zemax\ZemaxRoot` 定位 Zemax 安装路径
- 探测器对象编号固定为 `3`（体探测器）
- Z 平面扫描范围: `range(1, 201, 1)` 获取完整体数据
- Z 平面扫描范围: `range(0, 201, 1)` 获取包括 Z=0 在内的截面图像

### 4. 数据格式

- **三维数组形状**: `(Z, Y, X)` — Z 为深度方向切片索引
- **存储格式**: NumPy `.npy` 文件
- **典型尺寸**: `(200, numYPixels, numXPixels)`

### 5. 代码风格

- 使用英文标识符（变量、函数、类名）
- 类和模块文档使用中文，方便团队阅读
- 导入顺序：标准库 → 第三方库 → 本地模块
- `main()` 函数入口统一使用 `if __name__ == "__main__":` 守卫

### 6. 避免的操作

- 不要删除 `Spot_Reconstruction.zos`（Zemax 系统文件，核心输入）
- 不要删除 `Test_3ddata.npy`（示例数据，后处理脚本依赖）
- 不要在无 Zemax 许可证的环境执行数据获取脚本
- `view_volume_pyvista.py` 和 `view_volume_napari.py` 会弹出 GUI 窗口并阻塞，自动化运行时需注意

### 7. 文件清单

| 文件 | 类型 | 说明 |
|------|------|------|
| `zemax_api.py` | 模块 | ZOSAPI 封装，不可删除 |
| `py_zemax_get_3Ddata.py` | 入口 | 主程序，需 Zemax |
| `py_zemax_get_3Ddatafig.py` | 入口 | 主程序，需 Zemax |
| `render_volume_html.py` | 入口 | 后处理，无需 Zemax |
| `view_volume_pyvista.py` | 入口 | 后处理，GUI 阻塞 |
| `view_volume_napari.py` | 入口 | 后处理，GUI 阻塞 |
| `Spot_Reconstruction.zos` | 数据 | Zemax 系统文件，不可删除 |
| `Test_3ddata.npy` | 数据 | 示例体数据 |
| `Test_3ddata.html` | 输出 | 示例 HTML 可视化 |
| `requirements.txt` | 配置 | pip 依赖 |
| `environment.yaml` | 配置 | conda 环境 |
