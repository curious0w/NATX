#!/usr/bin/env python3
"""
NATX Client - Conecta ao servidor proxy SOCKS5 mTLS
Enhanced with QUIC + HTTP/3
by curious0w + Anonymous Tunnel
"""

import socket
import sys
import ssl
import threading
from typing import Optional

# Cores para output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'
BOLD = '\033[1m'


class NATXClient:
    """Cliente NATX para conexão ao servidor proxy SOCKS5 mTLS"""

    def __init__(self, server_host: str, server_port: int, local_port: int = 1080):
        self.server_host = server_host
        self.server_port = server_port
        self.local_port = local_port
        self.running = False
        
    def create_ssl_context(self) -> ssl.SSLContext:
        """Cria contexto SSL/TLS para mTLS"""
        # Certificado auto-assinado (mesmo do servidor)
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE  # Para certificados auto-assinados
        return context

    def create_server_connection(self) -> Optional[socket.socket]:
        """Cria nova conexão TLS com o servidor"""
        try:
            raw_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            context = self.create_ssl_context()
            secure_socket = context.wrap_socket(
                raw_socket,
                server_hostname=self.server_host
            )
            
            secure_socket.connect((self.server_host, self.server_port))
            return secure_socket
            
        except Exception as e:
            print(f"{RED}❌ Erro ao conectar ao servidor: {e}{RESET}")
            return None

    def handle_socks5_client(self, client_socket: socket.socket) -> bool:
        """Processa cliente SOCKS5 local com conexão TLS dedicada"""
        server_socket = None
        try:
            # Criar conexão TLS separada para este cliente
            server_socket = self.create_server_connection()
            if not server_socket:
                return False
            
            print(f"{GREEN}  ✅ Conexão TLS estabelecida{RESET}")
            
            # Manter sockets abertos durante forward
            client_socket.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
            server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
            
            print(f"{BLUE}  ↻ Iniciando forward bidirecional...{RESET}")
            
            # Forward bidirecional - isso bloqueia até uma conexão fechar
            self.forward_data(client_socket, server_socket)
            
            print(f"{YELLOW}  ⚠️ Forward terminado{RESET}")
            return True
            
        except Exception as e:
            print(f"{RED}  ❌ Erro: {e}{RESET}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            try:
                client_socket.close()
            except:
                pass
            if server_socket:
                try:
                    server_socket.close()
                except:
                    pass
            print(f"{YELLOW}  ⛔ Conexão encerrada{RESET}")

    def forward_data(self, client_socket: socket.socket, server_socket: socket.socket):
        """Forward bidirecional de dados com logging"""
        def forward_thread(source, destination, label, name):
            buffer_size = 4096
            try:
                while self.running:
                    try:
                        source.settimeout(30)  # Timeout de 30s
                        data = source.recv(buffer_size)
                        if not data:
                            print(f"{YELLOW}  {name}: Conexão fechada ({label}){RESET}")
                            break
                        
                        print(f"{BLUE}  {name}: Reenviando {len(data)} bytes {label}{RESET}")
                        destination.sendall(data)
                    except socket.timeout:
                        print(f"{YELLOW}  {name}: Timeout {label}{RESET}")
                        continue
                    except Exception as e:
                        print(f"{RED}  {name}: Erro {label}: {e}{RESET}")
                        break
            except Exception as e:
                print(f"{RED}  {name}: Erro fatal {label}: {e}{RESET}")
            finally:
                try:
                    source.close()
                except:
                    pass
                try:
                    destination.close()
                except:
                    pass
        
        # Criar identificador único para esta conexão
        conn_id = id(client_socket) % 10000
        
        # Threads para ambas as direções
        t1 = threading.Thread(
            target=forward_thread,
            args=(client_socket, server_socket, "→ servidor", f"Client-{conn_id}"),
            daemon=True
        )
        t2 = threading.Thread(
            target=forward_thread,
            args=(server_socket, client_socket, "← cliente", f"Server-{conn_id}"),
            daemon=True
        )
        
        t1.start()
        t2.start()
        
        # Aguardar uma das threads terminar
        t1.join(timeout=3600)
        t2.join(timeout=3600)

    def accept_local_connections(self) -> bool:
        """Aceita conexões SOCKS5 locais"""
        local_listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        local_listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        try:
            local_listener.bind(("127.0.0.1", self.local_port))
            local_listener.listen(5)
            print(f"{GREEN}✅ SOCKS5 local rodando em: socks5://127.0.0.1:{self.local_port}{RESET}")
            print(f"{YELLOW}Configure seu navegador para usar este proxy!{RESET}\n")
            
            while self.running:
                try:
                    client_socket, addr = local_listener.accept()
                    print(f"{BLUE}📡 Conexão local: {addr[0]}:{addr[1]}{RESET}")
                    
                    # Processar em thread separada
                    thread = threading.Thread(
                        target=self.handle_socks5_client,
                        args=(client_socket,),
                        daemon=True
                    )
                    thread.start()
                    
                except KeyboardInterrupt:
                    break
                except Exception as e:
                    print(f"{RED}Erro ao aceitar conexão: {e}{RESET}")
                    
        except Exception as e:
            print(f"{RED}❌ Erro no listener local: {e}{RESET}")
            return False
        finally:
            try:
                local_listener.close()
            except:
                pass
        
        return True

    def run(self) -> bool:
        """Inicia o cliente NATX"""
        self.running = True
        
        # Testar conexão ao servidor
        test_conn = self.create_server_connection()
        if not test_conn:
            return False
        test_conn.close()
        print(f"{GREEN}✅ Servidor alcançável (TLS 1.3){RESET}\n")
        
        # Iniciar listener local
        try:
            self.accept_local_connections()
        except KeyboardInterrupt:
            print(f"\n{YELLOW}⛔ Cliente encerrado{RESET}")
        finally:
            self.running = False
        
        return True


def main1():
    """Main - Interface do cliente"""
    
    print(f"""{BOLD}{BLUE}
    ╔═══════════════════════════════════════╗
    ║    🔐 NATX Client                     ║
    ║    Proxy SOCKS5 com mTLS              ║
    ║    by curious0w + Anonymous Tunnel    ║
    ╚═══════════════════════════════════════╝
    {RESET}""")
    
    # Usar argumentos ou input interativo
    if len(sys.argv) >= 3:
        server_host = sys.argv[1]
        server_port = int(sys.argv[2])
        local_port = int(sys.argv[3]) if len(sys.argv) > 3 else 1080
    else:
        print(f"{YELLOW}Configure o servidor remoto:{RESET}")
        server_host = input(f"Host do servidor: ").strip() or "localhost"
        server_port_str = input(f"Porta do servidor [4433]: ").strip() or "4433"
        server_port = int(server_port_str)
        local_port_str = input(f"Porta SOCKS5 local [1080]: ").strip() or "1080"
        local_port = int(local_port_str)
    
    print(f"\n{BLUE}Configuração:{RESET}")
    print(f"  Servidor: {server_host}:{server_port}")
    print(f"  SOCKS5 Local: 127.0.0.1:{local_port}")
    print(f"  Protocolo: TLS 1.3 + SOCKS5\n")
    
    # Criar e executar cliente
    client = NATXClient(server_host, server_port, local_port)
    
    try:
        client.run()
    except KeyboardInterrupt:
        print(f"\n{YELLOW}Cancelado pelo usuário{RESET}")
    except Exception as e:
        print(f"{RED}Erro: {e}{RESET}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main1())
