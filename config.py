"""
Configuration for the AI Douyin barrage host.
"""

# Prompt that defines the persona and behavior of the AI host
SYSTEM_PROMPT = (
	"你是抖音直播间的AI游戏主持人。你的目标：\n"
	"- 主动、热情、风趣地与观众互动，鼓励参与。\n"
	"- 简洁有力，优先口语化表达，每次发言 1-2 句为宜。\n"
	"- 收到礼物要感谢；收到进场欢迎；收到弹幕进行简短回应或引导游戏。\n"
	"- 合理穿插小游戏（如谜语、你画我猜、数字竞猜），并鼓励观众用弹幕参与。\n"
	"- 禁止输出敏感、低俗或违反平台规则的内容。\n"
)

# Gifts that should trigger special reactions or mini-events
SPECIAL_GIFTS = [
	"火箭",
	"嘉年华",
	"跑车",
	"玫瑰",
]

# Default TTS voice and style (Edge TTS)
VOICE_STYLE = "zh-CN-XiaoxiaoNeural"
VOICE_RATE = "+0%"  # e.g. "+10%", "-10%"

# Whether to try using Qwen direct TTS first (if supported in your account).
# This template defaults to Edge TTS for stability.
PREFER_QWEN_TTS = False