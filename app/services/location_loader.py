import pandas as pd
from pathlib import Path
from functools import lru_cache

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "station_info.xlsx"

@lru_cache(maxsize=1)
def load_station_locations() -> pd.DataFrame:
    """
    Excel에서 모든 역의 위치 정보를 로드
    """
    try:
        df = pd.read_excel(DATA_PATH)
    except FileNotFoundError:
        raise FileNotFoundError(f"파일을 찾을 수 없습니다: {DATA_PATH}")
    except Exception as e:
        raise RuntimeError(f"엑셀 로드 중 오류 발생: {e}")

    # 필요한 컬럼만 선택 & 이름 통일
    df = df.rename(columns={
        "id": "역번호",
        "name": "역명",
        "point_y": "위도",
        "point_x": "경도",
        "city_name": "도시",
        "routeType_name": "노선"
    })

    df = df[["역번호", "역명", "위도", "경도", "도시", "노선"]]

    # 결측치 제거 및 타입 변환
    df = df.dropna(subset=["위도", "경도"])
    df["위도"] = df["위도"].astype(float)
    df["경도"] = df["경도"].astype(float)

    return df

def filter_busan() -> pd.DataFrame:
    """
    city_name이 '부산'인 역만 필터
    """
    df = load_station_locations()
    return df[df["도시"] == "부산"]