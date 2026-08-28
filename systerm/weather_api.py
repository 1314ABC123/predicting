# -*- coding: utf-8 -*-
"""
weather_api.py —— 从 Open-Meteo 免费 API 自动获取真实太阳辐照数据

数据源说明：
- 地理编码（城市名→经纬度）：https://geocoding-api.open-meteo.com
- 历史太阳辐射：https://archive-api.open-meteo.com
- 免费、无需注册、无需 key，单位就是 MJ/m²（和预测单位一致）

说明：为什么不用 DeepSeek 这类大模型找数据？
大语言模型的知识有截止日期，无法实时查到今天的真实气象数据。
要"自动获取真实数据"，正确做法是调用免费气象数据 API，也就是本模块做的事。
"""

import json
import urllib.parse
import urllib.request
from datetime import date, timedelta

# 常用城市 中文名 → (纬度, 经度) 本地对照表（演示够用，可自行增删）
CITY_TABLE = {
    "扬州": (32.397, 119.436),
    "北京": (39.904, 116.407),
    "上海": (31.230, 121.474),
    "广州": (23.129, 113.264),
    "深圳": (22.543, 114.058),
    "南京": (32.060, 118.797),
    "苏州": (31.299, 120.585),
    "杭州": (30.274, 120.155),
    "武汉": (30.593, 114.305),
    "成都": (30.572, 104.067),
    "西安": (34.342, 108.940),
    "重庆": (29.563, 106.551),
}


def _get(url):
    """标准库请求 URL，返回解析后的 JSON"""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_location(city):
    """城市名 → (纬度, 经度)。优先本地中文表，否则调 Open-Meteo 地理编码。"""
    city = city.strip()
    if city in CITY_TABLE:
        return CITY_TABLE[city]

    url = (
        "https://geocoding-api.open-meteo.com/v1/search?name="
        + urllib.parse.quote(city)
        + "&count=1&language=zh"
    )
    try:
        data = _get(url)
        if data.get("results"):
            r = data["results"][0]
            return (r["latitude"], r["longitude"])
    except Exception:
        pass
    raise ValueError(
        f"找不到城市「{city}」，请改用拼音（如 Yangzhou）或把城市加进 weather_api.py 的 CITY_TABLE"
    )


def fetch_history(city, days=7):
    """获取某城市最近 days 天的真实太阳辐照数据，返回 [数值] 列表（单位 MJ/m²）"""
    lat, lon = get_location(city)
    end = date.today()
    start = end - timedelta(days=days - 1)

    url = (
        "https://archive-api.open-meteo.com/v1/archive?"
        f"latitude={lat}&longitude={lon}"
        f"&start_date={start.isoformat()}&end_date={end.isoformat()}"
        "&daily=shortwave_radiation_sum"
    )
    data = _get(url)
    daily = data.get("daily", {})
    values = daily.get("shortwave_radiation_sum", [])
    result = [round(float(v), 2) for v in values if v is not None]

    if not result:
        raise ValueError(f"没拿到 {city} 的辐照数据，可能是日期范围内缺数据")
    return result


if __name__ == "__main__":
    # 直接运行本文件可自测
    for city in ["扬州", "Beijing"]:
        try:
            print(city, "→", fetch_history(city, 7))
        except Exception as e:
            print(city, "→ 出错：", e)
