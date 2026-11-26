@echo off
chcp 65001 > nul
cd /d "%~dp0"
title Plataforma de estudos

set "PY="
python --version > nul 2>&1 && set "PY=python"
if not defined PY (
  py --version > nul 2>&1 && set "PY=py"
)
if not defined PY (
  echo.
  echo  Python nao foi encontrado neste computador.
  echo  Instale em https://www.python.org/downloads/ marcando "Add python.exe to PATH"
  echo  e depois rode este arquivo de novo.
  echo.
  pause
  exit /b 1
)

%PY% server.py
pause
