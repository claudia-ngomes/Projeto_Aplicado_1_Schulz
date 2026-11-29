@echo off
setlocal
echo === Build Schulz_Calibracao.exe ===
python --version
if errorlevel 1 (
  echo Python nao encontrado. Instale em python.org e marque "Add to PATH".
  pause
  exit /b 1
)
python -m pip install -r requirements.txt pyinstaller
if errorlevel 1 (
  echo FALHA ao instalar dependencias.
  pause
  exit /b 1
)
python -m PyInstaller --onefile --noconsole --name Schulz_Calibracao 07_gerador_certificado.py
if exist dist\Schulz_Calibracao.exe (
  echo.
  echo SUCESSO: dist\Schulz_Calibracao.exe
) else (
  echo FALHA NO BUILD. Se usa Python muito recente, instale o Python 3.12.
)
pause
