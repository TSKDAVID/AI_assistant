import os
from groq import Groq

# Cloud agents and local runs supply the key as an environment variable.
api_key = os.environ.get("GROQ_API_KEY")
client = Groq(api_key=api_key) if api_key else None

# Chat history (in-memory)
history = [
    {"role": "system", "content": "You are a helpful assistant."}
]

def chat_with_ai(user_input, update_callback):
    if client is None:
        update_callback("GROQ_API_KEY is not set.")
        update_callback("", is_final_chunk=True)
        return ""

    history.append({"role": "user", "content": user_input})

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",  # Replace with your desired model
            messages=history,
            temperature=0.5,
            max_completion_tokens=32768,
            stream=True,
        )
    except Exception as exc:
        history.pop()
        update_callback(f"Request failed: {exc}")
        update_callback("", is_final_chunk=True)
        return ""

    full_response = ""
    for chunk in response:  # Iterate directly over the generator
        if chunk.choices[0].delta.content:  # Check if content exists
            content = chunk.choices[0].delta.content
            full_response += content
            update_callback(content)

    history.append({"role": "assistant", "content": full_response})
    update_callback("", is_final_chunk=True)  # Signal end of AI message
    return full_response