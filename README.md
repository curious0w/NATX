# 🔐 NATx - Proxy SOCKS5 Seguro com mTLS

Desenvolvido por [@curious0w](https://github.com/curious0w)

> ⚠️ **AVISO LEGAL:** Este projeto é estritamente para **fins educacionais e de pesquisa em cibersegurança**. O autor não se responsabiliza por qualquer uso indevido ou atividade ilegal. Use com responsabilidade e apenas em ambientes de teste autorizados.

---

## 📋 Sobre o Projeto

NATx é um sistema de encapsulamento de tráfego de rede que implementa um **servidor proxy SOCKS5 com autenticação mútua TLS (mTLS)**. Permite criar um túnel seguro entre cliente e servidor, redirecionando todo o tráfego de rede através de uma conexão criptografada.

### O que ele faz:

- ✅ Cria um túnel TCP seguro com certificados digitais
- ✅ Roteia tráfego de rede através do protocolo SOCKS5
- ✅ Autentica servidor **e** cliente usando mTLS
- ✅ Criptografa toda a comunicação end-to-end

**⚠️ Importante:** Este é um **sistema de tunelamento**, não um anonimizador. Ele não mascara seu IP como Tor ou VPN. Apenas rerouta seus pacotes através de outro servidor.

---

## 🛠️ Tecnologias Utilizadas

| Tecnologia | Função |
|-----------|--------|
| **SOCKS5** | Protocolo de proxy para roteamento de tráfego |
| **mTLS** | Autenticação mútua com certificados TLS |
| **Go** | Backend do servidor proxy |
| **Python** | Cliente para configuração do túnel |

---

## 📦 Pré-requisitos

- Go 1.18+ (para compilar `server.go`)
- Python 3.8+ (para executar `main.py`)
- Certificados TLS (server.crt, server.key, ca.crt)
- Acesso a um servidor remoto (ex: Google Cloud, AWS)
- Túnel TCP (ex: Pinggy, Ngrok) para expor a porta 4433

---

## 🚀 Guia de Instalação e Uso

### 1️⃣ Configurar o Servidor (Máquina Remota)

```bash
# Clone ou copie os arquivos para o servidor remoto
# Certifique-se dos certificados TLS:
# - server.crt
# - server.key
# - ca.crt

# Compile e execute o servidor
go run server/server.go
# Saída esperada: "Servidor Proxy SOCKS5 mTLS rodando na porta 4433..."
```

### 2️⃣ Expor o Servidor com Túnel TCP

Use uma ferramenta como **Pinggy** ou **Ngrok** para expor a porta 4433:

```bash
# Exemplo com Pinggy
ssh -p 1313 -R 0:localhost:4433 a.pinggy.io

# Você receberá uma URL pública, ex: tcp://xxxxx.a.pinggy.io:xxxxx
```

Guarde as informações do túnel (host e porta).

### 3️⃣ Executar o Cliente

```bash
python main.py
```

O script solicitará:
- **Host do túnel:** (obtido no passo 2)
- **Porta do túnel:** (obtida no passo 2)
- Outras configurações de rede conforme necessário

### 4️⃣ Configurar no Navegador ou Sistema

Configure seu navegador ou sistema operacional para usar o proxy SOCKS5:

**Firefox:**
- Preferências → Rede → Configurações
- SOCKS5: `localhost` (ou IP da máquina rodando `main.py`)
- Porta: `1080` (padrão do SOCKS5)

**Windows (Sistema):**
- Configurações → Rede e Internet → Configurações de proxy
- Ativar "Usar um servidor proxy"
- SOCKS5: `localhost:1080`

**Linux/MAC:**
Configure via variáveis de ambiente ou ferramentas específicas

---

## 📊 Fluxo de Funcionamento

```
[Cliente Local]
       ↓
[main.py - SOCKS5 Local]
       ↓
[Túnel TCP (Pinggy/Ngrok)]
       ↓
[Servidor Remoto - server.go]
       ↓
[Internet Pública]
```

---

## ⚙️ Configuração de Certificados

Se não tiver os certificados, gere-os com estes comandos (precisa ter **OpenSSL** instalado):

```bash
# 1. Criar a autoridade certificadora (CA)
openssl genrsa -out ca.key 2048
openssl req -new -x509 -days 365 -key ca.key -out ca.crt

# 2. Criar certificado do servidor
openssl genrsa -out server.key 2048
openssl req -new -key server.key -out server.csr
openssl x509 -req -days 365 -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out server.crt
```

**Ao executar, será pedido informações. Digite algo simples ou pressione Enter para pular.**

### Arquivos Gerados

Você terá 3 arquivos importantes:
- `ca.crt` → Coloque no servidor e no cliente
- `server.crt` → Coloque no servidor
- `server.key` → Coloque no servidor (não compartilhe!)

**Organize assim:**
```
NATx/
├── server/
│   ├── server.go
│   ├── ca.crt
│   ├── server.crt
│   └── server.key
└── client/
    ├── client.py
    └── ca.crt
```

---

## 📝 Notas Importantes

- 🔒 **Segurança:** Certificados TLS válidos são essenciais para mTLS
- 🌐 **IP Público:** O **IP do servidor remoto** (que roda server.go) é o que fica visível na internet. Seu IP de casa permanece **anônimo** para os destinos finais
- 📊 **Desempenho:** Múltiplas conexões podem afetar a latência
- 🛡️ **Firewall:** Configure corretamente nas máquinas cliente e servidor

---

## 🤝 Contribuições

Reportar bugs ou enviar melhorias para [curious0w](https://github.com/curious0w)

## 📄 Licença

Educacional - Veja o aviso legal acima

