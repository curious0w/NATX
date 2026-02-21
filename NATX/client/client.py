#feito por: https://github.com/curious0w
import asyncio
import ssl
import logging
import os

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

# --- CONFIGURAÇÃO ---
PINGGY_ADDR = "{ADDR}"
PINGGY_PORT = {PORT}
# ---------------------

async def handle_client(reader, writer):
    try:
        # Validar certificados antes de usar
        for cert_file in ["ca.crt", "client.crt", "client.key"]:
            if not os.path.exists(cert_file):
                raise FileNotFoundError(f"Certificado ausente: {cert_file}")
        

        context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        context.load_verify_locations(cafile="ca.crt")
        context.load_cert_chain(certfile="client.crt", keyfile="client.key")
        context.check_hostname = False
        context.verify_mode = ssl.CERT_REQUIRED
        

        remote_reader, remote_writer = await asyncio.open_connection(
            PINGGY_ADDR, PINGGY_PORT, ssl=context
        )
        
        logging.info("Túnel mTLS estabelecido com sucesso!")

        async def pipe(source_reader, dest_writer):
            try:
                while True:
                    data = await source_reader.read(8192)
                    if not data: break
                    dest_writer.write(data)
                    await dest_writer.drain()
            except Exception: pass
            finally: dest_writer.close()


        await asyncio.gather(
            pipe(reader, remote_writer),
            pipe(remote_reader, writer)
        )
    except Exception as e:
        logging.error(f"❌ Erro no túnel: {e}")
    finally:
        writer.close()

async def main():
    server = await asyncio.start_server(handle_client, '127.0.0.1', 1080)
    logging.info(f"Ponte mTLS ativa em 127.0.0.1:1080")
    async with server:
        await server.serve_forever()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logging.info("Encerrando...")