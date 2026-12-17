# FastApi und Pydantic importieren
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

#Eingabemodell für den Zeichenzähl-Endpoint.
class TextInput(BaseModel):
    text: str

#Antwortmodell mit der Anzahl der eingegebenen Zeichen.
class CharacterCountResponse(BaseModel):
    character_count: int


# Endpoint 1 Get
@app.get("/")
def read_root():
    return {"message": "Hello, World!"}


# Endpoint 2 Post
@app.post("/count", response_model=CharacterCountResponse)
def count_characters(payload: TextInput) -> CharacterCountResponse:
    #Gibt die Anzahl der Zeichen im übergebenen Text zurück.
    return CharacterCountResponse(character_count=len(payload.text))
