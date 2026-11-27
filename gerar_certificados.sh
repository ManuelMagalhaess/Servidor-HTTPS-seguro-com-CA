#!/bin/bash
# Gera tudo o que o trabalho precisa:
#   ca.key / ca.crt          -> nossa Autoridade Certificadora (CA)
#   server.key / server.crt  -> chave e certificado do servidor, assinado pela CA
#   outra.key                -> chave "errada", usada so no teste de falha
set -e
cd "$(dirname "$0")"

# 1. Cria a CA propria (certificado autoassinado, so pode assinar outros certificados)
openssl genrsa -out ca.key 4096
openssl req -x509 -new -key ca.key -sha256 -days 3650 -out ca.crt \
  -subj "/C=BR/O=UFF/CN=CA seg redes" \
  -addext "basicConstraints=critical,CA:TRUE" \
  -addext "keyUsage=critical,keyCertSign,cRLSign"

# 2. Cria a chave do servidor e o pedido de certificado (CSR)
openssl genrsa -out server.key 2048
openssl req -new -key server.key -out server.csr \
  -subj "/C=BR/O=UFF/CN=localhost"

# 3. A CA assina o pedido, gerando o certificado do servidor
cat > server.ext <<EXT
subjectAltName=DNS:localhost
basicConstraints=CA:FALSE
keyUsage=critical,digitalSignature,keyEncipherment
extendedKeyUsage=serverAuth
EXT
openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial \
  -out server.crt -days 365 -sha256 -extfile server.ext
rm -f server.ext server.csr

# 4. Chave que NAO combina com o certificado (para demonstrar a falha)
openssl genrsa -out outra.key 2048

# 5. Confere se o certificado do servidor foi assinado pela CA
openssl verify -CAfile ca.crt server.crt
echo "Pronto! Certificados e chaves gerados."
