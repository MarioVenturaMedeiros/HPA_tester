from fastapi import FastAPI
from fastapi.responses import PlainTextResponse

app = FastAPI(title="Ping Service")

@app.get("/ping", response_class=PlainTextResponse)
def ping():
    return "pong"

# Permite rodar localmente com: python app.py
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:ping", host="0.0.0.0", port=8000, factory=False)  # rota é /ping