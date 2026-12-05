cd "$(dirname "$0")"
python3 -I run_sql_sections.py ch09_incident_cost.sql 2>&1 | tail -25
./dc-python -I ch09_bid_contract.py 2>&1 | tail -8
