@echo off
rem =============================================================================
rem resume_1209.bat k   part k of 4, after the laptop restart of 9 Dec (13:01)
rem Run once in each of four windows after settings64.bat: k = 1, 2, 3, 4.
rem Every sweep skips points already in its CSVs, including the part9 CSVs that
rem Claude writes from Verilator, so nothing that is done runs again.
rem 1. 16x16 designs B and C: region (TREGION=4) and past the knee (18 points).
rem 2. 8x8 points left from next_1208 (E4 D, E7 D, E3, E8; 34 points). Claude
rem    runs them on Verilator meanwhile, so normally these steps only merge.
rem 3. 16x16 design D at 0.2 under uniform and transpose, windows 1 and 2 only
rem    (about half a day each). 16x16 D at 0.5 and above waits for a decision
rem    (about a day and up to 10 GB each).
rem =============================================================================
if "%~1"=="" goto usage
set K=%~1
cd /d "%~dp0..\.."
set S=-mode batch -notrace -nojournal -nolog -source sim/vivado/sweep.tcl -tclargs
call vivado %S% -sweep E2_16x16 -only E2_16x16_[BC]_* -jam -part %K%/4
call vivado %S% -sweep E4 -only E4_D_*_k0.9[05] -jam -part %K%/4
call vivado %S% -sweep E7 -only E7_D_* -jam -part %K%/4
call vivado %S% -sweep E3 -jam -part %K%/4
call vivado %S% -sweep E8 -jam -part %K%/4
if %K% LEQ 2 call vivado %S% -sweep E2_16x16 -only E2_16x16_D_[ut]*_k0.20 -jam -part %K%/2
echo resume_1209.bat: part %K% of 4 finished
goto :eof
:usage
echo usage: sim\vivado\resume_1209.bat 1     (2, 3 and 4 in the other windows)
