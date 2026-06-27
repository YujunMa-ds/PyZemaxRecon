"""
Zemax OpticStudio ZOSAPI 封装模块

提供与 Zemax OpticStudio 建立连接的 PythonStandaloneApplication 类，
以及用于处理 ZOSAPI 返回数据的 reshape / transpose 工具方法。
"""

import clr
import os
import winreg
from itertools import islice


class PythonStandaloneApplication(object):
    """封装 Zemax OpticStudio ZOSAPI 连接与基本操作。"""

    class LicenseException(Exception):
        pass

    class ConnectionException(Exception):
        pass

    class InitializationException(Exception):
        pass

    class SystemNotPresentException(Exception):
        pass

    def __init__(self, path=None):
        # 定位 ZOSAPI_NetHelper.dll 并添加引用
        try:
            a_key = winreg.OpenKey(
                winreg.ConnectRegistry(None, winreg.HKEY_CURRENT_USER),
                r"Software\Zemax", 0, winreg.KEY_READ,
            )
            zemax_data = winreg.QueryValueEx(a_key, "ZemaxRoot")
            net_helper = os.path.join(
                os.sep, zemax_data[0], r"ZOS-API\Libraries\ZOSAPI_NetHelper.dll"
            )
            winreg.CloseKey(a_key)
        except Exception as e:
            raise self.InitializationException(
                f"无法读取 Zemax 注册表信息: {e}"
            )

        clr.AddReference(net_helper)
        import ZOSAPI_NetHelper

        # 初始化 OpticStudio
        if path is None:
            is_initialized = ZOSAPI_NetHelper.ZOSAPI_Initializer.Initialize()
        else:
            is_initialized = ZOSAPI_NetHelper.ZOSAPI_Initializer.Initialize(path)

        if not is_initialized:
            raise self.InitializationException(
                "无法定位 Zemax OpticStudio，请尝试使用硬编码路径。"
            )

        zemax_dir = ZOSAPI_NetHelper.ZOSAPI_Initializer.GetZemaxDirectory()

        # 添加 ZOS-API 引用
        clr.AddReference(os.path.join(os.sep, zemax_dir, "ZOSAPI.dll"))
        clr.AddReference(os.path.join(os.sep, zemax_dir, "ZOSAPI_Interfaces.dll"))
        import ZOSAPI

        self.ZOSAPI = ZOSAPI

        # 创建连接与应用程序实例
        self.TheConnection = ZOSAPI.ZOSAPI_Connection()
        if self.TheConnection is None:
            raise self.ConnectionException("无法初始化 .NET 连接至 ZOSAPI")

        self.TheApplication = self.TheConnection.CreateNewApplication()
        if self.TheApplication is None:
            raise self.InitializationException("无法获取 ZOSAPI 应用程序实例")

        if not self.TheApplication.IsValidLicenseForAPI:
            raise self.LicenseException("当前许可证不支持 ZOSAPI 使用")

        self.TheSystem = self.TheApplication.PrimarySystem
        if self.TheSystem is None:
            raise self.SystemNotPresentException("无法获取 Primary System")

        print("ZOSAPI 初始化成功")

    def __del__(self):
        if hasattr(self, "TheApplication") and self.TheApplication is not None:
            self.TheApplication.CloseApplication()
            self.TheApplication = None
        if hasattr(self, "TheConnection") and self.TheConnection is not None:
            self.TheConnection = None

    def open_file(self, filepath, save_if_needed=False):
        """打开 Zemax 系统文件。"""
        if self.TheSystem is None:
            raise self.SystemNotPresentException("Primary System 不可用")
        self.TheSystem.LoadFile(filepath, save_if_needed)

    def close_file(self, save=False):
        """关闭当前 Zemax 系统文件。"""
        if self.TheSystem is None:
            raise self.SystemNotPresentException("Primary System 不可用")
        self.TheSystem.Close(save)

    @property
    def samples_dir(self):
        """获取 Samples 目录路径。"""
        if self.TheApplication is None:
            raise self.InitializationException("ZOSAPI 应用程序实例不可用")
        return self.TheApplication.SamplesDir

    @property
    def license_type(self):
        """获取当前许可证类型。"""
        status = self.TheApplication.LicenseStatus
        if status == self.ZOSAPI.LicenseStatusType.PremiumEdition:
            return "Premium"
        elif status == self.ZOSAPI.LicenseStatusType.ProfessionalEdition:
            return "Professional"
        elif status == self.ZOSAPI.LicenseStatusType.StandardEdition:
            return "Standard"
        return "Invalid"

    @staticmethod
    def reshape(data, x, y, transpose=False):
        """将 System.Double[,] 转换为二维 Python 列表。

        Parameters
        ----------
        data : System.Double[,]
            来自 ZOS-API 的原始数据。
        x : int
            目标二维列表的宽度 [使用 var.GetLength(0)]。
        y : int
            目标二维列表的高度 [使用 var.GetLength(1)]。
        transpose : bool
            是否转置数据；某些多维线系列数据需要。

        Returns
        -------
        list
            二维 Python 列表。
        """
        if not isinstance(data, list):
            data = list(data)
        var_lst = [y] * x
        it = iter(data)
        res = [list(islice(it, i)) for i in var_lst]
        if transpose:
            return PythonStandaloneApplication.transpose(res)
        return res

    @staticmethod
    def transpose(data):
        """转置二维列表（Python 3.x+）。

        Parameters
        ----------
        data : list
            二维 Python 列表。

        Returns
        -------
        list
            转置后的二维列表。
        """
        if not isinstance(data, list):
            data = list(data)
        return list(map(list, zip(*data)))
