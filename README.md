# scripts n such

`runprog <suite> [<run_name>|<run_number>]` reports the latest timestep
for matching tasks in a Cylc workflow. It checks PE output files directly
under `pe_output` and one directory below it (as used by `lm_um_fcst`).