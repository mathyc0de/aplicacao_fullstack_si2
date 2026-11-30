import logging


def configure_logging(level: str = "INFO") -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    # O psycopg tenta cada IP do host (IPv4 e IPv6) e, se todos falham, a
    # exceção traz só o erro do último. Em DEBUG ele registra cada tentativa
    # que falhou; só gera linhas quando há falha de conexão.
    logging.getLogger("psycopg").setLevel(logging.DEBUG)
