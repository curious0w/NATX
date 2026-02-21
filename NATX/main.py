#feito por: https://github.com/curious0w
import subprocess

def tunel():
    ADDR = input("Digite o endereço do tunel tcp: ")
    PORT = int(input("Digite a porta do tunel tcp: "))
    print(f"Criando configurações para o túnel mTLS com {ADDR}:{PORT}...")
    
    path = "client/client.py"
    
    path_output = "client_output.py"
    
    with open(path, "r", encoding="utf-8") as file:
        content = file.read()
    
    content = content.replace("{ADDR}", ADDR).replace("{PORT}", str(PORT))

    with open(path_output, "w", encoding="utf-8") as file:
        file.write(content)
    
    print(f"Configurações salvas em {path_output}!")

    opt= input("Deseja iniciar o túnel agora? (1 para sim, 2 para não): ")
    
    if opt.lower() == '1':
        print("Iniciando o túnel mTLS...")
        subprocess.run(["python", path_output])
    
    else:
        print("Túnel configurado, mas não iniciado.")
        

def menu():
    print("1. Iniciar túnel mTLS")
    print("2. Sair")
    choice = input("Escolha uma opção: ")
    return choice

if __name__ == "__main__":
    while True:
        choice = menu()
        if choice == '1':
            tunel()
        elif choice == '2':
            print("Saindo...")
            break
        else:
            print("Opção inválida. Tente novamente.")