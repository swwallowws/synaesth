var song;
var blob;
var sliderVolume;
var button;
var fft;
var particles = []

var songPath = document.getElementById("sketch_script").getAttribute("song_path")

function convertURIToBinary(dataURI) {
    let BASE64_MARKER = ';base64,';
    let base64Index = dataURI.indexOf(BASE64_MARKER) + BASE64_MARKER.length;
    let base64 = dataURI.substring(base64Index);
    console.log(base64)
    let raw = window.atob(base64);
    let rawLength = raw.length;
    let arr = new Uint8Array(new ArrayBuffer(rawLength));

    for (let i = 0; i < rawLength; i++) {
        arr[i] = raw.charCodeAt(i);
    }

    return arr;
}


function preload(){
    let dataURI = document.querySelector("#file_chunk").getAttribute('chunk_uri')
    let binary = convertURIToBinary(dataURI)
    console.log(binary)
    blob = new Blob([binary], {
        type: 'audio/wav'
    })
    console.log(blob)
    let blobURL = URL.createObjectURL(blob)
    console.log(blobURL)

    song = loadSound(blob, onSongLoaded);

}

function setup() {
    createCanvas(windowWidth, windowHeight);
    button = createButton("play");
    button.mousePressed(togglePlaying);
    sliderVolume = createSlider(0, 1, 0.8, 0.01);
    angleMode(DEGREES);
    fft = new p5.FFT(0.5, 128);
}

function onSongLoaded(){
    console.log("SONG LOADED!!!")
    song.pause();
//    song.play();
    loop();
}

function togglePlaying() {
    if(song.isPlaying()){
        song.pause();
        noLoop();
        button.html("play");
    }
    else {

        button.html("pause");
    }
}

function draw() {
    background(0);
    stroke(255);
    strokeWeight(3);
    noFill();

    translate(width/2, height/2);

    fft.analyze()
    amp = fft.getEnergy(20, 200)
    var wave = fft.waveform();

    for (var t = -1; t <= 1; t += 2){
        beginShape();
        for(var i = 0; i <= 180; i += 0.5){
            var index = floor(map(i, 0, 180, 0, wave.length - 1));
            var r = map(wave[index], -1, 1, 150, 350);
            var x = r * sin(i) * t;
            var y = r * cos(i);
            vertex(x, y);
        }
        endShape();
    }


    var p = new Particle()
    particles.push(p)

    for(var i = particles.length - 1; i >= 0; i--){
        var particle = particles[i]
        if(!particle.edges()){
            particle.update(amp > 230)
            particle.show()
        }
        else{
            particles.splice(i, 1);
        }
    }
}

class Particle{
    constructor() {
        this.pos = p5.Vector.random2D().mult(250)
        this.vel = createVector(0, 0)
        this.acc = this.pos.copy().mult(random(0.0001, 0.00001))
        this.w = random(3, 5);
        this.color = [random(200, 255), random(200, 255), random(200, 255)]
    }

    update(cond){
        this.vel.add(this.acc)
        this.pos.add(this.vel)
        if(cond){
            this.pos.add(this.vel)
            this.pos.add(this.vel)
            this.pos.add(this.vel)
        }
    }

    edges(){
        return this.pos.x < -width/2 || this.pos.x > width/2 ||
        this.pos.y < -height/2 || this.pos.y > height/2
    }

    show(){
        noStroke()
        fill(this.color)
        ellipse(this.pos.x, this.pos.y, this.w)
    }
}
