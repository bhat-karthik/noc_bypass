@echo off
rem =============================================================================
rem run_1212.bat k   window k of 4, 12 Dec: E11 SAIF, then E15, E14 and E16
rem Run once in each of four windows after settings64.bat: k = 1, 2, 3, 4.
rem   0. window 1 only: merge E13 (the 32 cloud rows in E13.part9.csv)       1 min
rem   1. SAIF of tile (3,3) for Genus power, 8x8 uniform at 0.5 of the knee:
rem      design A, B, C, D in window 1, 2, 3, 4, saved in syn\saif\  10 min (D 1 h)
rem   2. E15 part k: 4x4, every design, 10,240-cycle warm-up, 0.9-1.2 of knee  ~1.3 h
rem   3. E14 part k: 16x16, the rest of D's curve + B, C equal-warm-up points 15-20 h
rem   4. E16 part k: 16x16 region 1.2 of the knee, C and D, seeds 1-3     5-10 h
rem About 26 h in all. Points already in a CSV are skipped and a SAIF already in
rem syn\saif\ is not recorded again, so it is safe to start it again.
rem E16 is optional: close the window once E14 is done if you need the laptop.
rem Do not run -sweep E2_16x16 again: E14 replaces its 13 design-D points.
rem =============================================================================
if "%~1"=="" goto usage
set K=%~1
cd /d "%~dp0..\.."
set S=-mode batch -notrace -nojournal -nolog -source sim/vivado/sweep.tcl -tclargs
set T=tb_mesh
if "%K%"=="2" set T=tb_mesh_b
if "%K%"=="3" set T=tb_mesh_c
if "%K%"=="4" set T=tb_mesh_d
if "%K%"=="1" call vivado %S% -sweep E13 -merge
if not exist syn\saif\%T%.saif call vivado -mode batch -notrace -nojournal -nolog -source sim/vivado/saif_1212.tcl -tclargs %T%
call vivado %S% -sweep E15 -jam -part %K%/4
call vivado %S% -sweep E14 -jam -part %K%/4
call vivado %S% -sweep E16 -jam -part %K%/4
echo run_1212.bat: window %K% of 4 finished
goto :eof
:usage
echo usage: sim\vivado\run_1212.bat 1     (2, 3 and 4 in the other windows)
