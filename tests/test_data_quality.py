import json, pandas as pd
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def test_summary_exists_and_labelled():
    s=json.loads((ROOT/"outputs/summary.json").read_text())
    assert any(w in s["data"] for w in ["SYNTHETIC","SIMULATED"])
def test_data_file_quality():
    f=list((ROOT/"data").glob("*.csv")); assert f
    df=pd.read_csv(f[0]); assert len(df)>1000
    assert df.isna().mean().max()<0.05
def test_charts_exist():
    assert list((ROOT/"charts").glob("*.png"))
