"""
舆情监控 - 飞书客户端
"""
import requests
import json
import time
from typing import Optional
from config import FEISHU_APP_ID, FEISHU_APP_SECRET, FEISHU_CHAT_ID, HEADERS

FEISHU_TOKEN_URL = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
FEISHU_MESSAGE_URL = "https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=chat_id"


class FeishuClient:
    def __init__(self):
        self.app_id = FEISHU_APP_ID
        self.app_secret = FEISHU_APP_SECRET
        self.chat_id = FEISHU_CHAT_ID
        self._token = None
        self._token_expires_at = 0

    def _get_token(self) -> Optional[str]:
        if self._token and time.time() < self._token_expires_at - 60:
            return self._token
        try:
            resp = requests.post(FEISHU_TOKEN_URL, headers={"Content-Type": "application/json"},
                                 json={"app_id": self.app_id, "app_secret": self.app_secret}, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            if data.get("code") == 0:
                self._token = data.get("tenant_access_token")
                self._token_expires_at = time.time() + 7200
                return self._token
        except Exception as e:
            print(f"[飞书] token获取失败: {e}")
        return None

    def send_card(self, title: str, elements: list) -> bool:
        """发送卡片消息"""
        token = self._get_token()
        if not token:
            return False
        card = {
            "receive_id": self.chat_id,
            "msg_type": "interactive",
            "content": json.dumps({
                "config": {"wide_screen_mode": True},
                "header": {"title": {"tag": "plain_text", "text": title}, "template": "blue"},
                "elements": elements
            })
        }
        return self._send_raw(card, token)

    def _send_raw(self, card: dict, token: str) -> bool:
        try:
            resp = requests.post(FEISHU_MESSAGE_URL, headers={**HEADERS, "Authorization": f"Bearer {token}"},
                                 json=card, timeout=15)
            result = resp.json()
            if result.get("code") == 0:
                print(f"[飞书] 发送成功")
                return True
            else:
                print(f"[飞书] 发送失败: {result.get('msg')}")
                return False
        except Exception as e:
            print(f"[飞书] 发送异常: {e}")
            return False

    def send_text(self, content: str) -> bool:
        token = self._get_token()
        if not token:
            return False
        payload = {
            "receive_id": self.chat_id,
            "msg_type": "text",
            "content": json.dumps({"text": content})
        }
        try:
            resp = requests.post(FEISHU_MESSAGE_URL, headers={**HEADERS, "Authorization": f"Bearer {token}"},
                                 json=payload, timeout=15)
            result = resp.json()
            return result.get("code") == 0
        except:
            return False
