import os
from collections import Counter

LIMITE = 3  # a partir de quantos eventos do mesmo IP geramos alerta

PASTA = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_LOG = os.path.join(PASTA, "access.log")

erros_404 = Counter()
falhas_tls = Counter()

# 1. Le o log linha por linha. Formato: DATA HORA IP EVENTO  (ex.: 2026-11-27 10:00:00 127.0.0.1 /sobre 200)
try:
    with open(ARQUIVO_LOG) as arquivo:
        for linha in arquivo:
            partes = linha.split()
            if len(partes) < 4:
                continue

            ip = partes[2]

            # 2. Classifica cada linha
            if partes[3] == "FALHA_TLS":
                falhas_tls[ip] += 1
            elif partes[-1] == "404":
                erros_404[ip] += 1
except FileNotFoundError:
    print("access.log nao encontrado. Rode o servidor e faca alguns acessos antes.")
    raise SystemExit(1)

# 3. Regras: se um IP passou do limite, alerta
alertas = 0

for ip, qtd in erros_404.items():
    if qtd >= LIMITE:
        print(f"[ALERTA] {ip} gerou {qtd} erros 404 (possivel varredura de paginas)")
        alertas += 1

for ip, qtd in falhas_tls.items():
    if qtd >= LIMITE:
        print(f"[ALERTA] {ip} teve {qtd} falhas de TLS (possivel tentativa de ataque)")
        alertas += 1

if alertas == 0:
    print("Nenhuma atividade suspeita encontrada.")
