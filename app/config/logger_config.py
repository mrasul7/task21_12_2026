from logging.config import dictConfig

LOGGING_CONFIG =  {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {
            "format": "%(asctime)s %(levelname)s [%(module)s:%(funcName)s:%(lineno)d] %(message)s",
        },
        "http": {
            "format": "%(asctime)s %(levelname)s [%(name)s] %(message)s",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "stream": "ext://sys.stdout",
            "formatter": "default",
        },
        "console_http": {
            "class": "logging.StreamHandler",
            "stream": "ext://sys.stdout",
            "formatter": "http",
        },
    },
    "loggers": {
        "app": {
            "level": "INFO",
            "handlers": ["console"],
            "propagate": False,
        },
        "app.http": {
            "level": "INFO",
            "handlers": ["console_http"],
            "propagate": False,
        },
    },
    "root": {"level": "WARNING", "handlers": ["console"]},
}


def setup_logging():
	dictConfig(LOGGING_CONFIG)