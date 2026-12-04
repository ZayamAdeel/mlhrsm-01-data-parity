"""Step 2: RF-40 baseline parity (Tables I, II). Python port of the Peng et al. RF-40 (min leaf 10, mtry p/3)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from sklearn.ensemble import RandomForestRegressor
# Reference values available in the paper draft (Peng et al.): R^2 only. Fill the others when you have them.
R_REF = {"surface": {"R2": 0.625, "NSE": None, "BIAS": None}, "rootzone": {"R2": 0.552, "NSE": None, "BIAS": None}}
res = {}
for layer in ["surface", "rootzone"]:
    X, y, ids, tr, d = load_layer(layer)
    runs = []
    for s in range(5):  # 5 seeds -> variance band for reading the Delta column
        rf = RandomForestRegressor(n_estimators=40, min_samples_leaf=10, max_features=1/3, n_jobs=-1, random_state=SEED + s).fit(X[tr], y[tr])
        runs.append(point_metrics(y[~tr], rf.predict(X[~tr])))
    m = {k: float(np.mean([r[k] for r in runs])) for k in runs[0]}
    sd = {k: float(np.std([r[k] for r in runs])) for k in runs[0]}
    res[layer] = {"python_mean_5seeds": m, "python_sd_5seeds": sd, "r_reference": R_REF[layer],
                  "delta_R2": m["R2"] - R_REF[layer]["R2"]}
    print(layer, {k: round(v, 3) for k, v in m.items()}, "sd", {k: round(v, 3) for k, v in sd.items() if k in ("NSE", "R2")})
os.makedirs(os.path.join(os.path.dirname(__file__), "..", "results"), exist_ok=True)
json.dump(res, open(os.path.join(os.path.dirname(__file__), "..", "results", "parity.json"), "w"), indent=1)
