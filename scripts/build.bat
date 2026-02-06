@echo off

rem 目录批量迁移与软链接创建工具打包脚本

rem 激活虚拟环境
echo 激活虚拟环境...
call "..\venv\Scripts\activate.bat"

rem 进入src目录
cd "..\src"

rem 运行PyInstaller打包
echo 开始打包应用...
pyinstaller --onefile --windowed --icon="..\resources\app.ico" directory_migration_tool.py

rem 检查打包是否成功
if %errorlevel% equ 0 (
    echo 打包成功！
    
    rem 创建输出目录
    mkdir "..\dist" 2>nul
    
    rem 复制生成的exe文件到dist目录
    copy "dist\directory_migration_tool.exe" "..\dist\" 2>nul
    
    echo 应用已生成到：..\dist\directory_migration_tool.exe
) else (
    echo 打包失败！
    pause
    exit /b %errorlevel%
)

rem 退出虚拟环境
echo 退出虚拟环境...
call "..\venv\Scripts\deactivate.bat"

echo 打包完成！
pause
