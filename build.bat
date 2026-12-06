@echo off
setlocal
cd /d "%~dp0"
title LeadHunter - Build do Instalador

echo.
echo LeadHunter - Gerador de Instalador
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Python nao encontrado. Instale em https://python.org
    pause
    exit /b 1
)
echo [1/4] Instalando dependencias...
python -m pip install -r backend\requirements.txt
if errorlevel 1 goto erro
python -m pip install pyinstaller
if errorlevel 1 goto erro

echo [2/4] Gerando executavel com PyInstaller...
python -m PyInstaller leadhunter.spec --noconfirm --clean
if errorlevel 1 goto erro

echo [3/4] Verificando Inno Setup...
set "INNO=C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
if not exist "%INNO%" set "INNO=C:\Program Files\Inno Setup 6\ISCC.exe"
if not exist "%INNO%" (
    echo [AVISO] Inno Setup nao encontrado. O executavel esta em dist\LeadHunter\
    echo Baixe em https://jrsoftware.org/isdl.php e compile setup.iss.
    pause
    exit /b 0
)

echo [4/4] Gerando instalador...
if not exist instalador mkdir instalador
"%INNO%" setup.iss
if errorlevel 1 goto erro

echo.
echo Concluido. Confira a pasta instalador.
pause
exit /b 0

:erro
echo.
echo [ERRO] O processo de build falhou. Confira a mensagem acima.
pause
exit /b 1
