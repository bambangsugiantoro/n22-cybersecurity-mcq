#!/bin/bash
#SBATCH --job-name=n22_p3cpu
#SBATCH --partition=l40s
#SBATCH --cpus-per-task=16
#SBATCH --mem=56G
#SBATCH --time=20:00:00
#SBATCH --output=/virtiofs/work/bambang/n22/post3cpu_%j.out
# usage: sbatch run.sbatch MODEL DATAFILE OUT [LIMIT]
N=/virtiofs/work/bambang/n22; R=/virtiofs/work/bambang/cascade
export HF_HOME=$N/hf PYTHONUSERBASE=$N/pkgs HF_HUB_OFFLINE=1
export OMP_NUM_THREADS=16 MKL_NUM_THREADS=16
cd $N
apptainer exec $R/env/pytorch.sif $R/env/venv/bin/python n22_post3_cpu.py "$1" "$2"
