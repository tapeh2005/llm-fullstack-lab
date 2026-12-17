# -*- coding: utf-8 -*-
"""任务2 客户端：向本地 Flask 服务端发送 prompt，接收并打印处理结果"""
import requests

# 1. 定义服务端接口地址（需与服务端的 host 和 port 对应）
# 本地调用：http://127.0.0.1:5000/process-prompt
server_url = "http://127.0.0.1:5000/process-prompt"

# 2. 准备请求数据：携带 prompt 参数（JSON 格式）
payload = {
    "prompt": "珠海科技学院的由来"
}

# 3. 发送 POST 请求（json=payload 自动设置 Content-Type: application/json）
try:
    response = requests.post(server_url, json=payload, timeout=30)  # 超时时间 30 秒

    # 4. 处理响应结果：200 表示请求成功
    if response.status_code == 200:
        result = response.json()  # 解析 JSON 响应
        print("请求成功！")
        print(f"服务端返回：{result}")
    else:
        # 非 200 状态码：打印错误信息（如 400 缺少参数）
        print(f"请求失败，状态码：{response.status_code}")
        print(f"错误信息：{response.json().get('error')}")

except requests.exceptions.RequestException as e:
    print(f"请求异常：{e}")