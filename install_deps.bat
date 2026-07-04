@echo off
chcp 65001 >nul
title 多模态AI智能体 - 预编译包一键安装脚本
echo ============================================
echo   预编译包一键安装脚本（Python 3.14 + Windows）
echo ============================================
echo.

:: 【关键修复】固定脚本所在目录为项目根目录
set "PROJECT_ROOT=%~dp0"
cd /d "%PROJECT_ROOT%"

:: 定义下载路径和包名
set "DOWNLOAD_URL1=https://pypi.tuna.tsinghua.edu.cn/packages/crate/p/pydantic-core/pydantic_core-2.14.6-cp314-none-win_amd64.whl"
set "DOWNLOAD_URL2=https://pypi.tuna.tsinghua.edu.cn/packages/crate/p/pydantic/pydantic-2.5.3-cp314-none-win_amd64.whl"
set "PKG1=pydantic_core-2.14.6-cp314-none-win_amd64.whl"
set "PKG2=pydantic-2.5.3-cp314-none-win_amd64.whl"

:: 检查是否在项目根目录（存在requirements.txt）
if not exist "requirements.txt" (
    echo [错误] 未找到requirements.txt，请将此脚本放在项目根目录！
    pause
    exit /b 1
)

:: 下载预编译包
echo [1/4] 正在下载pydantic-core预编译包...
powershell -Command "(New-Object System.Net.WebClient).DownloadFile('%DOWNLOAD_URL1%', '%PKG1%')"
if not exist "%PKG1%" (
    echo [错误] pydantic-core包下载失败，请检查网络！
    pause
    exit /b 1
)

echo [2/4] 正在下载pydantic预编译包...
powershell -Command "(New-Object System.Net.WebClient).DownloadFile('%DOWNLOAD_URL2%', '%PKG2%')"
if not exist "%PKG2%" (
    echo [错误] pydantic包下载失败，请检查网络！
    pause
    exit /b 1
)

:: 安装预编译包
echo [3/4] 正在安装预编译包...
pip install "%PKG1%" --force-reinstall -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install "%PKG2%" --force-reinstall -i https://pypi.tuna.tsinghua.edu.cn/simple

:: 安装剩余依赖
echo [4/4] 正在安装所有项目依赖...
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --timeout 300 --ignore-requires-python --no-build-isolation

:: 清理临时文件（可选）
del "%PKG1%"
del "%PKG2%"

echo.
echo ============================================
echo   依赖安装完成！
echo ============================================
echo 若提示"Successfully installed"则安装成功，否则请检查报错信息。
pause