@echo off
rem =============================================================================
rem run_1212b.bat k   window k of 4, 12 Dec: E11 SAIF, then E15, E14, E17, E16
rem Replaces run_1212.bat, whose SAIF step stopped at xsim's prompt (fixed in
rem run.tcl, 12 Dec). E13 is merged already. Run once in each of four windows
rem after settings64.bat: k = 1, 2, 3, 4.
rem   1. SAIF of tile (3,3) for Genus power, 8x8 uniform at 0.5 of the knee:
rem      design A, B, C, D in window 1, 2, 3, 4, saved in syn\saif\  15 min (D 1-1.5 h)
rem   2. E15 part k: 4x4, every design, 10,240-cycle warm-up, 0.9-1.2 of knee  ~1.3 h
rem   3. E14 part k: 16x16, the rest of D's curve + B, C equal-warm-up points 15-20 h
rem   4. E17 part k: 8x8, B, C, D, five patterns, 0.9-1.1 of the knee, E12's
rem      settings (163,840-cycle warm-up, DRAIN 20,000, TRACE)            ~11 h
rem   5. E16 part k: 16x16 region 1.2 of the knee, C and D, seeds 1-3     5-10 h
rem About 37 h in all. Points already in a CSV are skipped and a SAIF already in
rem syn\saif\ is not recorded again, so it is safe to start it again.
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
if not exist syn\saif\%T%.saif call vivado -mode batch -notrace -nojournal -nolog -source sim/vivado/saif_1212.tcl -tclargs %T%
call vivado %S% -sweep E15 -jam -part %K%/4
call vivado %S% -sweep E14 -jam -part %K%/4
call vivado %S% -sweep E17 -jam -part %K%/4
call vivado %S% -sweep E16 -jam -part %K%/4
echo run_1212b.bat: window %K% of 4 finished
goto :eof
:usage
echo usage: sim\vivado\run_1212b.bat 1     (2, 3 and 4 in the other windows)
