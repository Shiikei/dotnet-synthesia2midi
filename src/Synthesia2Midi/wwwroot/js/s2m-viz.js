// Visualisation « notes qui tombent » du MIDI produit, avec le son, via html-midi-player
// (https://github.com/cifkao/html-midi-player, Magenta.js + Tone.js). Les bibliothèques
// (~0,6 Mo) ne sont chargées qu'au premier affichage, pas à chaque ouverture de la page.
// Seul le MIDI de la conversion est lu, depuis ce serveur ; le CDN ne fournit que le code
// et les échantillons de piano.
window.s2mViz = {
    _src: "https://cdn.jsdelivr.net/combine/npm/tone@14.7.58,npm/@magenta/music@1.23.1/es6/core.js,npm/html-midi-player@1.6.0",
    _loading: null,
    _players: {},   // conteneur → élément <midi-player>

    _load: function () {
        if (window.customElements && customElements.get("midi-player")) {
            return Promise.resolve();
        }
        if (!this._loading) {
            this._loading = new Promise((resolve, reject) => {
                const s = document.createElement("script");
                s.src = this._src;
                s.async = true;
                s.onload = () => resolve();
                s.onerror = () => {
                    this._loading = null;
                    s.remove();
                    reject(new Error("Chargement de html-midi-player impossible"));
                };
                document.head.appendChild(s);
            });
        }
        return this._loading;
    },

    // Construit le lecteur et le clavier dans le conteneur. Renvoie { ok, hands } une fois
    // le MIDI chargé (hands = nombre de pistes de notes : 2 quand les mains sont séparées),
    // ou null si le conteneur n'existe pas encore.
    mount: async function (containerId, midiUrl) {
        const box = document.getElementById(containerId);
        if (!box) {
            return null;
        }
        try {
            await this._load();
        } catch (e) {
            return { ok: false, hands: 0 };
        }
        this.dispose(containerId);

        // Clavier complet de 88 touches (52 blanches) à la largeur du conteneur. Le défilement
        // vertical de la bibliothèque prend une touche blanche de plus : on la compte.
        const width = Math.max(320, box.clientWidth);
        const white = Math.floor(width / 53 * 100) / 100;
        const whiteH = Math.round(Math.min(96, Math.max(48, white * 5)));
        const config = {
            whiteNoteWidth: white,
            blackNoteWidth: Math.round(white * 0.6 * 100) / 100,
            whiteNoteHeight: whiteH,
            blackNoteHeight: Math.round(whiteH * 0.62),
            pixelsPerTimeStep: 110,   // pixels par seconde de musique
            noteSpacing: 1,
            noteRGB: "168, 71, 10",
            activeNoteRGB: "168, 71, 10",
        };

        const player = document.createElement("midi-player");
        const viz = document.createElement("midi-visualizer");
        viz.setAttribute("type", "waterfall");
        viz.config = config;
        player.setAttribute("sound-font", "");
        box.appendChild(player);
        box.appendChild(viz);
        // Liaison directe (l'attribut « visualizer » ne cherche que les éléments déjà présents).
        player.addVisualizer(viz);
        this._players[containerId] = player;

        // Un seul lecteur à la fois sur la page : la partition se met en pause.
        player.addEventListener("start", () => {
            if (window.osmdInterop && typeof window.osmdInterop.pauseAll === "function") {
                window.osmdInterop.pauseAll();
            }
        });
        // La bibliothèque n'allume que la dernière note jouée : on allume toutes celles qui
        // sonnent (accords, deux mains) et on colore les touches selon la main.
        player.addEventListener("note", () => requestAnimationFrame(() => this._paint(player, viz)));

        const loaded = new Promise((resolve) => {
            const timer = setTimeout(() => resolve(false), 30000);
            player.addEventListener("load", () => { clearTimeout(timer); resolve(true); }, { once: true });
        });
        player.src = midiUrl;
        viz.src = midiUrl;

        if (!(await loaded)) {
            return { ok: false, hands: 0 };
        }
        const ns = player.noteSequence;
        const hands = ns && ns.notes ? new Set(ns.notes.map((n) => n.instrument || 0)).size : 0;
        return { ok: true, hands: hands };
    },

    // Les classes ajoutées ici sont retirées par la bibliothèque à la note suivante
    // (elle efface tout « rect.active »), puis reposées.
    _paint: function (player, viz) {
        const ns = player.noteSequence;
        const notesSvg = viz.querySelector("svg.waterfall-notes");
        const pianoSvg = viz.querySelector("svg.waterfall-piano");
        if (!ns || !ns.notes || !notesSvg || !pianoSvg || !player.playing) {
            return;
        }
        const t = (player.currentTime || 0) + 0.01;
        ns.notes.forEach((n, i) => {
            if (n.startTime > t || n.endTime <= t) {
                return;
            }
            const hand = n.instrument === 1 ? "is-left" : "is-right";
            const rect = notesSvg.querySelector(`rect[data-index="${i}"]`);
            if (rect) {
                rect.classList.add("active");
            }
            const key = pianoSvg.querySelector(`rect[data-pitch="${n.pitch}"]`);
            if (key) {
                key.classList.add("active");
                key.classList.toggle("is-left", hand === "is-left");
                key.classList.toggle("is-right", hand === "is-right");
            }
        });
    },

    // La partition démarre : couper la visualisation.
    stopAll: function () {
        Object.values(this._players).forEach((p) => {
            try {
                if (p.playing) {
                    p.stop();
                }
            } catch (e) { }
        });
    },

    // Quitter la page ou masquer la visualisation : couper le son et vider le conteneur.
    dispose: function (containerId) {
        const player = this._players[containerId];
        if (player) {
            try {
                if (player.playing) {
                    player.stop();
                }
            } catch (e) { }
            delete this._players[containerId];
        }
        const box = document.getElementById(containerId);
        if (box) {
            box.innerHTML = "";
        }
    },
};
