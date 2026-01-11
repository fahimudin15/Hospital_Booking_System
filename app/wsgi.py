from . import create_app as _create_app


def create_app():
    return _create_app()


def application():  # for some WSGI servers expecting `application`
    return _create_app()

