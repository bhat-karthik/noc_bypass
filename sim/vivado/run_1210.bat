@echo off
rem =============================================================================
rem run_1210.bat k   part k of 4, 10 Dec: E13 on 16x16
rem Run once in each of four windows after settings64.bat: k = 1, 2, 3, 4.
rem 16 points: BuffeRS (B) and the two-level design (C) under region-local 0.5
rem traffic at 1.1, 1.2 and 1.4 of the knee, seeds 1-3 (1.2 with seed 1 is in
rem E2_16x16). -jam: a point that does not empty ends as JAM and still writes
rem its row (sat 2). Every window gets two B and two C points: about 4-5 h.
rem Points already in the CSVs are skipped, so it is safe to start it again.
rem =============================================================================
if "%~1"=="" goto usage
set K=%~1
cd /d "%~dp0..\.."
set S=-mode batch -notrace -nojournal -nolog -source sim/vivado/sweep.tcl -tclargs
call vivado %S% -sweep E13 -only E13_16x16_* -jam -part %K%/4
echo run_1210.bat: part %K% of 4 finished
goto :eof
:usage
echo usage: sim\vivado\run_1210.bat 1     (2, 3 and 4 in the other windows)
