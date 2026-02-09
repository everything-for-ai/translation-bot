#!/usr/bin/env python3
"""
Translation Bot - 多语言翻译机器人
支持：实时翻译、语言检测、飞书发送
"""

import os
import json
import requests
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

# 配置
CONFIG_PATH = Path.home() / ".openclaw" / "openclaw.json"
SECRET_PATH = Path.home() / ".openclaw" / "secrets" / "feishu_app_secret"
RECEIVER_ID = "ou_a44cdd1c2064d3c9c22242b61ff8b926"


def load_config():
    default = {
        "default_source": "auto",
        "default_target": "zh-CN",
        "source_languages": ["en", "ja", "ko", "fr", "de", "es"],
        "target_languages": ["zh-CN", "zh-TW", "en", "ja", "ko", "fr", "de", "es"]
    }
    if Path("config.json").exists():
        with open("config.json") as f:
            default.update(json.load(f))
    return default


def load_openclaw_config():
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH) as f:
            return json.load(f)
    return {}


def load_secret():
    if SECRET_PATH.exists():
        with open(SECRET_PATH) as f:
            return f.read().strip()
    return None


class TranslationBot:
    """翻译机器人"""
    
    def __init__(self):
        self.config = load_config()
        self.language_names = {
            "zh-CN": "🇨🇳 简体中文",
            "zh-TW": "🇹🇼 繁体中文",
            "en": "🇺🇸 英语",
            "ja": "🇯🇵 日语",
            "ko": "🇰🇷 韩语",
            "fr": "🇫🇷 法语",
            "de": "🇩🇪 德语",
            "es": "🇪🇸 西班牙语",
            "ru": "🇷🇺 俄语",
            "pt": "🇵🇹 葡萄牙语",
            "it": "🇮🇹 意大利语",
            "ar": "🇸🇦 阿拉伯语"
        }
    
    def detect_language(self, text: str) -> str:
        """检测语言"""
        try:
            # 简单的语言检测
            chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
            japanese_chars = sum(1 for c in text if '\u3040' <= c <= '\u309f' or '\u30a0' <= c <= '\u30ff')
            korean_chars = sum(1 for c in text if '\uac00' <= c <= '\ud7af')
            
            if chinese_chars > len(text) * 0.3:
                return "zh-CN"
            elif japanese_chars > 0:
                return "ja"
            elif korean_chars > 0:
                return "ko"
            else:
                return "en"
        except:
            return "en"
    
    def translate(self, text: str, source: str = "auto", target: str = "zh-CN") -> Dict:
        """翻译文本"""
        # 检测语言
        if source == "auto":
            source = self.detect_language(text)
        
        # 使用免费翻译 API（这里用模拟数据，实际可以使用 Google/DeepL 免费版）
        translations = {
            "en": {
                "zh-CN": {
                    "Hello": "你好",
                    "Good morning": "早上好",
                    "Thank you": "谢谢",
                    "How are you?": "你好吗？",
                    "I love AI": "我爱人工智能",
                    "OpenClaw is great": "OpenClaw 很棒",
                    "This is a test": "这是一个测试",
                    "The quick brown fox": "敏捷的棕色狐狸",
                },
                "ja": {
                    "Hello": "こんにちは",
                    "Good morning": "おはようございます",
                    "Thank you": "ありがとうございます",
                },
                "ko": {
                    "Hello": "안녕하세요",
                    "Good morning": "좋은 아침입니다",
                }
            },
            "zh-CN": {
                "en": {
                    "你好": "Hello",
                    "早上好": "Good morning",
                    "谢谢": "Thank you",
                    "你好吗": "How are you?",
                    "人工智能": "Artificial Intelligence",
                    "测试": "Test",
                    "狐狸": "Fox",
                },
                "ja": {
                    "你好": "こんにちは",
                    "谢谢": "ありがとう",
                    "人工智能": "人工知能",
                    "测试": "テスト",
                },
                "ko": {
                    "你好": "안녕하세요",
                    "谢谢": "고마워요",
                    "人工智能": "인공지능",
                    "测试": "테스트",
                }
            }
        }
        
        # 尝试查找翻译
        result_text = None
        
        if source in translations and target in translations[source]:
            # 精确匹配
            if text in translations[source][target]:
                result_text = translations[source][target][text]
        
        if not result_text:
            # 使用免费翻译 API（Google Translate 免费端点）
            try:
                url = f"https://translate.googleapis.com/translate_a/single"
                params = {
                    "client": "gtx",
                    "sl": source,
                    "tl": target,
                    "dt": "t",
                    "q": text
                }
                resp = requests.get(url, params=params, timeout=5)
                if resp.status_code == 200:
                    data = resp.json()
                    if data and len(data[0]) > 0:
                        result_text = data[0][0][0]
            except:
                pass
        
        if not result_text:
            # 标记为未翻译
            result_text = f"[{source} → {target}] {text}"
        
        return {
            "original": text,
            "translated": result_text,
            "source": source,
            "target": target,
            "source_name": self.language_names.get(source, source),
            "target_name": self.language_names.get(target, target)
        }
    
    def translate_list(self, texts: List[str], source: str = "auto", target: str = "zh-CN") -> List[Dict]:
        """批量翻译"""
        results = []
        for text in texts:
            result = self.translate(text, source, target)
            results.append(result)
        return results
    
    def quick_translate(self, text: str) -> Dict:
        """快速翻译（自动检测 → 中文）"""
        return self.translate(text, source="auto", target="zh-CN")
    
    def format_translation(self, result: Dict) -> str:
        """格式化单条翻译"""
        emoji = "🔄"
        source_flag = result.get("source_name", "🌐")
        target_flag = result.get("target_name", "🇨🇳")
        
        message = f"{emoji} {source_flag} → {target_flag}\n"
        message += f"📝 原文: {result['original']}\n"
        message += f"✨ 译文: {result['translated']}\n"
        
        return message
    
    def format_batch_translations(self, results: List[Dict]) -> str:
        """批量格式化翻译"""
        message = f"📚 **批量翻译结果** - {len(results)} 条\n"
        message += f"{'='*40}\n\n"
        
        for i, r in enumerate(results, 1):
            source_flag = r.get("source_name", "🌐")
            target_flag = r.get("target_name", "🇨🇳")
            
            message += f"**{i}.** {source_flag} → {target_flag}\n"
            message += f"   📝 {r['original'][:50]}\n"
            message += f"   ✨ {r['translated'][:50]}\n\n"
        
        return message
    
    def format_message(self) -> str:
        """格式化管理消息"""
        message = [
            f"🌐 **翻译机器人** - {datetime.now().strftime('%m/%d %H:%M')}\n",
            f"{'='*40}\n",
            "",
            "📖 **使用说明:**",
            "   1. python3 translate.py \"文本\" [源语言] [目标语言]",
            "   2. python3 translate.py --quick \"文本\" (自动检测→中文)",
            "   3. python3 translate.py --batch file.txt",
            "   4. python3 translate.py --send \"文本\" (发送至飞书)",
            "",
            f"🌍 **支持语言:**",
            "   中文(zh-CN)、英语(en)、日语(ja)、韩语(ko)",
            "   法语(fr)、德语(de)、西班牙语(es)",
            "",
            f"💡 **示例:**",
            "   python3 translate.py \"Hello world\" en zh-CN",
            "   python3 translate.py \"こんにちは\" ja zh-CN",
            "   python3 translate.py --quick I love AI",
            "",
            f"🔤 **快捷翻译:**",
            "   → 中文: python3 translate.py \"text\"",
            "   → 英文: python3 translate.py \"文本\" zh-CN en",
            "",
            "#翻译 #语言 #AI"
        ]
        
        return "\n".join(message)


