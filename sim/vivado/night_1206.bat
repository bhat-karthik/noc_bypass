@echo off
rem =============================================================================
rem night_1206.bat k   part k of 4 of the sweeps for the night of 6 Dec 2026
rem Run once in each of four windows after settings64.bat: k = 1, 2, 3, 4.
rem The sweeps run one after another; each skips points already in its CSV.
rem Every point was chosen to drain (no "not drained" FAIL): design D on 8x8
rem only up to 0.8 of the knee; design B with 1 or 2 VCs under uniform traffic
rem not past the knee (with 1 VC it does not drain in 200,000 cycles).
rem =============================================================================
if "%~1"=="" goto usage
set K=%~1
cd /d "%~dp0..\.."
set S=-mode batch -notrace -nojournal -nolog -source sim/vivado/sweep.tcl -tclargs
call vivado %S% -sweep E1_8x8 -only E1_8x8_D_*_k0.[367]0_s1 -part %K%/4
call vivado %S% -sweep E0_8x8 -part %K%/4
call vivado %S% -sweep E3 -only E3_8x8_A_* -part %K%/4
call vivado %S% -sweep E3 -only E3_8x8_B_*_k0.* -part %K%/4
call vivado %S% -sweep E3 -only E3_8x8_B_*_transpose_k1.10 -part %K%/4
call vivado %S% -sweep E3 -only E3_8x8_D_*_k0.[36]0 -part %K%/4
call vivado %S% -sweep E2_4x4_8x8 -only E2_4x4_* -part %K%/4
call vivado %S% -sweep E2_4x4_8x8 -only E2_8x8_[BC]_* -part %K%/4
call vivado %S% -sweep E2_4x4_8x8 -only E2_8x8_D_*_k0.[258]0 -part %K%/4
echo night_1206.bat: part %K% of 4 finished
goto :eof
:usage
echo usage: sim\vivado\night_1206.bat 1     (2, 3 and 4 in the other windows)
