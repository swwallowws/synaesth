document.addEventListener('DOMContentLoaded', () => {
    // connect to the server that served this page
    const socket = io.connect();
    const SLICE_SIZE = 100 * 1024;
    const ACK_TIMEOUT_MS = 10000;

    const sendButton = document.querySelector('#getSongPathButton');
    const fileInput = document.querySelector('#file-input');
    const status = document.querySelector('#status');

    // bumped to cancel the upload in progress
    let attempt = 0;
    let leaving = false;
    let lostServer = false;

    sendButton.disabled = true;  // until connected

    socket.on('connect', () => {
        socket.send('client loaded');
        if (lostServer) {
            status.textContent = 'back online, press Send to try again';
            lostServer = false;
        }
        sendButton.disabled = false;
    });

    socket.on('disconnect', () => {
        if (leaving) {
            return;
        }
        attempt++;
        lostServer = true;
        status.textContent = 'lost the server, trying to reconnect';
        sendButton.disabled = true;
    });

    // the server has every piece of the song: go to the visualizer
    socket.on('song_complete', (data) => {
        leaving = true;
        window.location.href = data.url;
    });

    // emit and wait for the server's reply, so pieces go one at a time
    function emitWithAck(event, data) {
        return new Promise((resolve) => {
            const timer = setTimeout(() => resolve(false), ACK_TIMEOUT_MS);
            socket.emit(event, data, (reply) => {
                clearTimeout(timer);
                resolve(reply);
            });
        });
    }

    sendButton.onclick = async () => {
        if (fileInput.files.length === 0) {
            status.textContent = 'pick a song first';
            return;
        }
        const file = fileInput.files[0];
        const numChunks = Math.ceil(file.size / SLICE_SIZE);
        if (numChunks === 0) {
            status.textContent = 'that file is empty';
            return;
        }

        const mine = ++attempt;
        const cancelled = () => mine !== attempt;
        const fail = (text) => {
            if (!cancelled()) {
                status.textContent = text;
                sendButton.disabled = false;
            }
        };

        sendButton.disabled = true;
        status.textContent = `sending 0 of ${numChunks}`;
        const reply = await emitWithAck('new_song', {num_chunks: numChunks});
        if (cancelled()) {
            return;
        }
        if (!reply) {
            fail('the server refused the song');
            return;
        }
        const uploadId = reply.upload_id;
        for (let i = 0; i < numChunks; i++) {
            const chunk = await file.slice(i * SLICE_SIZE, (i + 1) * SLICE_SIZE).arrayBuffer();
            if (cancelled()) {
                return;
            }
            const ok = await emitWithAck('new_song_chunk', {upload_id: uploadId, chunk_id: i, chunk: chunk});
            if (cancelled()) {
                return;
            }
            if (!ok) {
                fail(`piece ${i + 1} of ${numChunks} didn't go through, press Send to try again`);
                return;
            }
            status.textContent = `sending ${i + 1} of ${numChunks}`;
        }
    };
});
