import pandas as pd
from functools import lru_cache
from pathlib import Path

# CSV 파일 경로
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "subway_usage.csv"

@lru_cache(maxsize=1)
def load_data() -> pd.DataFrame:
    """
    지하철 이용량 CSV 데이터를 로드하고 DataFrame으로 반환.
    lru_cache로 한 번만 메모리에 로드해, API 호출마다 중복 로드를 방지함.
    """
    try:
        df = pd.read_csv(DATA_PATH)
    except FileNotFoundError:
        raise FileNotFoundError(f"데이터 파일을 찾을 수 없습니다: {DATA_PATH}")
    except Exception as e:
        raise RuntimeError(f"CSV 로드 중 오류 발생: {e}")
    if "년월일" in df.columns:
        df["년월일"] = pd.to_datetime(df["년월일"], errors="coerce")

    df = df.fillna(0)

    return df
