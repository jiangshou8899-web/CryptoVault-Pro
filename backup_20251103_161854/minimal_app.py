#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CryptoVault Pro - 最小可运行版本
用于快速测试和演示核心API功能
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
import json
import os

# 创建FastAPI应用实例
app = FastAPI(
    title="CryptoVault Pro",
    description="加密货币钱包和交易监控系统 - 最小可运行版本",
    version="1.0.0"
)

# 模拟数据模型
class WalletCreate(BaseModel):
    name: str
    currency: str

class Transaction(BaseModel):
    tx_id: str
    amount: float
    currency: str
    status: str

# 模拟数据存储
wallets = {}
transactions = {}

# API路由
@app.get("/")
async def root():
    """根路径欢迎信息"""
    return {
        "message": "欢迎使用 CryptoVault Pro",
        "version": "1.0.0",
        "description": "加密货币钱包和交易监控系统 - 最小可运行版本"
    }

@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {"status": "healthy", "service": "CryptoVault Pro"}

@app.post("/wallets")
async def create_wallet(wallet: WalletCreate):
    """创建新钱包"""
    wallet_id = len(wallets) + 1
    wallets[wallet_id] = {
        "id": wallet_id,
        "name": wallet.name,
        "currency": wallet.currency,
        "balance": 0.0
    }
    return wallets[wallet_id]

@app.get("/wallets")
async def list_wallets():
    """列出所有钱包"""
    return list(wallets.values())

@app.get("/wallets/{wallet_id}")
async def get_wallet(wallet_id: int):
    """获取特定钱包信息"""
    if wallet_id not in wallets:
        raise HTTPException(status_code=404, detail="钱包未找到")
    return wallets[wallet_id]

@app.post("/transactions")
async def create_transaction(transaction: Transaction):
    """创建新交易"""
    transactions[transaction.tx_id] = transaction.dict()
    return transaction

@app.get("/transactions")
async def list_transactions():
    """列出所有交易"""
    return list(transactions.values())

@app.get("/transactions/{tx_id}")
async def get_transaction(tx_id: str):
    """获取特定交易信息"""
    if tx_id not in transactions:
        raise HTTPException(status_code=404, detail="交易未找到")
    return transactions[tx_id]

# 主程序入口
if __name__ == "__main__":
    # 获取端口（默认8000）
    port = int(os.environ.get("PORT", 8000))
    # 运行应用，监听所有接口
    uvicorn.run(app, host="0.0.0.0", port=port)