//feito por: https://github.com/curious0w
package main

import (
	"crypto/tls"
	"crypto/x509"
	"log"
	"os"

	"github.com/armon/go-socks5"
)

func main() {
	// 1. Carregar Certificados mTLS
	cert, err := tls.LoadX509KeyPair("server.crt", "server.key")
	if err != nil {
		log.Fatalf(" Erro ao carregar certificados: %v", err)
	}

	caCert, err := os.ReadFile("ca.crt")
	if err != nil {
		log.Fatalf("Erro ao carregar ca.crt: %v", err)
	}
	caPool := x509.NewCertPool()
	caPool.AppendCertsFromPEM(caCert)

	tlsConfig := &tls.Config{
		Certificates: []tls.Certificate{cert},
		ClientCAs:    caPool,
		ClientAuth:   tls.RequireAndVerifyClientCert,
	}

	// 2. Criar motor SOCKS5
	conf := &socks5.Config{}
	server, err := socks5.New(conf)
	if err != nil {
		log.Fatal(err)
	}

	// 3. Listener mTLS na porta 4433
	ln, err := tls.Listen("tcp", ":4433", tlsConfig)
	if err != nil {
		log.Fatal(err)
	}
	log.Println("Servidor Proxy SOCKS5 mTLS rodando na porta 4433...")

	for {
		conn, err := ln.Accept()
		if err != nil {
			continue
		}
		log.Printf("Conexão segura estabelecida com o Kali!")
		go func() {
			if err := server.ServeConn(conn); err != nil {
				log.Printf("ℹ Sessão encerrada.")
			}
		}()
	}
}