import requests
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 获取API密钥
api_key = os.getenv("DEEPSEEK_API_KEY")
if not api_key:
    print("错误: 未找到DEEPSEEK_API_KEY环境变量")
    exit(1)

# DeepSeek API配置
base_url = "https://api.deepseek.com/v1/chat/completions"
model_name = "deepseek-chat"

# 测试请求
messages = [
    {"role": "system", "content": "你是一个测试助手，只返回简单的响应。"},
    {"role": "user", "content": "请返回'API连接成功'"}
]

payload = {
    "model": model_name,
    "messages": messages,
    "temperature": 0.1,
    "max_tokens": 100,
    "top_p": 0.95,
    "stream": False
}

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

print("正在测试DeepSeek API连接...")
try:
    response = requests.post(base_url, headers=headers, json=payload)
    print(f"HTTP状态码: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print("API连接成功！")
        print(f"响应内容: {result['choices'][0]['message']['content']}")
    else:
        print(f"API请求失败: {response.status_code}")
        print(f"错误信息: {response.text}")
        
        # 尝试解析错误响应
        try:
            error_data = response.json()
            if "error" in error_data:
                print(f"错误详情: {error_data['error']}")
        except Exception:
            pass
            
except requests.exceptions.RequestException as e:
    print(f"网络错误: {e}")
except Exception as e:
    print(f"其他错误: {e}")
