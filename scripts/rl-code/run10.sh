for f in ch10_seeds ch10_regret_welch ch10_safe_filter ch10_obs_check; do echo "== $f"; ( time .venv/bin/python -I $f.py ) 2>&1 | grep -v "^$\|user\|sys" | tail -9; done
