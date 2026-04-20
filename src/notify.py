"""
通知模块
支持Server酱推送
"""
import requests

from config import Config


class Notifier:
    """通知器类"""

    SERVER_CHAN_API_URL = "https://sctapi.ftqq.com/{}.send"

    @classmethod
    def send_server_chan(cls, title: str, content: str = "") -> bool:
        """
        发送Server酱通知

        Args:
            title: 通知标题
            content: 通知内容（可选）

        Returns:
            bool: 是否发送成功
        """
        send_key = Config.SERVER_CHAN_SEND_KEY
        if not send_key:
            # 未配置SendKey，跳过通知
            return False

        url = cls.SERVER_CHAN_API_URL.format(send_key)

        try:
            response = requests.post(url, data={
                "title": title,
                "desp": content
            }, timeout=10)
            result = response.json()

            if result.get("code") == 0:
                print(f"Server酱通知发送成功: {title}")
                return True
            else:
                print(f"Server酱通知发送失败: {result.get('message', '未知错误')}")
                return False
        except Exception as e:
            print(f"Server酱通知发送异常: {e}")
            return False
