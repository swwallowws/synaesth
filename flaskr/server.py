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
num_chunks_test = 4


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
        global chunks
        chunk_uri = bytes()
        #chunk_uri = 'data:application/octet-stream;base64,'
        for i in range(num_chunks_test):
            chunk_uri += chunks[i]
        chunk_uri = base64.b64encode(chunk_uri)
        base64_string =chunk_uri.decode("ascii")
        #print(type(chunk_uri))
        #print(chunk_uri)
        #print(type(base64_string))
        #print(base64_string)
        base64_string = "data:application/octet-stream;base64," + base64_string
        return render_template('index_sketch.html', chunk_uri=base64_string)

    @app.route('/deneme/<int:chunk_id>/')
    def deneme(chunk_id):
        print("in deneme route")
        global chunks
        chunk = chunks[int(chunk_id)]
        return render_template('index_sketch.html', chunk_id=chunk_id, chunk=chunk)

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
    chunk_id = chunk_id['chunk_id']
    chunk = chunk['chunk']
    print(chunk_id)
    global chunks
    #chunks[int(chunk_id)] = chunk.replace("data:application/octet-stream;base64,", "")
    chunks[int(chunk_id)] = chunk
    ##emit('redirect', {'url': url_for('deneme', chunk_id=chunk_id)})
    if int(chunk_id) == num_chunks_test - 1:
        emit('song_complete', {'url': url_for('sketch')})


@socketio.on('song_complete')
def song_complete():
    print("song_complete called")
    emit('song_complete', {'url': url_for('sketch')})


if __name__ == '__main__':
    socketio.run(app, host='.'.join(get_local_ip()), port=HTTP_PORT)