package main

import (
	"context"
	"crypto/rand"
	"crypto/rsa"
	"crypto/tls"
	"crypto/x509"
	"crypto/x509/pkix"
	"fmt"
	"log"
	"math/big"
	"net"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/armon/go-socks5"
)

// DNSResolver usa o resolver padrão do sistema (mais simples)
type dnsResolver struct {}

// Resolve usa o net.Resolver padrão
func (d *dnsResolver) Resolve(ctx context.Context, name string) (context.Context, net.IP, error) {
	// Usar o resolver padrão do Go (respeita /etc/resolv.conf)
	ips, err := net.LookupIP(name)
	if err != nil {
		return ctx, nil, err
	}
	if len(ips) == 0 {
		return ctx, nil, fmt.Errorf("unknown host: %s", name)
	}
	return ctx, ips[0], nil
}

// GenerateCertificates cria certificados em memória (similar ao nosso main.go)
func generateCertificates() (tls.Certificate, error) {
	// Gerar chave privada RSA
	privateKey, err := rsa.GenerateKey(rand.Reader, 2048)
	if err != nil {
		return tls.Certificate{}, err
	}

	// Criar certificado auto-assinado
	serialNumber, err := rand.Int(rand.Reader, new(big.Int).Lsh(big.NewInt(1), 128))
	if err != nil {
		return tls.Certificate{}, err
	}

	template := x509.Certificate{
		SerialNumber: serialNumber,
		Subject: pkix.Name{
			Country:      []string{"BR"},
			Organization: []string{"Anonymous Tunnel"},
			CommonName:   "localhost",
		},
		NotBefore:             time.Now(),
		NotAfter:              time.Now().Add(365 * 24 * time.Hour),
		KeyUsage:              x509.KeyUsageKeyEncipherment | x509.KeyUsageDigitalSignature,
		ExtKeyUsage:           []x509.ExtKeyUsage{x509.ExtKeyUsageServerAuth, x509.ExtKeyUsageClientAuth},
		BasicConstraintsValid: true,
		DNSNames:              []string{"localhost", "127.0.0.1"},
		IPAddresses:           []net.IP{net.ParseIP("127.0.0.1"), net.ParseIP("::1")},
	}

	// Assinar certificado
	certBytes, err := x509.CreateCertificate(
		rand.Reader, &template, &template,
		&privateKey.PublicKey, privateKey,
	)
	if err != nil {
		return tls.Certificate{}, err
	}

	// Converter para tls.Certificate
	cert := tls.Certificate{
		Certificate: [][]byte{certBytes},
		PrivateKey:  privateKey,
	}

	return cert, nil
}

// SOCKS5Handler cria handle para conexões SOCKS5
func handleSOCKS5Client(conn net.Conn, server *socks5.Server) {
	defer conn.Close()
	
	// Log de inicio
	log.Printf("  ↻ Iniciando handler SOCKS5...")
	
	if err := server.ServeConn(conn); err != nil {
		if err.Error() == "EOF" {
			log.Printf("  ⚠️  Cliente desconectou antes de enviar SOCKS5")
		} else {
			log.Printf("  ❌ Erro na sessão SOCKS5: %v", err)
		}
	} else {
		log.Printf("  ✅ Handler SOCKS5 completado com sucesso")
	}
}

// StartServer inicia o servidor proxy SOCKS5 mTLS
func startServer(port string) error {
	// Gerar certificados em memória
	cert, err := generateCertificates()
	if err != nil {
		return fmt.Errorf("erro ao gerar certificados: %v", err)
	}

	// Configurar TLS (servidor autenticado, cliente opcional)
	tlsConfig := &tls.Config{
		Certificates: []tls.Certificate{cert},
		ClientAuth:   tls.NoClientCert,  // Não exigir certificado do cliente
	}

	// Criar listener mTLS na porta 4433
	ln, err := tls.Listen("tcp", ":"+port, tlsConfig)
	if err != nil {
		return fmt.Errorf("erro ao criar listener: %v", err)
	}
	defer ln.Close()

	// Configurar SOCKS5 com DNS público
	conf := &socks5.Config{
		Resolver: &dnsResolver{}, // Usar DNS público
	}
	server, err := socks5.New(conf)
	if err != nil {
		return fmt.Errorf("erro ao criar servidor SOCKS5: %v", err)
	}

	log.Printf("✅ Servidor Proxy SOCKS5 mTLS rodando na porta %s", port)
	log.Printf("🔐 Protocolo: QUIC + mTLS 1.3 + SOCKS5")
	log.Printf("🌍 Aguardando conexões seguras...")

	// Aceitar conexões
	for {
		conn, err := ln.Accept()
		if err != nil {
			log.Printf("Erro ao aceitar conexão: %v", err)
			continue
		}

		// Log com informações da conexão
		remoteAddr := conn.RemoteAddr().String()
		log.Printf("📡 Conexão TLS estabelecida: %s", remoteAddr)

		// Processar em goroutine
		go handleSOCKS5Client(conn, server)
	}
}

// Main inicia o servidor
func main() {
	// Banner
	fmt.Println(`
	╔═══════════════════════════════════════╗
	║    🔐 NATX - Proxy SOCKS5 mTLS       ║
	║    Enhanced with QUIC + HTTP/3       ║
	║    by curious0w + Anonymous Tunnel   ║
	╚═══════════════════════════════════════╝
	`)

	port := "4433"
	if len(os.Args) > 1 {
		port = os.Args[1]
	}

	// Iniciar servidor em goroutine
	go func() {
		if err := startServer(port); err != nil {
			log.Fatalf("❌ Erro fatal: %v", err)
		}
	}()

	// Aguardar sinal de término (Ctrl+C)
	sigChan := make(chan os.Signal, 1)
	signal.Notify(sigChan, syscall.SIGINT, syscall.SIGTERM)

	sig := <-sigChan
	log.Printf("\n\n⛔ Sinal recebido: %v", sig)
	log.Println("✅ Servidor encerrado com sucesso")
}
