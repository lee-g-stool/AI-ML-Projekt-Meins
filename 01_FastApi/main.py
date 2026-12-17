# FastApi und Pydantic importieren
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .config import OPENROUTER_BASE_URL, get_openrouter_api_key

OPENROUTER_MODEL = "google/gemini-3.5-flash"

app = FastAPI()

#Eingabemodell für den Zeichenzähl-Endpoint.
class TextInput(BaseModel):
    text: str

#Antwortmodell mit der Anzahl der eingegebenen Zeichen.
class CharacterCountResponse(BaseModel):
    character_count: int


#Eingabemodell für die OpenRouter-Anfrage.
class PromptRequest(BaseModel):
    prompt: str


#Antwortmodell für die OpenRouter-Antwort.
class PromptResponse(BaseModel):
    model: str
    answer: str


# Endpoint 1 Get
@app.get("/")
def read_root():
    return {"message": "Hello, World!"}


# Endpoint 2 Post
@app.post("/count", response_model=CharacterCountResponse)
def count_characters(payload: TextInput) -> CharacterCountResponse:
    #Gibt die Anzahl der Zeichen im übergebenen Text zurück.
    return CharacterCountResponse(character_count=len(payload.text))


def _extract_answer(data: dict) -> str:
    """Extrahiert den Antworttext aus der OpenRouter Chat-Completions-Antwort."""
    choices = data.get("choices")
    if not isinstance(choices, list) or not choices:
        raise HTTPException(
            status_code=502,
            detail="Unerwartete Antwort von OpenRouter: 'choices' fehlt.",
        )
    content = choices[0].get("message", {}).get("content")
    if not isinstance(content, str):
        raise HTTPException(
            status_code=502,
            detail="Unerwartete Antwort von OpenRouter: Antworttext fehlt.",
        )
    return content


# Endpoint 3 Post
@app.post("/chat", response_model=PromptResponse)
async def ask_gemini(payload: PromptRequest) -> PromptResponse:
    """Sendet einen Prompt über OpenRouter an Google Gemini 3.5 Flash."""
    if not payload.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt darf nicht leer sein.")

    try:
        api_key = get_openrouter_api_key()
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    url = f"{OPENROUTER_BASE_URL.rstrip('/')}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    body = {
        "model": OPENROUTER_MODEL,
        "messages": [{"role": "user", "content": payload.prompt}],
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, headers=headers, json=body)
            response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=exc.response.status_code,
            detail=f"OpenRouter-Fehler: {exc.response.text}",
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Verbindung zu OpenRouter fehlgeschlagen: {exc}",
        ) from exc

    data = response.json()
    return PromptResponse(
        model=data.get("model", OPENROUTER_MODEL),
        answer=_extract_answer(data),
    )

