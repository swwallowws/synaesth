document.addEventListener('DOMContentLoaded', () => {
    var socket = io.connect('http://192.168.1.33:9999/')

    // will be called on connect event
    socket.on('connect', () => {
        socket.send("client loaded")
    });

    // will be called when server send message
    socket.on('message', function (data) {
        socket.send("client received message")
    });

    // will be called on redirect event
    socket.on('redirect', function (data) {
        socket.send("client received redirect")
    });

    // will be called when server completely receives the song
    socket.on('song_complete', function (data) {
        socket.send("client received song complete")
        window.location.href = data.url
    });

    var sendButton = document.querySelector('#getSongPathButton')
    if (sendButton) {
        sendButton.onclick = () => {
            if(document.querySelector("#file-input").files.length == 0) {
                alert('Error : No file selected')
                return;
            }

            // file selected by user
            let file = document.querySelector("#file-input").files[0]

            var slice_size = 100 * 1024
            var num_chunks = Math.ceil(file.size / slice_size)
            socket.send(num_chunks)
//            socket.emit('new_song', {'num_chunks': num_chunks})

            for(let i = 0; i < num_chunks; i++) {
                var next_slice = i * (slice_size) + slice_size
                var blob = file.slice( i * (slice_size), next_slice )

                // new FileReader object
                var reader = new FileReader()

                // event fired when file reading finished
                reader.addEventListener('load', function(e) {

                    // contents of the file
                    chunk = e.target.result
                    console.log(chunk)
                    console.log("\n")

                    socket.emit('new_song_chunk', {'chunk_id': i}, {'chunk': chunk})
                });

                // event fired when file reading failed
                reader.addEventListener('error', function() {
                    alert('Error : Failed to read file')
                });

                reader.readAsArrayBuffer(blob)
            }
        }
    }
})