from fastapi import FastAPI

app = FastAPI(title="SalesPilot AI")


@app.get("/health/live")
def live() -> dict[str, str]:
    return {"status": "ok"}
