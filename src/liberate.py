"""Step 1: all.rda (R binary) -> open CSV.GZ, with no R / rgdal needed. Usage: python src/liberate.py path/to/all.rda"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import rdaparse
src = sys.argv[1]
df = rdaparse.to_df(src)
out = os.path.join(os.path.dirname(__file__), "..", "data", "all.csv.gz")
df.to_csv(out, index=False, compression="gzip")
print("wrote", os.path.abspath(out), df.shape)
