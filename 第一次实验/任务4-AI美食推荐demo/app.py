# -*- coding: utf-8 -*-
"""
AI 美食推荐对话 Demo —— 后端（填空版）
在任务3 传统版基础上"改造实现段"：MENU 查表 -> 调用大模型 API
运行方式：python app.py，然后浏览器打开 http://127.0.0.1:5000
依赖安装：pip install flask requests
"""
from flask import Flask, request, jsonify, render_template
import requests
import os

app = Flask(__name__)

# ========== 配置区（学生自行填写）==========
# 请将自己的阿里云 DashScope API Key 填入下方引号内，或设置环境变量 DASHSCOPE_API_KEY
# 获取地址：https://bailian.console.aliyun.com/（开通百炼服务后，在 API-KEY 管理页创建）
API_KEY = os.getenv('DASHSCOPE_API_KEY', 'your_api_key')  # TODO: 替换为你的 API Key
BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
MODEL_NAME = "qwen-plus"  # 模型名称

# 系统提示词：给模型注入"美食推荐助手"人设
SYSTEM_PROMPT = (
    "你是一位资深美食顾问。先给推荐菜品和餐厅，再给出人均价格与推荐理由，"
    "语气亲切，100字以内。"
)


# 页面路由：浏览器打开 http://127.0.0.1:5000 时，返回前端页面
@app.route('/')
def index():
    return render_template('index.html')


# 对话 API 路由：只接受 POST 请求            ←【填空4】
@app.route('/api/chat', methods=['POST'])
def chat():
    # 从请求体中解析 JSON 数据
    data = request.get_json()

    # 参数校验：缺少 message 字段时返回 400 错误
    if not data or 'message' not in data:
        return jsonify({'status': 'error', 'message': '缺少message参数'}), 400

    # 获取用户输入的消息
    user_message = data['message']

    try:
        # 调用大模型 API：请求头带 Bearer 鉴权
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {API_KEY}"
        }

        # 组装 messages 列表（system 人设 + user 消息）   ←【填空5】
        messages = [
            {'role': 'system', 'content': SYSTEM_PROMPT},
            {'role': 'user', 'content': user_message}
        ]

        payload = {
            "model": MODEL_NAME,
            "messages": messages
        }

        # 发送请求到模型 API
        response = requests.post(BASE_URL, json=payload, headers=headers, timeout=30)
        response.raise_for_status()  # 检查请求是否成功

        # 解析模型返回的 JSON
        api_result = response.json()

        # 从模型响应中取出 AI 回复文本（choices[0].message.content）←【填空6】
        ai_reply = api_result['choices'][0]['message']['content']

        # 把 AI 回复组装成 JSON 响应返回给前端
        return jsonify({
            'status': 'success',
            'reply': ai_reply
        })

    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'API调用失败: {str(e)}'}), 500
    except KeyError as e:
        return jsonify({'error': f'API响应格式错误: 缺少{str(e)}字段'}), 500


if __name__ == '__main__':
    # 启动服务，允许外部访问，端口为5000
    app.run(host='0.0.0.0', port=5000, debug=True)
