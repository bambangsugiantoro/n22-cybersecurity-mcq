#!/bin/bash
#SBATCH --job-name=n22_post3
#SBATCH --partition=l40s
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=80G
#SBATCH --time=03:00:00
#SBATCH --output=/virtiofs/work/bambang/n22/post3_%j.out
# usage: sbatch run.sbatch MODEL DATAFILE OUT [LIMIT]
N=/virtiofs/work/bambang/n22; R=/virtiofs/work/bambang/cascade
export HF_HOME=$N/hf PYTHONUSERBASE=$N/pkgs HF_HUB_OFFLINE=1
cd $N
apptainer exec --nv $R/env/pytorch.sif $R/env/venv/bin/python n22_post3.py "$1" "$2"
