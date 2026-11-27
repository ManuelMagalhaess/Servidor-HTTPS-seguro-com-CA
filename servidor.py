import os
import socket
import ssl
import sys
from datetime import datetime

# Todos os arquivos (certificados, log) ficam na pasta deste script
PASTA = os.path.dirname(os.path.abspath(__file__))

# Uso: python3 servidor.py [arquivo_da_chave]
# Sem argumento usa server.key. Para o teste de falha: python3 servidor.py outra.key
chave = sys.argv[1] if len(sys.argv) > 1 else "server.key"

# 1. TLS: carrega o certificado e a chave do servidor
contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
try:
    contexto.load_cert_chain(os.path.join(PASTA, "server.crt"), os.path.join(PASTA, chave))
except (ssl.SSLError, OSError) as erro:
    print("Nao foi possivel carregar certificado/chave:", erro)
    sys.exit(1)

PAGINAS = {
    "/": "Bem-vindo ao servidor HTTPS seguro!",
    "/sobre": "Este servidor foi feito com socket e ssl em Python.",
    "/contato": "Contato: aluno de Seguranca de Redes.",
}


def registrar(ip, evento):
    """Escreve uma linha no log: data, hora, IP e o que aconteceu."""
    momento = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(os.path.join(PASTA, "access.log"), "a") as arquivo:
        arquivo.write(f"{momento} {ip} {evento}\n")


# 2. Socket comum
servidor = socket.socket()
servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
servidor.bind(("127.0.0.1", 8443))
servidor.listen()
print("Servidor rodando em https://localhost:8443")

while True:
    conexao, endereco = servidor.accept()
    ip = endereco[0]
    try:
        # 3. Coloca TLS por cima do socket (handshake)
        tls = contexto.wrap_socket(conexao, server_side=True)

        # 4. Le o pedido, por exemplo: GET /admin HTTP/1.1
        pedido = tls.recv(4096).decode(errors="ignore")
        partes = pedido.split("\r\n")[0].split()
        caminho = partes[1] if len(partes) > 1 else "/"

        if caminho in PAGINAS:
            status = "200 OK"
            corpo = PAGINAS[caminho]
        else:
            status = "404 Not Found"
            corpo = "Pagina nao encontrada."
        corpo = corpo.encode()
        cabecalho = (
            f"HTTP/1.1 {status}\r\n"
            "Content-Type: text/plain; charset=utf-8\r\n"
            f"Content-Length: {len(corpo)}\r\n"
            "Connection: close\r\n\r\n"
        )
        tls.sendall(cabecalho.encode() + corpo)
        tls.close()

        # 5. Anota no log
        registrar(ip, f"{caminho} {status[:3]}")

    except (ssl.SSLError, OSError) as erro:
        print("Falha na conexao:", erro)
        registrar(ip, "FALHA_TLS")
        conexao.close()