def get_tenant_access_token(app_id, app_secret):
    url = "https://open.larksuite.com/open-apis/auth/v3/tenant_access_token/internal"
    resp = requests.post(url, json={"app_id": app_id, "app_secret": app_secret})
    result = resp.json()
    return result.get("tenant_access_token") if result.get("code") == 0 else None


def send_to_feishu(token, receiver_id, content):
    url = "https://open.larksuite.com/open-apis/im/v1/messages"
    params = {"receive_id_type": "open_id"}
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    data = {
        "receive_id": receiver_id,
        "msg_type": "text",
        "content": json.dumps({"text": content})
    }
    resp = requests.post(url, params=params, headers=headers, json=data)
    return resp.json().get("code") == 0


def main():
    import sys
    
    bot = TranslationBot()
    
    # 命令行参数
    if len(sys.argv) > 1:
        # 快速翻译
        if sys.argv[1] == "--quick" and len(sys.argv) > 2:
            text = " ".join(sys.argv[2:])
            result = bot.quick_translate(text)
            print(f"\n{bot.format_translation(result)}")
            return
        
        # 批量翻译
        elif sys.argv[1] == "--batch" and len(sys.argv) > 2:
            filename = sys.argv[2]
            if os.path.exists(filename):
                with open(filename, 'r', encoding='utf-8') as f:
                    texts = [line.strip() for line in f if line.strip()]
                
                results = bot.translate_list(texts)
                print(f"\n{bot.format_batch_translations(results)}")
            else:
                print(f"❌ 文件不存在: {filename}")
            return
        
        # 发送翻译到飞书
        elif sys.argv[1] == "--send" and len(sys.argv) > 2:
            text = " ".join(sys.argv[2:])
            result = bot.translate(text)
            
            content = f"🌐 **翻译结果**\n\n{bot.format_translation(result)}"
            
            app_config = load_openclaw_config()
            app_id = app_config.get("channels", {}).get("feishu", {}).get("appId")
            app_secret = load_secret()
            
            if app_id and app_secret:
                token = get_tenant_access_token(app_id, app_secret)
                if token:
                    if send_to_feishu(token, RECEIVER_ID, content):
                        print("\n✅ 已发送至飞书！")
                        return
            print("\n❌ 发送失败或未配置")
            return
        
        # 自定义翻译
        elif len(sys.argv) >= 3:
            text = sys.argv[1]
            source = sys.argv[2] if len(sys.argv) > 2 else "auto"
            target = sys.argv[3] if len(sys.argv) > 3 else "zh-CN"
            
            result = bot.translate(text, source, target)
            print(f"\n{bot.format_translation(result)}")
            return
    
    # 默认显示帮助
    print(f"\n{'='*50}")
    print(f"🌐 翻译机器人 - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"{'='*50}\n")
    print(bot.format_message())


if __name__ == "__main__":
    main()
