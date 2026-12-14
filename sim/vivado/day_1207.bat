@echo off
rem =============================================================================
rem day_1207.bat k   part k of 4 of the sweeps for 7 Dec 2026
rem Run once in each of four windows after settings64.bat: k = 1, 2, 3, 4.
rem The sweeps run one after another; each skips points already in its CSV.
rem Every point was pre-checked to drain (no "not drained" FAIL): design B in E4
rem up to 1.2 of the knee, design D only up to 0.8 of the knee.
rem E7 points equal to E2 points (C uniform and region, D PROP uniform and
rem region) are not run again; the E7 analysis reads those rows from E2.
rem At the end it calls next_1207.bat k when that file exists.
rem =============================================================================
if "%~1"=="" goto usage
set K=%~1
cd /d "%~dp0..\.."
set S=-mode batch -notrace -nojournal -nolog -source sim/vivado/sweep.tcl -tclargs
call vivado %S% -sweep E4 -only E4_B_* -part %K%/4
call vivado %S% -sweep E4 -only E4_D_*_k0.[1-8]0 -part %K%/4
call vivado %S% -sweep E7 -only E7_C_hotspot_k0.[258]0 -part %K%/4
call vivado %S% -sweep E7 -only E7_D_PROP_hotspot_k0.[25]0 -part %K%/4
call vivado %S% -sweep E7 -only E7_D_[Sn]*_k0.[25]0 -part %K%/4
echo day_1207.bat: part %K% of 4 finished
if exist "%~dp0next_1207.bat" call "%~dp0next_1207.bat" %K%
goto :eof
:usage
echo usage: sim\vivado\day_1207.bat 1     (2, 3 and 4 in the other windows)
