#!/bin/sh
set -eu

n8n import:workflow --input=/workflows/lookup.json
exec n8n execute --id=layoutLookupDemo --rawOutput
