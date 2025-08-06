# 切换到指定目录
Set-Location "E:\LangExtract\langextract"

# 设置环境变量
$env:PYTHONUTF8 = 1
$env:LC_ALL = "en_US.UTF-8"

# 运行 Python 应用
python .\app.py

# 保持 PowerShell 窗口打开，直到用户按下 Enter
Read-Host -Prompt "Press Enter to exit"