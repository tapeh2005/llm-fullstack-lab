# -*- coding: utf-8 -*-
"""任务2 服务端：Flask 接收 prompt，转发阿里云 DashScope（OpenAI 兼容）API 并返回结果"""
from flask import Flask, request, jsonify
import requests
import os

app = Flask(__name__)

# ========== 配置区 ==========
# 方式一：将下方 'your_api_key' 替换为你自己的 Key
# 方式二（推荐）：设置环境变量 DASHSCOPE_API_KEY，避免硬编码泄露
API_KEY = os.getenv('DASHSCOPE_API_KEY', 'your_api_key')
BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
MODEL_NAME = "qwen-plus"  # 模型名称


@app.route('/process-prompt', methods=['POST'])
def process_prompt():
    # 获取请求中的JSON数据
    data = request.get_json()

    # 检查是否包含prompt字段
    if not data or 'prompt' not in data:
        return jsonify({'error': '缺少prompt参数'}), 400

    # 检查API Key是否配置
    if not API_KEY:
        return jsonify({'error': 'API Key未配置，请设置环境变量DASHSCOPE_API_KEY'}), 500

    # 获取prompt内容
    prompt = data['prompt']

    try:
        # 调用第三方API处理prompt
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {API_KEY}"
        }
        payload = {
            "model": MODEL_NAME,
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }

        # 发送请求到API
        response = requests.post(BASE_URL, json=payload, headers=headers, timeout=30)
        response.raise_for_status()  # 检查请求是否成功

        # 解析API响应
        api_result = response.json()
        ai_response = api_result['choices'][0]['message']['content']

        # 返回处理结果
        return jsonify({
            'status': 'success',
            'original_prompt': prompt,
            'response': ai_response
        })

    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'API调用失败: {str(e)}'}), 500
    except KeyError as e:
        return jsonify({'error': f'API响应格式错误: 缺少{str(e)}字段'}), 500


if __name__ == '__main__':
    # 启动服务，允许外部访问，端口为5000
    app.run(host='0.0.0.0', port=5000, debug=True)