import os
import socket
import ssl

PASTA = os.path.dirname(os.path.abspath(__file__))

# O cliente so confia na nossa CA (ca.crt)
contexto = ssl.create_default_context(cafile=os.path.join(PASTA, "ca.crt"))


def pedir(caminho):
    """Abre uma conexao segura, pede a pagina e mostra a resposta."""
    try:
        sock = socket.create_connection(("localhost", 8443))
        tls = contexto.wrap_socket(sock, server_hostname="localhost")
        print("Conexao segura! Versao TLS:", tls.version())

        pedido = f"GET {caminho} HTTP/1.1\r\nHost: localhost\r\n\r\n"
        tls.sendall(pedido.encode())
        print(tls.recv(4096).decode())
        tls.close()
    except ssl.SSLError as erro:
        print("Certificado rejeitado:", erro)
    except OSError as erro:
        print("Nao foi possivel conectar:", erro)


print("Cliente HTTPS seguro")
while True:
    caminho = input("Pagina (/, /sobre, /contato) ou 'sair': ").strip()
    if caminho == "sair":
        break
    if not caminho.startswith("/"):
        caminho = "/" + caminho
    pedir(caminho)
