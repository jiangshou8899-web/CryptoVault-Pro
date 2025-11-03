#!/bin/bash

# 生成自签名SSL证书的脚本

# 创建SSL目录（如果不存在）
mkdir -p ssl

# 生成私钥
openssl genrsa -out ssl/key.pem 2048

# 生成证书签名请求
openssl req -new -key ssl/key.pem -out ssl/csr.pem -subj "/C=US/ST=State/L=City/O=Organization/CN=localhost"

# 生成自签名证书
openssl x509 -req -days 365 -in ssl/csr.pem -signkey ssl/key.pem -out ssl/cert.pem

# 清理临时文件
rm ssl/csr.pem

echo "SSL证书已生成完成！"
echo "证书文件: ssl/cert.pem"
echo "私钥文件: ssl/key.pem"