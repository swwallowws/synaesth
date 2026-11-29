var song;
var sliderVolume;
var button;
var fft;
var amp = 0;
var particles = [];
var message = 'loading the song…';  // shown in the middle until the song is ready


function setup() {
    createCanvas(windowWidth, windowHeight).parent('sketch');
    angleMode(DEGREES);
    fft = new p5.FFT(0.5, 128);

    let controls = createDiv().id('controls');
    button = createButton('play').parent(controls);
    button.attribute('disabled', '');
    // click, so the keyboard works and phones count it as the gesture that unlocks audio
    button.elt.addEventListener('click', togglePlaying);
    sliderVolume = createSlider(0, 1, 0.8, 0.01).parent(controls);
    sliderVolume.input(() => {
        if (song) {
            song.setVolume(sliderVolume.value());
        }
    });

    let songUrl = select('#sketch').elt.dataset.songUrl;
    loadSound(songUrl, onSongLoaded, onSongError);
}

function onSongLoaded(loaded) {
    song = loaded;
    song.setVolume(sliderVolume.value());
    message = '';
    button.removeAttribute('disabled');
}

function onSongError(err) {
    // p5.sound puts a decode failure's reason in .msg and a download failure's in .message
    let reason = err && (err.msg || err.message);
    message = "couldn't load the song" + (reason ? ': ' + reason : '');
}

function togglePlaying() {
    // browsers keep audio suspended until a click resumes it
    if (getAudioContext().state !== 'running') {
        getAudioContext().resume();
    }
    if (song.isPlaying()) {
        song.pause();
        noLoop();
        button.html('play');
    }
    else {
        song.play();
        loop();
        button.html('pause');
    }
}

function windowResized() {
    resizeCanvas(windowWidth, windowHeight);
}

function draw() {
    background(0);

    // the song ended on its own: offer to play it again
    if (song && !song.isPlaying() && button.html() === 'pause') {
        button.html('play');
    }

    stroke(255);
    strokeWeight(3);
    noFill();

    translate(width/2, height/2);

    fft.analyze();
    amp = fft.getEnergy(20, 200);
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

    if (message) {
        noStroke();
        fill(255);
        textAlign(CENTER, CENTER);
        textSize(16);
        text(message, 0, 0);
    }

    var p = new Particle();
    particles.push(p);

    for(var i = particles.length - 1; i >= 0; i--){
        var particle = particles[i];
        if(!particle.edges()){
            particle.update(amp > 230);
            particle.show();
        }
        else{
            particles.splice(i, 1);
        }
    }
}

class Particle{
    constructor() {
        this.pos = p5.Vector.random2D().mult(250);
        this.vel = createVector(0, 0);
        this.acc = this.pos.copy().mult(random(0.0001, 0.00001));
        this.w = random(3, 5);
        this.color = [random(200, 255), random(200, 255), random(200, 255)];
    }

    update(cond){
        this.vel.add(this.acc);
        this.pos.add(this.vel);
        if(cond){
            this.pos.add(this.vel);
            this.pos.add(this.vel);
            this.pos.add(this.vel);
        }
    }

    edges(){
        return this.pos.x < -width/2 || this.pos.x > width/2 ||
        this.pos.y < -height/2 || this.pos.y > height/2;
    }

    show(){
        noStroke();
        fill(this.color);
        ellipse(this.pos.x, this.pos.y, this.w);
    }
}
