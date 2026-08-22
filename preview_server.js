require('dotenv').config();
const express = require('express');
const fs = require('fs');
const path = require('path');
const { spawn } = require('child_process');

const app = express();
const PORT = 5000;

app.use(express.json());

// Liste les vidéos MP4 disponibles dans le dossier du projet
function listVideos() {
    return fs.readdirSync(__dirname)
        .filter(f => f.endsWith('.mp4'))
        .map(f => {
            const stat = fs.statSync(path.join(__dirname, f));
            return { name: f, size: stat.size, mtime: stat.mtimeMs };
        })
        .sort((a, b) => b.mtime - a.mtime);
}

app.get('/api/videos', (req, res) => {
    res.json(listVideos());
});

// Sert les fichiers vidéo (avec support du streaming/range)
app.get('/video/:name', (req, res) => {
    const name = path.basename(req.params.name);
    const filePath = path.join(__dirname, name);
    if (!fs.existsSync(filePath)) return res.status(404).send('Vidéo introuvable');
    res.sendFile(filePath);
});

// Publication : appelle le script Python tiktok_poster.py
app.post('/api/publish', (req, res) => {
    const { video, title } = req.body || {};
    if (!video) return res.status(400).json({ error: 'Aucune vidéo spécifiée' });
    const videoPath = path.join(__dirname, path.basename(video));
    if (!fs.existsSync(videoPath)) return res.status(404).json({ error: 'Fichier vidéo introuvable' });

    const args = ['tiktok_poster.py', videoPath];
    if (title) args.push(title);

    const proc = spawn('python', args, { cwd: __dirname });
    let output = '';
    proc.stdout.on('data', d => output += d.toString());
    proc.stderr.on('data', d => output += d.toString());
    proc.on('close', code => {
        if (code === 0) {
            res.json({ success: true, output });
        } else {
            res.status(500).json({ success: false, error: output.slice(-2000) });
        }
    });
});

// Génération d'une nouvelle vidéo : lance main.py
app.post('/api/generate', (req, res) => {
    const proc = spawn('python', ['main.py'], { cwd: __dirname });
    let output = '';
    proc.stdout.on('data', d => output += d.toString());
    proc.stderr.on('data', d => output += d.toString());
    proc.on('close', code => {
        if (code === 0) {
            res.json({ success: true, output: output.slice(-2000) });
        } else {
            res.status(500).json({ success: false, error: output.slice(-2000) });
        }
    });
});

