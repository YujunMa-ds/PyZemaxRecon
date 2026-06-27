# PyZemaxRecon

> 从 Zemax 体探测器数据到三维光斑重建的一站式工具链

PyZemaxRecon 连接 Zemax OpticStudio ZOSAPI，驱动非序列光线追迹，逐层读取体探测器数据，构建三维强度体，并提供多种后处理可视化方案。

## 适用场景

- 光学系统光斑三维能量分布分析
- 探测器截面数据批量导出（.npy / .png）
- 体数据的交互式三维渲染与展示

## 项目结构

```
├── zemax_api.py                  # ZOSAPI 封装基类（共享模块）
├── py_zemax_get_3Ddata.py        # 光线追迹 → 构建三维体 → 保存 .npy
├── py_zemax_get_3Ddatafig.py     # 光线追迹 → 逐层保存截面图像
├── render_volume_html.py         # 读取 .npy → 生成交互式 HTML 体渲染
├── view_volume_pyvista.py        # 读取 .npy → PyVista 窗口显示体渲染
├── view_volume_napari.py         # 读取 .npy → napari 窗口交互式可视化
│
├── Spot_Reconstruction.zos       # Zemax 光学系统文件
├── Test_3ddata.npy               # 示例三维体数据
├── Test_3ddata.html              # 示例交互式 HTML 可视化输出
│
├── requirements.txt              # pip 依赖清单
├── environment.yaml              # conda 环境配置文件
├── README.md                     # 本文件
└── AGENTS.md                     # AI 助手开发说明
```

## 环境配置

```bash
conda env create -f environment.yaml
conda activate py_zemax
```

或

```bash
pip install -r requirements.txt
```

## 使用流程

### 1. 数据获取（需 Zemax + ZOSAPI 许可证）

```bash
# 获取三维体数据
python py_zemax_get_3Ddata.py

# 获取各 Z 截面图像
python py_zemax_get_3Ddatafig.py
```

### 2. 后处理可视化（无需 Zemax）

| 脚本 | 说明 |
|------|------|
| `render_volume_html.py` | 生成交互式 HTML 页面，浏览器可查看 |
| `view_volume_pyvista.py` | PyVista 窗口体渲染（GUI 阻塞） |
| `view_volume_napari.py` | napari 三维可视化（GUI 阻塞） |

## 关键依赖

- **pythonnet** — .NET 互操作，连接 ZOSAPI
- **numpy** — 数据处理与存储
- **pyvista / vtk** — 三维体渲染
- **panel** — 交互式 HTML 输出
- **matplotlib** — 截面图像绘制
- **napari / PyQt5** — 交互式三维可视化

## 注意

- 数据获取脚本需安装 Zemax OpticStudio 且拥有有效 ZOSAPI 许可证
- GUI 脚本运行后会阻塞命令行，关闭窗口后继续
- `.npy` 文件可在不同机器间移植，后处理脚本无需 Zemax
