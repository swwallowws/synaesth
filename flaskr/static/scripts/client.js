document.addEventListener('DOMContentLoaded', () => {
    var socket = io.connect('http://192.168.1.33:9999/');

    socket.on('connect', () => {
        socket.send("client loaded")
    });

    document.querySelector('#getSongPathButton').onclick = () => {
        songPath = document.getElementById("songPath").value
        socket.emit("new_song", songPath)
    }

    socket.on('redirect', function (data) {
        window.location.href = data.url;
    });
})