import pandas as pd
from services.data_loader import load_data

def calculate_monthly_average(station_name: str) -> dict:
    """
    주어진 역의 한 달치 시간대별 평균 이용객 수를 반환합니다.
    IQR 기반 이상치 보정을 수행합니다.
    """
    df = load_data()

    # 해당 역 필터링
    station_data = df[df["역명"] == station_name]
    if station_data.empty:
        return {}

    # 시간대 컬럼만 추출
    time_cols = [col for col in df.columns if "시-" in col]

    # 이상치 보정 (IQR)
    q1 = station_data[time_cols].quantile(0.25)
    q3 = station_data[time_cols].quantile(0.75)
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    # 이상치 보정: clip
    station_data_clipped = station_data.copy()
    station_data_clipped[time_cols] = station_data_clipped[time_cols].clip(lower=lower_bound, upper=upper_bound, axis=1)

    # 시간대별 평균 계산
    avg_usage = station_data_clipped[time_cols].mean().round(0).astype(int).to_dict()

    return avg_usage

def get_all_stations_monthly_average() -> dict:
    """
    모든 역에 대해 한 달치 시간대별 평균 이상치 보정값을 반환합니다.
    {
        "역명1": { "00시-01시": xx, ... },
        "역명2": { ... },
        ...
    }
    """
    df = load_data()
    stations = df["역명"].unique()
    result = {}
    for station in stations:
        result[station] = calculate_monthly_average(station)
    return result

def get_all_stations_monthly_average_with_global_congestion() -> dict:
    """
    모든 역 시간대별 평균 + 전역 기준 혼잡도 계산
    """
    df = load_data()
    time_cols = [col for col in df.columns if "시-" in col]

    # 역별 시간대 평균 계산 + IQR 이상치 보정
    result_avg = {}
    for station in df["역명"].unique():
        station_data = df[df["역명"] == station]
        q1 = station_data[time_cols].quantile(0.25)
        q3 = station_data[time_cols].quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        clipped = station_data[time_cols].clip(lower=lower, upper=upper, axis=1)
        result_avg[station] = clipped.mean()

    # 전역 최대값
    global_max = max(avg.max() for avg in result_avg.values())

    # 혼잡도 계산
    result = {}
    for station, avg in result_avg.items():
        station_result = {}
        for col in time_cols:
            congestion = round(avg[col] / global_max, 1) if global_max > 0 else 0
            station_result[col] = {
                "avg": int(round(avg[col],0)),
                "congestion": congestion
            }
        result[station] = station_result

    return result