app.get('/', (req, res) => {
    const videos = listVideos();
    const defaultVideo = videos.length ? videos[0].name : '';
    res.send(`<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Aperçu TikTok - Histoires Sombres</title>
<style>
    * { margin: 0; padding: 0; box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }
    body { background: #121212; color: #fff; display: flex; justify-content: center; align-items: flex-start; gap: 40px; padding: 30px; min-height: 100vh; }

    /* ---- Téléphone style TikTok ---- */
    .phone {
        width: 340px; height: 680px; background: #000; border-radius: 36px;
        border: 8px solid #2a2a2a; position: relative; overflow: hidden;
        box-shadow: 0 20px 60px rgba(0,0,0,.7); flex-shrink: 0;
    }
    .phone video { width: 100%; height: 100%; object-fit: cover; background: #000; }
    .overlay { position: absolute; inset: 0; display: flex; flex-direction: column; justify-content: flex-end; pointer-events: none; }
    .bottom-info { padding: 16px; padding-bottom: 28px; background: linear-gradient(transparent, rgba(0,0,0,.75)); }
    .username { font-weight: 700; font-size: 15px; margin-bottom: 6px; text-shadow: 0 1px 3px rgba(0,0,0,.8); }
    .caption { font-size: 13px; line-height: 1.45; white-space: pre-wrap; word-break: break-word; text-shadow: 0 1px 3px rgba(0,0,0,.8); max-height: 120px; overflow-y: auto; pointer-events: auto; }
    .music { font-size: 12px; margin-top: 8px; opacity: .9; text-shadow: 0 1px 3px rgba(0,0,0,.8); }
    .side-actions { position: absolute; right: 10px; bottom: 90px; display: flex; flex-direction: column; gap: 18px; align-items: center; }
    .action { display: flex; flex-direction: column; align-items: center; gap: 3px; font-size: 11px; text-shadow: 0 1px 3px rgba(0,0,0,.8); }
    .action .icon { width: 44px; height: 44px; border-radius: 50%; background: rgba(60,60,60,.55); display: flex; align-items: center; justify-content: center; font-size: 20px; backdrop-filter: blur(4px); }
    .play-pause { position: absolute; top: 50%; left: 50%; transform: translate(-50%,-50%); font-size: 64px; opacity: 0; transition: opacity .2s; cursor: pointer; pointer-events: none; }
    .phone.paused .play-pause { opacity: .85; }

    /* ---- Panneau d'édition ---- */
    .panel { width: 420px; display: flex; flex-direction: column; gap: 18px; }
    h1 { font-size: 22px; } h1 span { color: #fe2c55; }
    .card { background: #1e1e1e; border-radius: 14px; padding: 18px; }
    .card h2 { font-size: 14px; color: #aaa; margin-bottom: 12px; text-transform: uppercase; letter-spacing: .5px; }
    textarea, select {
        width: 100%; background: #2a2a2a; color: #fff; border: 1px solid #3a3a3a;
        border-radius: 10px; padding: 12px; font-size: 14px; resize: vertical;
    }
    textarea:focus, select:focus { outline: none; border-color: #fe2c55; }
    .counter { text-align: right; font-size: 11px; color: #888; margin-top: 5px; }
    .counter.limit { color: #fe2c55; font-weight: bold; }
    button {
        border: none; border-radius: 10px; padding: 13px 20px; font-size: 15px;
        font-weight: 700; cursor: pointer; transition: transform .1s, opacity .2s;
    }
    button:active { transform: scale(.97); }
    button:disabled { opacity: .5; cursor: not-allowed; }
    .btn-publish { background: #fe2c55; color: #fff; width: 100%; }
    .btn-secondary { background: #2a2a2a; color: #fff; width: 100%; }
    .status { font-size: 13px; line-height: 1.5; white-space: pre-wrap; word-break: break-word; max-height: 180px; overflow-y: auto; background: #111; border-radius: 10px; padding: 12px; display: none; }
    .status.ok { display: block; color: #4ade80; }
    .status.err { display: block; color: #f87171; }
    .spinner { display: inline-block; width: 14px; height: 14px; border: 2px solid rgba(255,255,255,.3); border-top-color: #fff; border-radius: 50%; animation: spin .8s linear infinite; vertical-align: middle; margin-right: 8px; }
    @keyframes spin { to { transform: rotate(360deg); } }
</style>
</head>
<body>

<div class="phone" id="phone">
    <video id="previewVideo" src="/video/${defaultVideo}" loop playsinline ${defaultVideo ? '' : 'hidden'}></video>
    <div class="play-pause">▶</div>
    <div class="overlay">
        <div class="side-actions">
            <div class="action"><div class="icon">❤️</div><span>128K</span></div>
            <div class="action"><div class="icon">💬</div><span>2 341</span></div>
            <div class="action"><div class="icon">🔖</div><span>9 802</span></div>
            <div class="action"><div class="icon">↗️</div><span>Partager</span></div>
        </div>
        <div class="bottom-info">
            <div class="username">@ton_compte</div>
            <div class="caption" id="liveCaption"></div>
            <div class="music">♫ son original - Histoires Sombres</div>
        </div>
    </div>
</div>

<div class="panel">
    <h1>🎬 Aperçu <span>TikTok</span></h1>

    <div class="card">
        <h2>Vidéo</h2>
        <select id="videoSelect"></select>
    </div>

    <div class="card">
        <h2>Légende (titre + hashtags)</h2>
        <textarea id="captionInput" rows="4" maxlength="2200">Histoire mystère TikTok #mystery #story #viral</textarea>
        <div class="counter" id="charCounter">0 / 2200</div>
    </div>

    <button class="btn-publish" id="publishBtn">🚀 Publier sur TikTok</button>
    <button class="btn-secondary" id="generateBtn">✨ Générer une nouvelle vidéo</button>
    <div class="status" id="status"></div>
</div>

<script>
    const captionInput = document.getElementById('captionInput');
    const liveCaption = document.getElementById('liveCaption');
    const counter = document.getElementById('charCounter');
    const videoSelect = document.getElementById('videoSelect');
    const previewVideo = document.getElementById('previewVideo');
    const phone = document.getElementById('phone');
    const statusBox = document.getElementById('status');

    function updateCaption() {
        liveCaption.textContent = captionInput.value;
        counter.textContent = captionInput.value.length + ' / 2200';
        counter.classList.toggle('limit', captionInput.value.length > 2200);
    }
    captionInput.addEventListener('input', updateCaption);
    updateCaption();

    // Lecture/pause au clic sur la vidéo
    previewVideo.addEventListener('click', () => {
        if (previewVideo.paused) { previewVideo.play(); phone.classList.remove('paused'); }
        else { previewVideo.pause(); phone.classList.add('paused'); }
    });

    // Chargement de la liste des vidéos
    async function loadVideos() {
        const vids = await (await fetch('/api/videos')).json();
        videoSelect.innerHTML = '';
        if (!vids.length) {
            videoSelect.innerHTML = '<option>Aucune vidéo générée</option>';
            return;
        }
        vids.forEach((v, i) => {
            const opt = document.createElement('option');
            opt.value = v.name;
            opt.textContent = v.name + ' (' + (v.size/1048576).toFixed(2) + ' MB)';
            videoSelect.appendChild(opt);
        });
        setVideo(videoSelect.value);
    }
    function setVideo(name) {
        previewVideo.src = '/video/' + encodeURIComponent(name);
        previewVideo.hidden = false;
        previewVideo.play().catch(() => {});
    }
    videoSelect.addEventListener('change', () => setVideo(videoSelect.value));
    loadVideos();

    function showStatus(text, ok) {
        statusBox.className = 'status ' + (ok ? 'ok' : 'err');
        statusBox.textContent = text;
    }

    document.getElementById('publishBtn').addEventListener('click', async (e) => {
        const btn = e.target;
        btn.disabled = true;
        btn.innerHTML = '<span class="spinner"></span>Publication en cours...';
        showStatus('Upload en cours vers TikTok...', true);
        try {
            const r = await fetch('/api/publish', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({ video: videoSelect.value, title: captionInput.value })
            });
            const data = await r.json();
            if (data.success) showStatus('✅ Vidéo envoyée pour publication !\
\
' + data.output, true);
            else showStatus('❌ Erreur de publication :\
' + (data.error || 'inconnue'), false);
        } catch (err) {
            showStatus('❌ Erreur réseau : ' + err.message, false);
        }
        btn.disabled = false;
        btn.innerHTML = '🚀 Publier sur TikTok';
    });

    document.getElementById('generateBtn').addEventListener('click', async (e) => {
        const btn = e.target;
        btn.disabled = true;
        btn.innerHTML = '<span class="spinner"></span>Génération en cours (2-4 min)...';
        showStatus('Génération du script, audio, images et montage...', true);
        try {
            const r = await fetch('/api/generate', { method: 'POST' });
            const data = await r.json();
            if (data.success) {
                showStatus('✅ Nouvelle vidéo générée !\
' + data.output, true);
                await loadVideos();
            } else {
                showStatus('❌ Erreur de génération :\
' + (data.error || 'inconnue'), false);
            }
        } catch (err) {
            showStatus('❌ Erreur réseau : ' + err.message, false);
        }
        btn.disabled = false;
        btn.innerHTML = '✨ Générer une nouvelle vidéo';
    });
</script>
</body>
</html>`);
});

app.listen(PORT, () => {
    console.log(`
==================================================`);
    console.log(`Aperçu TikTok prêt ! Ouvre dans ton navigateur :`);
    console.log(`👉 http://localhost:${PORT}`);
    console.log(`==================================================
`);
});