from fastapi.openapi.utils import get_openapi
from fastapi import FastAPI
import json

def custom_openapi(app: FastAPI):
    """自定义OpenAPI文档"""
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title="CryptoVault Pro 企业管理系统",
        version="1.0.0",
        description="企业级加密资产管理平台API文档",
        routes=app.routes,
    )
    
    # 添加安全方案
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "使用JWT Token进行认证"
        }
    }
    
    # 添加服务器信息
    openapi_schema["servers"] = [
        {
            "url": "http://localhost:8000",
            "description": "开发服务器"
        },
        {
            "url": "https://api.cryptovault.pro",
            "description": "生产服务器"
        }
    ]
    
    # 添加联系信息
    openapi_schema["info"]["contact"] = {
        "name": "API支持",
        "email": "support@cryptovault.pro",
        "url": "https://cryptovault.pro/support"
    }
    
    # 添加许可证信息
    openapi_schema["info"]["license"] = {
        "name": "MIT License",
        "url": "https://github.com/cryptovault-pro/enterprise/blob/main/LICENSE"
    }
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema

def generate_api_documentation_markdown(app: FastAPI) -> str:
    """生成API文档的Markdown格式"""
    openapi_schema = custom_openapi(app)
    
    markdown = f"# {openapi_schema['info']['title']}\n\n"
    markdown += f"版本: {openapi_schema['info']['version']}\n\n"
    markdown += f"描述: {openapi_schema['info']['description']}\n\n"
    
    markdown += "## 认证\n\n"
    markdown += "大部分API端点需要使用JWT Token进行认证。在请求头中添加：\n\n"
    markdown += "```\n"
    markdown += "Authorization: Bearer <your_token>\n"
    markdown += "```\n\n"
    
    markdown += "## API端点\n\n"
    
    paths = openapi_schema.get("paths", {})
    for path, path_item in paths.items():
        markdown += f"### {path}\n\n"
        
        for method, operation in path_item.items():
            markdown += f"#### {method.upper()}\n\n"
            markdown += f"**描述**: {operation.get('summary', '无描述')}\n\n"
            
            if "parameters" in operation:
                markdown += "**参数**:\n\n"
                for param in operation["parameters"]:
                    markdown += f"- {param['name']} ({param['in']}): {param.get('description', '无描述')}\n"
                markdown += "\n"
            
            if "requestBody" in operation:
                markdown += "**请求体**:\n\n"
                content = operation["requestBody"].get("content", {})
                for content_type, schema_info in content.items():
                    markdown += f"Content-Type: {content_type}\n"
                    if "schema" in schema_info:
                        markdown += f"```json\n{json.dumps(schema_info['schema'], indent=2)}\n```\n\n"
            
            if "responses" in operation:
                markdown += "**响应**:\n\n"
                for status_code, response in operation["responses"].items():
                    markdown += f"- {status_code}: {response.get('description', '无描述')}\n"
                markdown += "\n"
    
    return markdown