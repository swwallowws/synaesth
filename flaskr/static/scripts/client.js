document.addEventListener('DOMContentLoaded', () => {
    var socket = io.connect();
    socket.on('connect', () => {
        socket.send('hatayı ben en başında yaptım')
    });
})