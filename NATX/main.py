#made by: https://github.com/curious0w
#esse codigo  apenas para fins educacionais, nao me responsabilizo por qualquer dano causado por ele
#esse codigo apenas para iniciar oque o user final quer.

from client.natx_client import main1
import sys
import os
import subprocess

def natx_server():
    """Inicia o servidor NATX em Go"""
    server_path = os.path.join(os.path.dirname(__file__), "server", "natx_server.go")
    try:
        subprocess.run(["go", "run", server_path], check=True)
    except FileNotFoundError:
        print("❌ Go não está instalado ou não está no PATH")
        return False
    except KeyboardInterrupt:
        print("\n⛔ Servidor interrompido")
        return True
    except Exception as e:
        print(f"❌ Erro ao iniciar servidor: {e}")
        return False

def main():
    print("NATX - Network Address Translation eXploit")
    print("1. Iniciar o servidor")
    print("2. Iniciar o cliente")
    choice = input("Escolha uma opção: ")
    
    
    if choice == '1':
        ver= int(input("você tem o golang instalado? (1 para sim, 0 para não): "))
        if ver == 1:      
            natx_server()
        
        else:
            inst=int((input("Você precisa ter o golang instalado para iniciar o servidor. Deseja instalar? (1 para sim, 0 para não): ")))
            if inst == 1:
                print("Instalando golang...")
                # Comando para instalar o golang (pode variar dependendo do sistema operacional)
                if sys.platform.startswith('linux'):
                    os.system('sudo apt-get install golang -y')
                elif sys.platform.startswith('darwin'):
                    os.system('brew install go')
                elif sys.platform.startswith('win'):
                    print("Por favor, instale o golang manualmente a partir do site oficial: https://golang.org/dl/")
                else:
                    print("Sistema operacional não suportado para instalação automática. Por favor, instale o golang manualmente.")
    
    elif choice == '2':
        main1()
    
    else:
        print("Opção inválida. Encerrando.")
    
main()