from fastapi import FastAPI

app = FastAPI(title="Ping Service")


@app.get("/ping")
def ping() -> dict[str, str]:
    return {"status": "ok"}
