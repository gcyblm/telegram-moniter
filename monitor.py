import requests
import time
import os
from datetime import datetime

# 从环境变量读取配置（Koyeb会自动注入）
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")
API_URL = "https://guichen.icu/api_proxy.php"

# 记录上一次处理的最新期数
last_processed_period = None

def fetch_latest_data():
    """从API获取最新一期数据"""
    try:
        response = requests.get(API_URL, timeout=15)
        response.raise_for_status()
        data = response.json()
        # 取第一条（最新一期）
        latest = data["data"][0]
        return latest
    except Exception as e:
        print(f"[{datetime.now()}] 获取数据出错: {e}")
        return None

def send_telegram_message(message):
    """发送消息到Telegram"""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": message}
    try:
        response = requests.post(url, json=payload, timeout=10)
        print(f"[{datetime.now()}] 发送结果: {response.status_code}")
    except Exception as e:
        print(f"[{datetime.now()}] 发送失败: {e}")

def format_message(period, nums, sum_value):
    """格式化消息"""
    nums_str = ",".join(map(str, nums))
    return f"📢 新数据！\n期数：{period}\n结果：{nums_str}\n特码：{sum_value}"

def main():
    global last_processed_period
    print(f"[{datetime.now()}] 机器人启动，正在监听 {API_URL}")
    
    while True:
        latest = fetch_latest_data()
        if latest:
            period = latest["period"]
            # 初始化时记录但不发送
            if last_processed_period is None:
                last_processed_period = period
                print(f"[{datetime.now()}] 初始化完成，当前最新期数: {period}")
            # 发现新期数
            elif period != last_processed_period:
                print(f"[{datetime.now()}] 发现新数据! 期数: {period}")
                message = format_message(period, latest["nums"], latest["sum"])
                send_telegram_message(message)
                last_processed_period = period
        
        # 等待60秒后再次检查
        time.sleep(60)

if __name__ == "__main__":
    main()