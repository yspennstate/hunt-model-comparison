#!/bin/bash
# usage: bash ops/send_report.sh <note.html> "<subject>"
# Builds the report, draws both figures from the CURRENT data/summary.tsv into reports/figs, and mails all three.
set -e
cd "$(dirname "$0")/.."
python ops/report.py reports/report_latest.html "$1" >/dev/null
HMC_SNAPSHOT=data/summary.tsv HMC_OUT=reports/figs python ../hmc-paper/paper/figs.py data >/dev/null
python C:/Users/owner/ai-memories-and-functionality/12_cognitive_architecture/owner_mail_replies/tadpole_owner_mail.py "$2" reports/report_latest.html reports/figs/fig_steps.png reports/figs/fig_tokens.png ${3:+"$3"} | tail -1
