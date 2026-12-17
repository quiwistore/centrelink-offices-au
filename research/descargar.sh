#!/bin/bash
# Descarga las fuentes oficiales (data.gov.au) a research/raw/ (no se commitea). Uso: bash research/descargar.sh
set -e
cd "$(dirname "$0")"; mkdir -p raw; cd raw
B=https://data.gov.au/data/dataset
dl() { [ -s "$1" ] || { curl -sfL -m 120 -o "$1" "$2"; sleep 2; }; ls -la "$1"; }
dl dss-sep-2026.xlsx "$B/cff2ae8a-55e4-47db-a66d-e177fe0ac6a0/resource/d6265eb3-c8f8-46dc-8209-78e4532b6d4b/download/dss-benefit-and-payment-recipient-demographics-september-2026.xlsx"
S=$B/3528bae9-7598-45ba-aafa-2cf9315ddfdb/resource
dl sd-q1-2627.xlsx "$S/009ca870-ad3d-4c69-ad20-aa114c89f6c5/download/quarter-1-26-27-services-australia-service-delivery-operational-data.xlsx"
dl sd-q4-2526.xlsx "$S/4b1af2ae-69a9-43ed-8e7f-e11a16f1b82f/download/quarter-4-25-26-services-australia-service-delivery-operational-data.xlsx"
dl sd-q3-2526.xlsx "$S/4ed7bd7d-e1d0-4e27-81ac-bab3a5b548ce/download/quarter-3-25-26-services-australia-service-delivery-operational-data.xlsx"
dl sd-q2-2526.xlsx "$S/1073be47-ae22-463c-add4-47891527c9b6/download/quarter-2-25-26-services-australia-service-delivery-operational-data.xlsx"
dl sd-q1-2526.xlsx "$S/97158076-0919-4c48-8ae8-9d067627e5a7/download/quarter-1-25-26-services-australia-service-delivery-operational-data.xlsx"
echo OK
