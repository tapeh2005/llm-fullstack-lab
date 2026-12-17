# -*- coding: utf-8 -*-
"""
AI 学习问答助手 —— 后端（本实验提供完整版，无需填空）
在实验1 /api/chat 基础上升级：接收前端发来的完整对话历史 {messages: [...]}，
在最前面拼上 system 人设后整体转发给模型，支持多轮对话上下文。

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

# 系统提示词：给模型注入"编程学习助教"人设
SYSTEM_PROMPT = (
    "你是一位耐心的编程学习助教，擅长用通俗易懂的方式讲解概念。"
    "回答学生问题时先给结论、再给解释，必要时给一个简短的代码示例，"
    "整体控制在200字以内。"
)


# 页面路由：浏览器打开 http://127.0.0.1:5000 时，返回前端页面
@app.route('/')
def index():
    return render_template('index.html')


# 对话 API 路由：接收前端发来的完整对话历史，整体转发给模型
@app.route('/api/chat', methods=['POST'])
def chat():
    # 从请求体中解析 JSON 数据
    data = request.get_json()

    # 兼容两种请求体：
    # （1）多轮：{"messages": [{"role": "user", "content": "..."}, ...]}
    # （2）单轮：{"message": "..."}（实验1 的老格式）
    if data and 'messages' in data and isinstance(data['messages'], list):
        history = data['messages']
    elif data and 'message' in data:
        history = [{'role': 'user', 'content': data['message']}]
    else:
        return jsonify({'status': 'error', 'message': '缺少messages参数'}), 400

    # 校验历史消息格式：每条必须有 role 和 content
    for msg in history:
        if not isinstance(msg, dict) or 'role' not in msg or 'content' not in msg:
            return jsonify({'status': 'error', 'message': 'messages格式错误'}), 400

    try:
        # 调用大模型 API：请求头带 Bearer 鉴权
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {API_KEY}"
        }

        # 在历史消息最前面拼上 system 人设，整体转发给模型（多轮上下文的关键）
        messages = [{'role': 'system', 'content': SYSTEM_PROMPT}] + history
        payload = {
            "model": MODEL_NAME,
            "messages": messages
        }

        # 发送请求到模型 API
        response = requests.post(BASE_URL, json=payload, headers=headers, timeout=30)
        response.raise_for_status()  # 检查请求是否成功

        # 解析模型返回的 JSON
        api_result = response.json()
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
