"""Schema / split / missingness invariants for the liberated dataset. Run: python tests/test_invariants.py"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from common import *
df = pd.read_csv(DATA)
assert df.shape == (172887, 41), df.shape
assert df.ID.nunique() == 220
assert set(df.Validation.unique()) == {0.0, 1.0}
assert (df.groupby("ID").Validation.nunique() == 1).all(), "split must be station-level"
n_te = df.loc[df.Validation == 1, "ID"].nunique(); assert (n_te, 220 - n_te) == (57, 163)
assert df.Date.min() == 20160301 and df.Date.max() == 20191001
missing = df.isna().sum(); assert missing["VWC_5"] == 4557 and missing["VWC_100"] == 47929 and missing["LS_B5"] == 16540
for L, (ntr, nte) in {"surface": (114807, 37231), "rootzone": (85179, 28642)}.items():
    X, y, ids, tr, _ = load_layer(L)
    assert (tr.sum(), (~tr).sum()) == (ntr, nte) and X.shape[1] == 32
    assert not set(ids[tr]) & set(ids[~tr])
print("all invariants hold")
