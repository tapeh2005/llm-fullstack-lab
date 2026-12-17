# -*- coding: utf-8 -*-
"""
美食推荐 Demo —— 后端（填空版）
运行方式：python app.py，然后浏览器打开 http://127.0.0.1:5000
依赖安装：pip install flask
"""
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

# 内置"菜单数据库"：口味偏好 -> 推荐菜品（传统规则法，无 AI）
MENU = {
    "辣":     {"dish": "麻婆豆腐", "restaurant": "川香园", "price": 28},
    "清淡":   {"dish": "清蒸鲈鱼", "restaurant": "粤味轩", "price": 58},
    "甜":     {"dish": "糖醋排骨", "restaurant": "苏杭小馆", "price": 42},
    "咸鲜":   {"dish": "白灼虾",   "restaurant": "潮汕牛肉店", "price": 68},
}
# 未命中口味时的默认推荐
DEFAULT = {"dish": "红烧肉", "restaurant": "家常菜馆", "price": 38}


# 页面路由：浏览器打开 http://127.0.0.1:5000 时，返回前端页面
@app.route('/')
def index():
    return render_template('index.html')


# 【填空4】定义推荐 API 路由：URL 为 /api/recommend，只接受 POST 请求
# 提示：参考上面 '/' 路由的写法，装饰器写法为 @app.route(路径, methods=[...])
# 注意：只写一行装饰器即可，不要修改下面的函数定义
# 推荐 API 路由：只接受 POST 请求          ←【填空4】
@app.route('/api/recommend', methods=['POST'])
def recommend():
    # 从请求体中解析 JSON 数据              ←【填空5】
    data = request.get_json()

    # 参数校验：缺少 preference 字段时返回 400 错误
    if not data or 'preference' not in data:
        return jsonify({'status': 'error', 'message': '缺少preference参数'}), 400

    # 获取用户输入的口味偏好
    preference = data['preference']

    # 查询"菜单数据库"：命中返回对应菜品，未命中返回默认推荐
    item = MENU.get(preference, DEFAULT)

    # 把推荐结果组装成 JSON 响应返回给前端     ←【填空6】
    return jsonify({
        'status': 'success',
        'preference': preference,
        'recommendation': item
    })


if __name__ == '__main__':
    # 启动服务，允许外部访问，端口为5000
    app.run(host='0.0.0.0', port=5000, debug=True)
