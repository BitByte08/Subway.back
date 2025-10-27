from fastapi import FastAPI
import uvicorn
from services.analyzer import *
from services.location_loader import filter_busan
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://subway.bitworkspace.kr"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,          # 허용할 Origin 목록
    allow_credentials=True,
    allow_methods=["*"],            # 모든 HTTP 메서드 허용 (GET, POST 등)
    allow_headers=["*"],            # 모든 헤더 허용
)

@app.get("/stations/usage/all")
async def stations_usage_all():
    avg = get_all_stations_monthly_average()
    return {"data": avg}

@app.get("/stations/congestion/all")
async def stations_congestion_all():
    avg = get_all_stations_monthly_average_with_global_congestion()
    return {"data": avg}

@app.get("/stations/usage/{station_name}")
async def stations_usage(station_name: str):
    avg = calculate_monthly_average(station_name)
    if not avg:
        return {"data": "not found"}
    return {"data": {station_name: avg}}

@app.get("/stations/location")
def stations_location():
    df = filter_busan()
    stations = df.to_dict(orient="records")
    return {"data": stations}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)