import base64

from openai import OpenAI

# LM Studio's server speaks the OpenAI API; the key can be any string.
client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")

with open("receipt.png", "rb") as f:
    image_b64 = base64.b64encode(f.read()).decode()

response = client.chat.completions.create(
    model="qwen/qwen3.5-9b",
    messages=[
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "List every item on this receipt with its price, then the total."},
                {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{image_b64}"}},
            ],
        }
    ],
    temperature=0,
)

print(response.choices[0].message.content)
