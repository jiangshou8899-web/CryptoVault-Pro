
from typing import List, Dict, Optional, Any, Union
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class ChainType(str, Enum):
    ETHEREUM = "ethereum"
    BSC = "bsc"
    POLYGON = "polygon"
    ARBITRUM = "arbitrum"
    AVALANCHE = "avalanche"
    SOLANA = "solana"
    FANTOM = "fantom"
    AURORA = "aurora"
    HARMONY = "harmony"
    CRONOS = "cronos"

class DexType(str, Enum):
    UNISWAP_V2 = "uniswap_v2"
    UNISWAP_V3 = "uniswap_v3"
    SUSHISWAP = "sushiswap"
    PANCAKESWAP = "pancakeswap"
    QUICKSWAP = "quickswap"
    SPIRITSWAP = "spiritswap"
    TRADERJOE = "traderjoe"
    RAYDIUM = "raydium"
    SERUM = "serum"
    ORCA = "orca"

class SwapType(str, Enum):
    EXACT_INPUT = "exact_input"
    EXACT_OUTPUT = "exact_output"

class TokenInfo(BaseModel):
    address: str
    symbol: str
    name: str
    decimals: int
    logo_uri: Optional[str] = None

class DexInfo(BaseModel):
    name: str
    type: DexType
    chain: ChainType
    router_address: str
    factory_address: Optional[str] = None
    init_code_hash: Optional[str] = None
    fee: Optional[float] = None
    logo_uri: Optional[str] = None
    website: Optional[str] = None

class LiquidityPool(BaseModel):
    address: str
    token_a: TokenInfo
    token_b: TokenInfo
    reserve_a: str
    reserve_b: str
    dex: DexInfo
    apr: Optional[float] = None
    fee: Optional[float] = None
    tvl: Optional[str] = None
    volume_24h: Optional[str] = None

class SwapRequest(BaseModel):
    chain: ChainType
    token_in: str
    token_out: str
    amount_in: str
    amount_out_min: Optional[str] = None
    recipient: str
    slippage: float = Field(default=1.0, ge=0, le=50)
    deadline: Optional[int] = None
    dexes: Optional[List[DexType]] = None
    swap_type: SwapType = SwapType.EXACT_INPUT

class Route(BaseModel):
    dexes: List[DexInfo]
    path: List[str]  # Token addresses
    amounts: List[str]  # Token amounts at each step
    gas_estimate: Optional[str] = None
    price_impact: Optional[float] = None
    output_amount: str

class SwapResponse(BaseModel):
    input_token: TokenInfo
    output_token: TokenInfo
    input_amount: str
    output_amount: str
    price: str
    price_impact: float
    routes: List[Route]
    best_route: Route
    gas_estimate: Optional[str] = None
    execution_time: Optional[float] = None

class SlippageCalculation(BaseModel):
    input_amount: str
    expected_output: str
    minimum_output: str
    slippage_percentage: float
    acceptable_slippage: float
    is_within_tolerance: bool

class GasEstimate(BaseModel):
    gas_limit: str
    gas_price: str
    max_fee_per_gas: Optional[str] = None
    max_priority_fee_per_gas: Optional[str] = None
    total_cost: str
    total_cost_usd: Optional[str] = None
    estimated_time: Optional[int] = None  # in seconds

class CrossChainSwapRequest(BaseModel):
    chain_from: ChainType
    chain_to: ChainType
    token_in: str
    token_out: str
    amount_in: str
    recipient: str
    slippage: float = Field(default=1.0, ge=0, le=50)
    bridge_provider: Optional[str] = None

class CrossChainSwapResponse(BaseModel):
    input_token: TokenInfo
    output_token: TokenInfo
    input_amount: str
    output_amount: str
    bridge_fee: str
    estimated_time: int  # in minutes
    bridge_provider: str
    steps: List[Dict[str, Any]]
    status: str

class SwapTransaction(BaseModel):
    hash: str
    status: str
    chain: ChainType
    dex: DexInfo
    token_in: TokenInfo
    token_out: TokenInfo
    amount_in: str
    amount_out: str
    gas_used: Optional[str] = None
    gas_price: Optional[str] = None
    timestamp: datetime
    block_number: Optional[int] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
