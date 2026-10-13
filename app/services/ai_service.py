"""
Universal AI Router & Provider Client (9router, opencode, OpenRouter, OpenAI compatible)
"""
import json
import re
import httpx
from typing import Dict, Any, List, Optional

class AIService:
    def __init__(self, base_url: str, api_key: str, model: str):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key.strip() if api_key else ""
        self.model = model.strip() if model else "google/gemini-2.0-flash-exp:free"

    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.4,
        max_tokens: int = 4000,
        response_format: Optional[str] = None
    ) -> str:
        """
        ارسال درخواست به اندپوینتهای سازگار با استاندارد OpenAI Chat Completions
        """
        if not self.api_key:
            raise ValueError("کلید درگاه هوش مصنوعی (API Key) وارد نشده است. لطفاً در پنل ادمین یا فرم، کلید 9router یا opencode را وارد نمایید.")

        endpoint = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }

        if response_format == "json":
            payload["response_format"] = {"type": "json_object"}

        async with httpx.AsyncClient(timeout=120.0) as client:
            try:
                response = await client.post(endpoint, headers=headers, json=payload)
                if response.status_code != 200:
                    error_text = response.text
                    raise RuntimeError(f"خطای هوش مصنوعی ({response.status_code}): {error_text}")

                data = response.json()
                content = data["choices"][0]["message"]["content"]
                return content
            except httpx.TimeoutException:
                raise TimeoutError("زمان پاسخ درگاه هوش مصنوعی به پایان رسید (Timeout). لطفاً مجدداً امتحان کنید.")
            except Exception as e:
                raise e

    @staticmethod
    def extract_json_block(text: str) -> Dict[str, Any]:
        """
        استخراج و پارس ایمن آبجکت JSON از متن تولیدشده توسط مدل
        """
        text = text.strip()
        # تلاش مستقیم برای پارس
        try:
            return json.loads(text)
        except Exception:
            pass

        # تلاش برای استخراج با regex از بین تگ‌های ```json
        json_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except Exception:
                pass

        # تلاش برای پیدا کردن اولین { و آخرین }
        start_idx = text.find("{")
        end_idx = text.rfind("}")
        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
            try:
                return json.loads(text[start_idx:end_idx + 1])
            except Exception:
                pass

        raise ValueError("پاسخ مدل هوش مصنوعی در قالب معتبر JSON قابل خواندن نبود.")
