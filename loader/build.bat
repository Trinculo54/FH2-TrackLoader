@echo off
setlocal
rem MSVC build of TrackLoader.dll into loader\bin. CI and releases build with CMake and llvm-mingw (README.md).
set "VCVARS=C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat"
if not exist "%VCVARS%" set "VCVARS=C:\Program Files (x86)\Microsoft Visual Studio\18\BuildTools\VC\Auxiliary\Build\vcvars64.bat"
if not exist "%VCVARS%" set "VCVARS=C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"
call "%VCVARS%" >nul
if errorlevel 1 exit /b 1
cd /d "%~dp0"
if not exist bin mkdir bin
rc /nologo /fo bin\track_version.res src\track_version.rc
if errorlevel 1 exit /b 1
cl /nologo /c /O2 /w /DSQLITE_OMIT_LOAD_EXTENSION /DSQLITE_DEFAULT_MEMSTATUS=0 third_party\sqlite\sqlite3.c /Fo:bin\sqlite3.obj
if errorlevel 1 exit /b 1
cl /nologo /LD /O2 /EHsc /W4 /std:c++17 /utf-8 /Isrc /I..\platform\include /Ithird_party\sqlite src\TrackLoader.cpp src\track_info_overlay.cpp bin\sqlite3.obj bin\track_version.res /Fo:bin\ /Fe:bin\TrackLoader.dll
exit /b %errorlevel%
