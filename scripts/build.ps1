# 目录批量迁移与软链接创建工具打包脚本

Write-Host "开始打包应用..."

# 激活虚拟环境
& "..\venv\Scripts\Activate.ps1"

# 进入src目录
Set-Location "..\src"

# 运行PyInstaller打包
& pyinstaller --onefile --windowed --icon="..\resources\app.ico" directory_migration_tool.py

# 检查打包是否成功
if ($LASTEXITCODE -eq 0) {
    Write-Host "打包成功！"
    
    # 创建输出目录
    New-Item -ItemType Directory -Path "..\dist" -Force
    
    # 复制生成的exe文件到dist目录
    Copy-Item "dist\directory_migration_tool.exe" "..\dist\" -Force
    
    Write-Host "应用已生成到：..\dist\directory_migration_tool.exe"
} else {
    Write-Host "打包失败！"
}

# 退出虚拟环境
& "..\venv\Scripts\Deactivate.ps1"

# 回到原目录
Set-Location ".."

Write-Host "打包完成！"
