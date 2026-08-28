# 太阳能辐照预测系统（演示版）

一个完整的**前后端分离**小系统：Flask 后端提供预测接口，前端页面调用接口、自动获取真实气象数据并展示趋势图。

## 运行方法

```bash
# 1. 安装依赖（只需一次）
pip install flask

# 2. 启动后端
python app.py

# 3. 浏览器打开
http://127.0.0.1:5000
```

## 项目结构

```
systerm/
├─ app.py              # Flask 后端：首页 + /api/fetch_data 取数接口 + /api/predict 预测接口
├─ predictor.py        # 简单演示预测算法（加权平均 + 趋势延伸）
├─ weather_api.py      # 从 Open-Meteo 免费 API 自动获取真实太阳辐照数据
├─ requirements.txt    # 依赖
└─ templates/
   └─ index.html       # 前端页面：城市输入 + 自动取数 + 预测 + ECharts 趋势图
```

## 数据从哪来？

输入城市名（如"扬州"），系统调用 **Open-Meteo 免费气象 API** 自动获取该城市最近 7 天的**真实太阳辐照数据**（单位 MJ/m²），然后基于这些真实数据做预测。

- 无需注册、无需 API key
- 内置中文城市表：扬州、北京、上海、广州、深圳、南京、苏州、杭州、武汉、成都、西安、重庆
- 其他城市可用拼音（如 Yangzhou），或自行往 `weather_api.py` 的 `CITY_TABLE` 里加

> 说明：为什么不用 DeepSeek 这类大模型找数据？
> 大语言模型的知识有截止日期，无法实时查到今天的气象数据。要"自动获取真实数据"，正确做法是调用免费气象数据 API（Open-Meteo），也就是 `weather_api.py` 在做的事。

## 前后端是怎么协作的

```
浏览器页面（index.html）
   │  1. 点"自动获取数据" → POST /api/fetch_data {city}
   ▼
Flask 后端（app.py）→ weather_api.py 拉真实数据
   │  2. 点"开始预测" → POST /api/predict {days, city, history}
   ▼
Flask 后端（app.py）→ predictor.predict()
   ▼
返回统一格式 {"code":0, "message":"success", "data":{...}}
   ▼
前端解析 code → 显示结果 + 画趋势图（蓝线预测 / 橙线真实历史）
```

## 预测算法

当前 `predictor.py` 用的是**简单演示算法**（加权移动平均 + 最近趋势延伸 + 拟日内波动），目的是让你快速跑通完整链路。

以后想换真实模型时，只需改 `predictor.py` 里的 `_simple_predict` 函数（输入是 `days` + `history`，输出是预测列表），前后端和接口协议都不用动。
