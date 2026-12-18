
import os
import json
import urllib.request
import urllib.error

os.environ["GRADIO_ANALYTICS_ENABLED"] = "False"

import gradio as gr

API = "http://127.0.0.1:1234/v1"

def get_models():
    with urllib.request.urlopen(
        API + "/models", timeout=10
    ) as response:
        data = json.load(response)
        return [m["id"] for m in data["data"]]

def reading_ai(model, book, task, content):

    if not model or not content.strip():
        return "모델을 선택하고 질문을 입력해 주세요."

    prompt = f"""
책 제목: {book}
요청 작업: {task}
읽은 내용 또는 질문: {content}

한국어로 쉽게 설명해 주세요.
확실하지 않은 내용은 솔직하게 알려 주세요.
"""

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "당신은 친절한 독서 선생님입니다."
            },
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.5,
        "max_tokens": 2048,
        "stream": False
    }

    request = urllib.request.Request(
        API + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    try:
        with urllib.request.urlopen(
            request, timeout=300
        ) as response:
            result = json.load(response)
            answer = result["choices"][0]["message"]["content"]
            return answer or "답변이 비어 있습니다. 다시 질문해 주세요."

    except urllib.error.HTTPError as e:
        return f"API 오류: {e.code}. 모델 및 서버 설정을 확인하세요."
    except Exception as e:
        return f"연결 오류: {e}. LM Studio를 확인하세요."

try:
    models = get_models()
except Exception:
    models = []

demo = gr.Interface(
    fn=reading_ai,
    inputs=[
        gr.Dropdown(
            choices=models,
            value=models[0] if models else None,
            label="AI 모델 선택",
            allow_custom_value=True
        ),
        gr.Textbox(label="책 제목", value="사피엔스"),
        gr.Radio(
            choices=[
                "어려운 내용 설명",
                "핵심 내용 요약",
                "독서 감상평 분석",
                "토론 질문 만들기"
            ],
            value="어려운 내용 설명",
            label="AI 기능 선택"
        ),
        gr.Textbox(
            lines=6,
            label="읽은 내용 또는 궁금한 점"
        )
    ],
    outputs=gr.Textbox(lines=12, label="AI 선생님의 답변"),
    title="나만의 AI 독서 선생님",
    description="LM Studio를 활용하는 개인용 독서 AI",
    submit_btn="AI에게 질문하기",
    clear_btn="초기화"
)

demo.launch(
    server_name="127.0.0.1",
    server_port=7860,
    share=False,
    inbrowser=True
)
