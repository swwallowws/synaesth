import os

from flask import Flask, render_template, url_for
from flask_socketio import SocketIO, send
import socket

PORT = 9999

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        return s.getsockname()[0].split('.')
    except socket.error:
        try:
            return socket.gethostbyname(socket.gethostname())
        except socket.gaierror:
            return '127.0.0.1'.split('.')
    finally:
        s.close()


def create_app_socket(test_config=None):

    app = Flask(__name__, instance_relative_config=True)
    app.secret_key = 'sen yoluna ben yoluma'
    socketio = SocketIO(app)

    if test_config is None:
        app.config.from_pyfile('config.py', silent=True)
    else:
        app.config.from_mapping(test_config)

    @app.route('/')
    def hello():
        return render_template('index.html')

    @app.route('/sketch_js')
    def sketch_js():
        return render_template('js/sketch.js')

    return app, socketio


app, socketio = create_app_socket()


@socketio.on('message')
def dunno(data):
    print(data)


if __name__ == '__main__':

    socketio.run(app, host='.'.join(get_local_ip()), port=PORT)
