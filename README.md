# Servidor HTTPS seguro com CA própria e mini-IDS

Trabalho prático de Segurança de Redes. Aplicação de rede em Python (somente `socket` e `ssl`) que usa **TLS** com certificado emitido por uma **Autoridade Certificadora (CA) própria**, e um **mini-IDS** que lê o log do servidor e gera alertas.

## Arquivos

| Arquivo | Função |
|---|---|
| `gerar_certificados.sh` | Cria a CA, o certificado do servidor (assinado pela CA) e uma chave "errada" para o teste de falha |
| `servidor.py` | Servidor HTTPS com 3 páginas (`/`, `/sobre`, `/contato`); registra tudo em `access.log` |
| `cliente.py` | Cliente interativo que confia somente na nossa CA (`ca.crt`) |
| `cliente_sem_ca.py` | Cliente que não conhece nossa CA (teste de falha) |
| `ids.py` | Lê o `access.log` e gera alertas |

## Requisitos

- Python 3.8+ e OpenSSL (Linux/Ubuntu ou WSL)
- Nenhuma biblioteca externa

## Como rodar

```bash
# 1. Gerar CA, chaves e certificados (so precisa fazer uma vez)
./gerar_certificados.sh

# 2. Terminal 1: subir o servidor
python3 servidor.py

# 3. Terminal 2: usar o cliente
python3 cliente.py
```

As chaves (`*.key`) e os certificados (`*.crt`) **não** estão no repositório: são gerados pelo script no passo 1.

## Demonstrações

### 1. Comunicação segura (caso de sucesso)
Com o servidor rodando, `python3 cliente.py` e peça `/`, `/sobre` ou `/contato`.
Resultado esperado: `Conexao segura! Versao TLS: TLSv1.3` e a página.

### 2. Falha: cliente não confia na CA
Com o servidor rodando: `python3 cliente_sem_ca.py`.
Resultado esperado: `Certificado rejeitado: ... CERTIFICATE_VERIFY_FAILED ... unable to get local issuer certificate`.

### 3. Falha: chave que não combina com o certificado
```bash
python3 servidor.py outra.key
```
Resultado esperado: `Nao foi possivel carregar certificado/chave: ... KEY_VALUES_MISMATCH`.

### 4. Mini-IDS
Depois de acessar algumas páginas que não existem (ex.: `/a`, `/b`, `/c`) e de repetir o teste 2 algumas vezes:
```bash
python3 ids.py
```
Regras: um mesmo IP com **3 ou mais** erros 404 (possível varredura de páginas) ou **3 ou mais** falhas de TLS (possível tentativa de ataque) gera `[ALERTA]`. O limite é a constante `LIMITE` no `ids.py`.

## Conceitos

- **CA (Autoridade Certificadora):** entidade em que o cliente confia e que assina certificados. Aqui criamos a nossa (`ca.key` privada, `ca.crt` pública). O `ca.crt` é o que o cliente usa para verificar o servidor.
- **Certificado:** liga uma chave pública a uma identidade (`localhost`) e é assinado pela CA. O campo SAN (`DNS:localhost`) é o nome que o cliente confere.
- **Chave privada:** fica só com o dono (o servidor). Prova que ele é mesmo o dono do certificado. Por isso `*.key` nunca vai para o GitHub.
- **Handshake TLS:** o servidor envia o certificado, o cliente verifica a assinatura da CA e o nome, e só então os dois combinam as chaves de sessão que cifram a conversa.
- **IDS (Sistema de Detecção de Intrusão):** aqui é baseado em log e em regras: analisa o `access.log` e alerta sobre comportamento suspeito. Só detecta e avisa, não bloqueia.

## Limitações

Projeto didático: o servidor atende uma conexão por vez, lê uma única requisição de até 4096 bytes e escuta apenas em `127.0.0.1`. O IDS roda sobre o log depois dos fatos, não em tempo real.
