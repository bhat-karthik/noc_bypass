@echo off
rem =============================================================================
rem day_1208.bat k   part k of 4 of the sweeps for 8 Dec 2026
rem Run once in each of four windows after settings64.bat: k = 1, 2, 3, 4.
rem The sweeps run one after another; each skips points already in its CSV.
rem No point here can jam, so no "not drained" FAIL is expected:
rem   16x16 designs B and C under uniform and transpose at 0.2, 0.5 and 0.8 of
rem   the knee (the first 16x16 performance points);
rem   design D at 0.85 of the knee on 8x8 (B8 pilot: D holds up to 0.93);
rem   E6 with 300,000-cycle phases at 0.5 and 0.8;
rem   last, 16x16 design D at 0.2 (about half a day each, windows 1 and 2).
rem 16x16 region points wait for a testbench fix: there design B draws region
rem traffic from 8x8 blocks, designs C and D from 4x4 blocks.
rem E7 D-PROP points equal to E1 and E2 points are not run again.
rem The first E6 glob also matches points already done, so that the long C and
rem D runs land in windows 3 and 4 (a part takes every 4th matching point).
rem At the end it calls next_1208.bat k when that file exists.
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
call vivado %S% -sweep E2_16x16 -only E2_16x16_D_[ut]*_k0.20 -part %K%/4
echo day_1208.bat: part %K% of 4 finished
if exist "%~dp0next_1208.bat" call "%~dp0next_1208.bat" %K%
goto :eof
:usage
echo usage: sim\vivado\day_1208.bat 1     (2, 3 and 4 in the other windows)
