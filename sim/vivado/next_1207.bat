@echo off
rem =============================================================================
rem next_1207.bat k   part k of 4, called at the end of day_1207.bat k
rem (it also runs alone: sim\vivado\next_1207.bat 1, 2, 3, 4 in four windows).
rem The sweeps run one after another; each skips points already in its CSV.
rem Every point was chosen to drain; the riskiest were pre-checked on Verilator:
rem E7 D variants at 0.8, E7 C under hotspot at 1.2, E6 design D at 0.8 with
rem 100000-cycle phases, E8 at 0.7 with 2 regions, K_MAX 7 and 31, B_MAX 5
rem and 15, and epochs of 8192, 65536 and 131072 cycles.
rem Not run: D at 0.85 and above, E8 at 0.95, E6 with 300000-cycle phases.
rem =============================================================================
if "%~1"=="" goto usage
set K=%~1
cd /d "%~dp0..\.."
set S=-mode batch -notrace -nojournal -nolog -source sim/vivado/sweep.tcl -tclargs
call vivado %S% -sweep E7 -only E7_D_[Sn]*_k0.80 -part %K%/4
call vivado %S% -sweep E7 -only E7_D_PROP_hotspot_k0.80 -part %K%/4
call vivado %S% -sweep E7 -only E7_C_hotspot_k1.* -part %K%/4
call vivado %S% -sweep E6 -only E6_[CD]_per100000_* -part %K%/4
call vivado %S% -sweep E6 -only E6_B_per100000_* -part %K%/4
call vivado %S% -sweep E8 -only E8_D_*_k0.70 -part %K%/4
call vivado %S% -sweep E8 -only E8_D_*_k0.40 -part %K%/4
echo next_1207.bat: part %K% of 4 finished
goto :eof
:usage
echo usage: sim\vivado\next_1207.bat 1     (2, 3 and 4 in the other windows)
