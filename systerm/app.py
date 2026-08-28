# -*- coding: utf-8 -*-
"""
app.py —— Flask 主程序（系统后端）

运行方法（在项目文件夹里打开终端）：
    pip install flask
    python app.py

然后浏览器打开：http://127.0.0.1:5000
"""

from flask import Flask, render_template, jsonify, request
from predictor import predict
from weather_api import fetch_history

app = Flask(__name__)


# ============ 统一 API 协议（第 7 课） ============
# 所有接口都返回同一个格式：{"code": 0, "message": "...", "data": ...}
# code = 0 成功；非 0 失败

def ok(data=None, message="success"):
    return jsonify({"code": 0, "message": message, "data": data})


def fail(code=500, message="服务器错误"):
    return jsonify({"code": code, "message": message, "data": None}), code


# ============ 页面路由 ============

@app.route("/")
def index():
    """首页：返回前端页面"""
    return render_template("index.html")


# ============ 业务接口 ============

@app.route("/api/fetch_data", methods=["POST"])
def fetch_data_api():
    """获取数据接口：输入城市名，返回该城市最近的真实太阳辐照数据"""
    data = request.get_json(silent=True)
    city = (data or {}).get("city", "").strip()
    if not city:
        return fail(400, "请提供城市名")

    try:
        history = fetch_history(city, days=7)
    except Exception as e:
        return fail(400, f"获取数据失败：{e}")

    return ok({"city": city, "history": history, "unit": "MJ/m²"})


@app.route("/api/predict", methods=["POST"])
def predict_api():
    """预测接口：前端把参数传过来，后端调用算法，返回结果"""
    # silent=True：解析失败时返回 None 而不是抛异常，统一走我们的错误格式
    data = request.get_json(silent=True)
    if data is None:
        return fail(400, "没有收到 JSON 数据")

    try:
        result = predict(data)              # 调用你的预测算法
    except Exception as e:
        return fail(500, f"预测出错：{e}")

    # 算法内部发现的问题（如城市取数失败）走统一错误格式
    if result.get("error"):
        return fail(400, result["error"])

    return ok(result)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
