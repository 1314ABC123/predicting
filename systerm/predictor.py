# -*- coding: utf-8 -*-
"""
predictor.py —— 简单演示版预测

预测方法：加权移动平均 + 最近趋势延伸 + 拟日内波动（纯演示，不涉及真实模型）。

数据来源（二选一）：
  方式 A：传 city → 自动从 Open-Meteo 拉真实历史辐照数据（推荐，演示效果好）
  方式 B：传 history → 直接用前端给的历史数据
"""

import math

from weather_api import fetch_history


def predict(input_data):
    """
    统一预测入口。

    输入示例（方式 A，自动取数）：
        {"days": 7, "city": "扬州"}
    输入示例（方式 B，手动给数据）：
        {"days": 7, "history": [4.2, 5.1, 6.3, ...]}

    返回：
        {
            "prediction": [ ... ],   # 未来几天的预测值
            "history":    [ ... ],   # 用到的历史数据（前端画图可对比用）
            "unit": "MJ/m²"
        }
    """
    days = int(input_data.get("days", 7))
    city = input_data.get("city", "").strip()
    history = input_data.get("history") or []

    # 方式 A：给了城市 → 自动拉真实数据
    if city:
        try:
            history = fetch_history(city, days=min(days + 7, 14))
        except Exception as e:
            return {"error": f"获取 {city} 数据失败：{e}", "prediction": [], "history": [], "unit": "MJ/m²"}

    # 方式 B 兜底：既没城市也没数据，给一组默认值保证能演示
    if not history:
        history = [5.0] * days

    prediction = _simple_predict(days, history)
    prediction = [round(max(0.0, float(x)), 2) for x in prediction]

    return {"prediction": prediction, "history": history, "unit": "MJ/m²"}


def _simple_predict(days, history):
    """
    简单预测算法（演示用）：
      1. 加权移动平均：取最近最多 7 天，越近权重越大，算出"基准值"
      2. 趋势延伸：看最近一段时间是涨是跌，让预测顺着走势走
      3. 加一个小的正弦波动，让曲线更自然
    """
    window = history[-7:] if len(history) >= 3 else history
    weights = list(range(1, len(window) + 1))
    base = sum(w * v for w, v in zip(weights, window)) / sum(weights)

    trend = 0.0
    if len(history) >= 2:
        span = min(len(history), 7)
        trend = (history[-1] - history[-span]) / span

    result = []
    for i in range(days):
        v = base + trend * (i + 1) + 0.6 * math.sin(i * 0.8)
        result.append(v)
    return result


if __name__ == "__main__":
    # 自测
    print("方式 A（城市自动取数）：", predict({"days": 7, "city": "扬州"}))
    print("方式 B（手动给数据）：", predict({"days": 7, "history": [4.2, 5.1, 6.3, 5.8, 6.9]}))
