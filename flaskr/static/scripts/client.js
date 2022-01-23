document.addEventListener('DOMContentLoaded', () => {
    var socket = io.connect('http://192.168.1.33:9999/');

    socket.on('connect', () => {
        socket.send("client loaded")
    });

    var sendButton = document.querySelector('#getSongPathButton')
    if (sendButton) {
        sendButton.onclick = () => {
            songPath = document.querySelector('#song_path').value
            socket.emit("new_song", songPath)
            console.log()
        }
    }

    socket.on('redirect', function (data) {
        window.location.href = data.url;
    });
})