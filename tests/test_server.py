import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'flaskr'))
import server  # noqa: E402

SLICE = 100 * 1024


def fake_song(size, seed=0):
    return bytes((i * 7 + seed) % 256 for i in range(size))


def slices(data):
    return [data[i:i + SLICE] for i in range(0, len(data), SLICE)]


def new_client():
    return server.socketio.test_client(server.app)


@pytest.fixture
def sio():
    server.reset()
    client = new_client()
    yield client
    client.disconnect()


@pytest.fixture
def http():
    return server.app.test_client()


def start(sio, num_chunks):
    reply = sio.emit('new_song', {'num_chunks': num_chunks}, callback=True)
    assert reply, reply
    return reply['upload_id']


def send(sio, upload_id, chunk_id, chunk):
    return sio.emit('new_song_chunk', {'upload_id': upload_id, 'chunk_id': chunk_id, 'chunk': chunk},
                    callback=True)


def upload(sio, data, order=None):
    chunks = slices(data)
    upload_id = start(sio, len(chunks))
    for i in (order or range(len(chunks))):
        assert send(sio, upload_id, i, chunks[i]) is True


def test_whole_song_is_played_not_just_the_first_pieces(sio, http):
    data = fake_song(3 * 1024 * 1024 + 123)  # 32 pieces, the last one short
    upload(sio, data)
    res = http.get('/song.mp3')
    assert res.status_code == 200
    assert res.mimetype == 'audio/mpeg'
    assert res.data == data


def test_the_song_is_never_cached(sio, http):
    upload(sio, fake_song(SLICE))
    assert http.get('/song.mp3').headers['Cache-Control'] == 'no-store'


def test_pieces_arriving_out_of_order_still_make_the_song(sio, http):
    data = fake_song(5 * SLICE + 10)
    upload(sio, data, order=[3, 0, 5, 1, 4, 2])
    assert http.get('/song.mp3').data == data


def test_song_complete_is_sent_only_after_the_last_piece(sio):
    chunks = slices(fake_song(3 * SLICE))
    upload_id = start(sio, 3)
    send(sio, upload_id, 0, chunks[0])
    send(sio, upload_id, 1, chunks[1])
    send(sio, upload_id, 1, chunks[1])  # a repeated piece doesn't count twice
    assert [m['name'] for m in sio.get_received()] == []
    send(sio, upload_id, 2, chunks[2])
    received = sio.get_received()
    assert [m['name'] for m in received] == ['song_complete']
    assert received[0]['args'][0]['url'] == '/sketch/'


def test_a_new_upload_replaces_the_old_song(sio, http):
    upload(sio, fake_song(6 * SLICE, seed=1))
    short = fake_song(SLICE + 5, seed=2)
    upload(sio, short)
    assert http.get('/song.mp3').data == short


def test_the_old_song_plays_until_the_new_one_is_complete(sio, http):
    old = fake_song(2 * SLICE, seed=3)
    upload(sio, old)
    upload_id = start(sio, 3)  # started, then abandoned after one piece
    send(sio, upload_id, 0, fake_song(SLICE, seed=4))
    assert http.get('/sketch/').status_code == 200
    assert http.get('/song.mp3').data == old


def test_two_uploads_at_once_never_mix(sio, http):
    other = new_client()
    try:
        a = slices(fake_song(3 * SLICE, seed=5))
        b_data = fake_song(2 * SLICE, seed=6)
        b = slices(b_data)
        a_id = start(sio, len(a))
        assert send(sio, a_id, 0, a[0]) is True
        b_id = start(other, len(b))  # another tab starts while the first is sending
        assert send(sio, a_id, 1, a[1]) is False  # the first upload's pieces are refused now
        assert send(other, b_id, 0, b[0]) is True
        assert send(other, b_id, 1, b[1]) is True
        assert http.get('/song.mp3').data == b_data
        assert send(sio, a_id, 2, a[2]) is False
        assert [m['name'] for m in sio.get_received()] == []
    finally:
        other.disconnect()


def test_pieces_after_the_song_is_complete_are_refused(sio, http):
    data = fake_song(2 * SLICE)
    chunks = slices(data)
    upload_id = start(sio, 2)
    send(sio, upload_id, 0, chunks[0])
    send(sio, upload_id, 1, chunks[1])
    assert send(sio, upload_id, 0, b'late') is False
    assert http.get('/song.mp3').data == data


def test_sketch_page_points_at_the_song(sio, http):
    upload(sio, fake_song(SLICE))
    page = http.get('/sketch/').get_data(as_text=True)
    assert 'data-song-url="/song.mp3"' in page


def test_sketch_without_a_song_goes_back_to_the_upload_page(sio, http):
    res = http.get('/sketch/')
    assert res.status_code == 302
    assert res.headers['Location'] == '/'
    assert http.get('/song.mp3').status_code == 404


def test_a_piece_outside_the_song_is_refused(sio):
    upload_id = start(sio, 2)
    assert send(sio, upload_id, 2, b'x') is False
    assert send(sio, upload_id, -1, b'x') is False


def test_an_empty_song_is_refused(sio):
    assert sio.emit('new_song', {'num_chunks': 0}, callback=True) is False


def test_local_ip_is_a_dotted_address():
    ip = server.get_local_ip()
    assert isinstance(ip, str)
    assert len(ip.split('.')) == 4
