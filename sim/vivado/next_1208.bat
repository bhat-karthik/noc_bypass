@echo off
rem =============================================================================
rem next_1208.bat k   part k of 4, called by day_1208.bat k when it ends
rem Needs the D68 testbench (8 Dec): sweep.tcl -jam gives the PERF test
rem +JAM_OK=1, so a point that does not empty (past the knee) ends as JAM and
rem still writes its row, with sat 2, instead of a FAIL with no row.
rem Points that Claude ran on Verilator are already in the part9 CSVs: every
rem sweep skips them (same testbench and plusargs, same rows).
rem 1. day_1208's points again: normally all done, so nothing runs.
rem 2. The 8x8 points past the knee: E12, E12b, D at 0.90 and 0.95 (E1, E2,
rem    E4, E7), E3, E8 at 0.95 and E8 reg2t4 (D69).
rem 3. 16x16 designs B and C: region (TREGION=4, D69) and past the knee.
rem 4. 16x16 design D, windows 1 and 2 only: about a day and up to 10 GB each,
rem    so never more than two at a time. Windows 3 and 4 end after step 3.
rem =============================================================================
if "%~1"=="" goto usage
set K=%~1
cd /d "%~dp0..\.."
set S=-mode batch -notrace -nojournal -nolog -source sim/vivado/sweep.tcl -tclargs
call vivado %S% -sweep E2_16x16 -only E2_16x16_[BC]_[ut]*_k0.[258]0 -part %K%/4
call vivado %S% -sweep E1_8x8 -only E1_8x8_D_*_k0.85_s1 -part %K%/4
call vivado %S% -sweep E2_4x4_8x8 -only E2_8x8_D_region_k0.85 -part %K%/4
call vivado %S% -sweep E4 -only E4_D_*_k0.85 -part %K%/4
call vivado %S% -sweep E7 -only E7_D_[Sn]*_k0.85 -part %K%/4
call vivado %S% -sweep E6 -only E6_[CD]_per* -part %K%/4
call vivado %S% -sweep E6 -only E6_B_per300000_* -part %K%/4
call vivado %S% -sweep E12 -jam -part %K%/4
call vivado %S% -sweep E12b -jam -part %K%/4
call vivado %S% -sweep E1_8x8 -only E1_8x8_D_*_k0.9[05]_s1 -jam -part %K%/4
call vivado %S% -sweep E2_4x4_8x8 -only E2_8x8_D_*_k0.95 -jam -part %K%/4
call vivado %S% -sweep E4 -only E4_D_*_k0.9[05] -jam -part %K%/4
call vivado %S% -sweep E7 -only E7_D_* -jam -part %K%/4
call vivado %S% -sweep E3 -jam -part %K%/4
call vivado %S% -sweep E8 -jam -part %K%/4
call vivado %S% -sweep E2_16x16 -only E2_16x16_[BC]_* -jam -part %K%/4
if %K% LEQ 2 call vivado %S% -sweep E2_16x16 -only E2_16x16_D_* -jam -part %K%/2
echo next_1208.bat: part %K% of 4 finished
goto :eof
:usage
echo usage: sim\vivado\next_1208.bat 1     (called by day_1208.bat 1; 2, 3, 4 likewise)
