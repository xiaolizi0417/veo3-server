# 导入所需模块
from flask import Flask, request, jsonify
import json
import os
import requests

# 初始化 Flask 应用
app = Flask(__name__)

# 函数：用于下载视频文件
def download_video(url, save_path):
    try:
        print(f"开始下载: {url}")
        response = requests.get(url, stream=True)
        response.raise_for_status()
        with open(save_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"成功保存到: {save_path}")
        return True
    except requests.exceptions.RequestException as e:
        print(f"下载失败: {e}")
        return False

# 创建一个 API 端点(Endpoint)来接收回调
# Kie.ai 会向 "您的服务器域名/callback" 这个地址发送 POST 请求
@app.route('/callback', methods=['POST'])
def handle_callback():
    # 1. 接收 Kie.ai 发送的 JSON 数据
    callback_data = request.json
    print("收到回调数据:")
    print(json.dumps(callback_data, indent=2, ensure_ascii=False))

    # 2. 解析数据
    task_id = callback_data.get('data', {}).get('taskId')
    status_code = callback_data.get('code')
    
    # 3. 根据状态码执行操作
    if status_code == 200:
        video_urls = callback_data['data']['info']['resultUrls']
        print(f"任务 {task_id} 成功。")
        
        # 4. (可选) 触发视频下载
        if video_urls:
            first_video_url = video_urls[0]
            # 定义保存的文件名，可以根据 taskId 命名以防重复
            save_filename = f"{task_id}.mp4"
            download_video(first_video_url, save_filename)
    else:
        error_message = callback_data.get('msg')
        print(f"任务 {task_id} 失败。原因: {error_message}")
    
    # 5. 返回一个 200 OK 响应，告知 Kie.ai 您已成功接收
    return jsonify({'status': 'received'}), 200

# 主程序入口
if __name__ == '__main__':
    # '0.0.0.0' 表示允许从任何网络地址访问
    # port=3000 是服务运行的端口号
    app.run(host='0.0.0.0', port=3000)