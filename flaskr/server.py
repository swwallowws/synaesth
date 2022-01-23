import os

from flask import Flask, Response, render_template, url_for, redirect, request
from flask_socketio import SocketIO, emit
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
    def welcome():
        return render_template('index.html')

    @app.route('/sketch/<path:song_path>')
    def sketch(song_path):
        return render_template('index_sketch.html', song_path=song_path)

    return app, socketio


app, socketio = create_app_socket()


@socketio.on('message')
def message(data):
    print(data)


@socketio.on('new_song')
def new_song(song_path):
    print(song_path)
    emit('redirect', {'url': url_for('sketch', song_path=f'{song_path}')})


if __name__ == '__main__':
    socketio.run(app, host='.'.join(get_local_ip()), port=PORT)
