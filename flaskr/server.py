import os

from flask import Flask, Response, render_template, url_for, redirect, request
from flask_socketio import SocketIO, emit
import socket
from engineio.payload import Payload
from threading import Thread
import select
import re
import base64
from pydub import AudioSegment
from pydub.utils import make_chunks


Payload.max_decode_packets = 50
HTTP_PORT = 9999
thread = None
app = Flask(__name__, instance_relative_config=True)
app.secret_key = 'sen yoluna ben yoluma'
socketio = SocketIO(app)

chunks = dict()
num_chunks_test = 87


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

    if test_config is None:
        app.config.from_pyfile('config.py', silent=True)
    else:
        app.config.from_mapping(test_config)

    @app.route('/')
    def welcome():
        return render_template('index.html')

    @app.route('/sketch/')
    def sketch():
        print("in sketch route")
        chunk_uri = 'data:application/octet-stream;base64,'
        for i in range(len(num_chunks_test)):
            chunk_uri += chunks[i]
        return render_template('index_sketch.html', chunk_uri=chunk_uri)

    @app.route('/deneme/<int:chunk_id>/<chunk>')
    def deneme(chunk_id, chunk):
        print("in deneme route")
        chunks[chunk_id] = base64.urlsafe_b64decode(chunk + '=' * (4 - len(chunk) % 4)).replace('data:application/octet-stream;base64,', '')
        return render_template('index_sketch.html', chunk_id=chunk_id)

    return app, socketio


create_app_socket()


@socketio.on('message')
def message(data):
    print(data)


# @socketio.on('new_song')
# def new_song(num_chunks):
#     print("new_song called")
#     global num_chunks_test
#     num_chunks_test = int(num_chunks['num_chunks'])
#     emit('redirect', {'url': url_for('welcome')})


@socketio.on('new_song_chunk')
def new_song_chunk(chunk_id, chunk):
    print("new_song_chunk called")
    if int(chunk_id['chunk_id']) < num_chunks_test:
        emit('redirect', {'url': url_for('deneme', chunk_id=chunk_id['chunk_id'], chunk=base64.urlsafe_b64encode(chunk['chunk']))})
        print("if " + (chunk_id['chunk_id']) + " " + num_chunks_test)
    else:
        emit('song_complete')
        print("else " + (chunk_id['chunk_id']) + " " + num_chunks_test)


@socketio.on('song_complete')
def song_complete():
    print("song_complete called")
    emit('song_complete', {'url': url_for('sketch')})


if __name__ == '__main__':
    socketio.run(app, host='.'.join(get_local_ip()), port=HTTP_PORT)