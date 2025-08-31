# 导入我们需要的工具包
import requests  # 导入用于发送网络请求的库
import time      # 导入用于让程序“暂停”一会的库
import json      # 导入用于美观地打印结果的库

# --- 1. 配置区：请在这里填入您的信息 ---
API_KEY = "ba664457c6b566b071ff8e20e7c0274e"  # TODO: 把这里替换成您自己的 API Key!
BASE_URL = "https://api.kie.ai/api/v1/veo"

# --- 2. 封装功能：把每一步操作写成一个独立的“积木” ---

def submit_generation_task(prompt_text):
    """
    第一块积木：提交视频生成任务
    :param prompt_text: 你想让视频描述什么，比如 "一只猫在弹钢琴"
    :return: 任务ID (taskId) 或者 None (如果失败)
    """
    print("--- 步骤 1: 开始提交视频生成任务 ---")
    
    # 准备请求的地址和数据
    url = f"{BASE_URL}/generate"
    
    # 准备请求头，就像是信封，写上我们的身份信息（API Key）
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    # 准备请求体，就像是信的内容，告诉服务器我们想做什么
    payload = {
        "prompt": prompt_text,
        "model": "veo3",
        "aspectRatio": "16:9"
    }
    
    try:
        # 发送 POST 请求（“寄出信件”）
        response = requests.post(url, json=payload, headers=headers)
        
        # 检查服务器是否成功接收了我们的请求
        response.raise_for_status()  # 如果请求失败（比如404, 500），这里会报错
        
        result = response.json()  # 将服务器返回的 JSON 字符串转换成 Python 字典
        
        if result.get('code') == 200:
            task_id = result['data']['taskId']
            print(f"任务提交成功！获得了任务 ID: {task_id}")
            return task_id
        else:
            print(f"任务提交失败，服务器返回信息: {result.get('msg')}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"网络请求出错: {e}")
        return None

def check_task_status(task_id):
    """
    第二块积木：查询任务的状态
    :param task_id: 任务的唯一ID
    :return: 任务的状态信息字典，或者 None (如果查询失败)
    """
    print(f"--- 步骤 2: 查询任务 {task_id} 的状态 ---")
    
    url = f"{BASE_URL}/record-info?taskId={task_id}"
    headers = {"Authorization": f"Bearer {API_KEY}"}
    
    try:
        # 发送 GET 请求（“打电话问问情况”）
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        result = response.json()
        
        if result.get('code') == 200:
            return result['data']  # 返回包含状态信息的整个 'data' 部分
        else:
            print(f"查询失败，服务器返回信息: {result.get('msg')}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"网络请求出错: {e}")
        return None

def wait_for_video_completion(task_id):
    """
    第三块积木：持续等待直到视频生成完成
    :param task_id: 任务ID
    :return: 视频的URL列表，或者 None (如果失败或超时)
    """
    print("--- 步骤 3: 进入等待模式，直到视频生成完成 ---")
    
    # 我们设置一个超时时间，比如10分钟，防止无限等待
    timeout_seconds = 600
    start_time = time.time()
    
    while True:
        # 检查是否超时
        if time.time() - start_time > timeout_seconds:
            print("等待超时！任务可能需要更长时间，请稍后手动查询。")
            return None
            
        task_data = check_task_status(task_id)
        
        if task_data:
            status = task_data.get('successFlag')
            if status == 1:
                print("🎉 生成成功！")
                # 美观地打印整个成功返回的结果
                print(json.dumps(task_data, indent=2, ensure_ascii=False))
                return task_data['response']['resultUrls']
            elif status in [2, 3]:
                print(f"❌ 生成失败！原因: {task_data.get('errorMessage')}")
                return None
            else: # status == 0
                print("视频还在生成中，请耐心等待...")
                # 让程序暂停30秒，避免过于频繁地查询
                time.sleep(30)
        else:
            # 如果查询本身就失败了，直接退出
            return None


# --- 3. 主流程：把所有“积木”按顺序拼接起来 ---
if __name__ == "__main__":
    # 在这里定义你想生成的视频内容
    my_prompt = "一只戴着宇航员头盔的可爱小猫，漂浮在浩瀚的宇宙中，背景是璀璨的星河"
    
    # 第一步：提交任务
    task_id = submit_generation_task(my_prompt)
    
    # 如果成功获得了 task_id，才进行下一步
    if task_id:
        # 第二步：等待任务完成
        video_urls = wait_for_video_completion(task_id)
        
        if video_urls:
            print("\n--- 最终结果 ---")
            print("您的视频已生成，下载链接如下:")
            for url in video_urls:
                print(url)