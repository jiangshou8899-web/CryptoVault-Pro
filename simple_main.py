from fastapi import FastAPI
import uvicorn

app = FastAPI(
    title="CryptoVault Pro",
    description="加密货币钱包和交易监控系统",
    version="1.0.0"
)

@app.get("/")
async def root():
    return {"message": "欢迎使用 CryptoVault Pro"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)