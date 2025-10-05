import logging

logging.basicConfig(
    level=logging.INFO,
    format='[{asctime} - {levelname}] - {name} - {message}',
    style='{',
    handlers=[
    logging.StreamHandler(),
    logging.FileHandler('etl.log', mode='a'),
    ]
)


def get_logger(name):
    return logging.getLogger(name)
