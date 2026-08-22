require('dotenv').config();
const express = require('express');
const axios = require('axios');
const crypto = require('crypto');
const fs = require('fs');

const app = express();
const PORT = 3000;

// Clés PKCE requises par TikTok OAuth v2
let codeVerifier = '';

function generatePKCE() {
    const verifier = crypto.randomBytes(32).toString('base64url');
    const challenge = crypto.createHash('sha256').update(verifier).digest('base64url');
    return { verifier, challenge };
}

const CLIENT_KEY = process.env.TIKTOK_CLIENT_KEY;
const CLIENT_SECRET = process.env.TIKTOK_CLIENT_SECRET;
// Le Redirect URI est lu depuis le fichier .env (TIKTOK_REDIRECT_URI)
// pour éviter de modifier le code à chaque nouveau tunnel.
const REDIRECT_URI = (process.env.TIKTOK_REDIRECT_URI || '').trim();
app.get('/login', (req, res) => {
    const csrfState = Math.random().toString(36).substring(2);
    const pkce = generatePKCE();
    codeVerifier = pkce.verifier;

    let url = 'https://www.tiktok.com/v2/auth/authorize/';
    url += `?client_key=${CLIENT_KEY}`;
    url += '&scope=user.info.basic,video.publish,video.upload';
    url += '&response_type=code';
    url += `&redirect_uri=${encodeURIComponent(REDIRECT_URI)}`;
    url += `&state=${csrfState}`;
    url += `&code_challenge=${pkce.challenge}`;
    url += '&code_challenge_method=S256';

    res.redirect(url);
});

app.get('/callback', async (req, res) => {
    const { code } = req.query;
    if (!code) {
        // Affiche l'erreur exacte renvoyée par TikTok (ex: access_denied, scope non autorisé...)
        console.log('❌ Callback sans code. Paramètres reçus :', JSON.stringify(req.query, null, 2));
        return res.send(
            '<h1>Erreur: Pas de code reçu.</h1>' +
            '<pre>' + JSON.stringify(req.query, null, 2) + '</pre>'
        );
    }

    try {
        const response = await axios.post(
            'https://open.tiktokapis.com/v2/oauth/token/',
            new URLSearchParams({
                client_key: CLIENT_KEY,
                client_secret: CLIENT_SECRET,
                code: code,
                grant_type: 'authorization_code',
                redirect_uri: REDIRECT_URI,
                code_verifier: codeVerifier,
            }),
            { headers: { 'Content-Type': 'application/x-www-form-urlencoded' } }
        );

        const data = response.data;
        if (data.access_token) {
            let envContent = fs.readFileSync('.env', 'utf8');
            envContent = envContent.replace(/TIKTOK_ACCESS_TOKEN=.*/, `TIKTOK_ACCESS_TOKEN=${data.access_token}`);
            if (data.refresh_token) {
                envContent = envContent.replace(/TIKTOK_REFRESH_TOKEN=.*/, `TIKTOK_REFRESH_TOKEN=${data.refresh_token}`);
            }
            fs.writeFileSync('.env', envContent);

            res.send('<h1>Succès ! Tokens enregistrés dans .env. Tu peux fermer cette fenêtre.</h1>');
            console.log('✅ Nouveaux tokens enregistrés dans le fichier .env !');
        } else {
            res.send('Erreur TikTok : ' + JSON.stringify(data));
        }
    } catch (err) {
        res.send("Erreur lors de l'échange de token : " + (err.response ? JSON.stringify(err.response.data) : err.message));
    }
});

app.listen(PORT, () => {
    console.log(`
==================================================`);
    console.log(`Serveur prêt ! Ouvre cette URL dans ton navigateur :`);
    console.log(`👉 http://localhost:3000/login`);
    console.log(`==================================================
`);
});