
from google import genai
from google.genai import types

AI_PROVIDER = "gemini"
MODEL_NAME = "gemini-3.5-flash-lite"

SYSTEM_PROMPT = (
    "You are a careful data assistant inside a small app. You are given a summary "
    "of the app's dataset. Answer using only that summary. If the summary does not "
    "contain the answer, say so instead of guessing. Keep answers short."
)


def build_data_summary(df, sample_rows=5):
    """Turn a DataFrame into a short piece of text the AI can read."""
    lines = [f"The dataset has {len(df)} rows and these columns: {', '.join(df.columns)}."]

    numbers = df.select_dtypes("number").drop(columns=["row_id"], errors="ignore")
    if not numbers.empty:
        lines.append("Numeric columns (count, mean, min, max):")
        lines.append(numbers.describe().loc[["count", "mean", "min", "max"]].round(2).to_string())

    for column in df.select_dtypes(exclude="number").columns:
        if 1 < df[column].nunique() <= 20:
            counts = df[column].value_counts().head(10)
            lines.append(f"Rows per {column}: " + ", ".join(f"{k}: {v}" for k, v in counts.items()))

    lines.append(f"First {sample_rows} rows:")
    lines.append(df.head(sample_rows).to_string(index=False))
    return "\n".join(lines)


def ask_ai(question, df, api_key=None, history=None, client=None):
    """Ask one question about the data. Returns the answer as text."""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": build_data_summary(df)},
    ]
    messages += history or []
    messages.append({"role": "user", "content": question})

    # Keeps offline pytest FakeClient tests working without changes
    if client is not None:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            temperature=0.2,
        )
        return response.choices[0].message.content

    if not api_key:
        return "No API key found. See the Ask AI page for how to add one."

    # Convert chat history into Google GenAI Content format
    contents = []
    for msg in (history or []):
        role = "model" if msg["role"] == "assistant" else "user"
        contents.append(types.Content(role=role, parts=[types.Part.from_text(text=msg["content"])]))
    contents.append(types.Content(role="user", parts=[types.Part.from_text(text=question)]))

    try:
        gemini_client = genai.Client(api_key=api_key)
        response = gemini_client.models.generate_content(
            model=MODEL_NAME,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=f"{SYSTEM_PROMPT}\n\n{build_data_summary(df)}",
                temperature=0.2,
            ),
        )
        return response.text
    except Exception as error:
        return f"The AI service returned an error: {error}"