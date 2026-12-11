// Visualisation « notes qui tombent » du MIDI produit, avec le son, via html-midi-player
// (https://github.com/cifkao/html-midi-player, Magenta.js + Tone.js). Les bibliothèques
// (~0,6 Mo) ne sont chargées qu'au premier affichage, pas à chaque ouverture de la page.
// Seul le MIDI de la conversion est lu, depuis ce serveur ; le CDN ne fournit que le code
// et les échantillons de piano.
//
// Animation : la bibliothèque ne fait défiler le clavier que par sauts d'un écran et ne
// met l'affichage à jour qu'au début de chaque note (rendu saccadé). On ne lui laisse que
// le dessin initial ; le défilement et les touches allumées sont animés ici à chaque image,
// sur une horloge recalée à chaque note jouée (donc synchronisée avec le son).
window.s2mViz = {
    _src: "https://cdn.jsdelivr.net/combine/npm/tone@14.7.58,npm/@magenta/music@1.23.1/es6/core.js,npm/html-midi-player@1.6.0",
    _pps: 110,      // pixels par seconde de musique
    _loading: null,
    _states: {},    // conteneur → { player, viz, raf, ... }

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
            pixelsPerTimeStep: this._pps,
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
        // Pas de player.addVisualizer(viz) : l'animation est faite ici (voir en tête).

        const st = { player: player, viz: viz, raf: 0, ready: false, lastValue: NaN, anchorT: 0, anchorNow: 0, shown: 0, on: new Set(), keysOn: new Map() };
        this._states[containerId] = st;

        // Un seul lecteur à la fois sur la page : la partition se met en pause.
        player.addEventListener("start", () => {
            st.lastValue = NaN; // recaler l'horloge sur la position de départ
            if (window.osmdInterop && typeof window.osmdInterop.pauseAll === "function") {
                window.osmdInterop.pauseAll();
            }
        });

        const loaded = new Promise((resolve) => {
            const timer = setTimeout(() => resolve(false), 30000);
            player.addEventListener("load", () => { clearTimeout(timer); resolve(true); }, { once: true });
        });
        player.src = midiUrl;
        viz.src = midiUrl;   // dessine les notes dès le chargement, avant la lecture

        if (!(await loaded) || !(await this._waitDrawn(viz))) {
            return { ok: false, hands: 0 };
        }
        if (this._states[containerId] !== st) {
            return { ok: false, hands: 0 }; // masqué pendant le chargement
        }
        this._index(st);
        const loop = (now) => {
            if (this._states[containerId] !== st) {
                return;
            }
            this._frame(st, now);
            st.raf = requestAnimationFrame(loop);
        };
        st.raf = requestAnimationFrame(loop);

        const ns = viz.noteSequence;
        const hands = ns && ns.notes ? new Set(ns.notes.map((n) => n.instrument || 0)).size : 0;
        return { ok: true, hands: hands };
    },

    // Le visualiseur charge le MIDI de son côté : attendre que les notes soient dessinées.
    _waitDrawn: async function (viz) {
        for (let i = 0; i < 100; i++) {
            if (viz.noteSequence && viz.querySelector("svg.waterfall-notes rect.note")) {
                return true;
            }
            await new Promise((r) => setTimeout(r, 100));
        }
        return false;
    },

    // Index des notes (triées par début), des rectangles et des touches. Refait si le
    // visualiseur redessine (il le fait parfois une seconde fois juste après le chargement).
    _index: function (st) {
        const ns = st.viz.noteSequence;
        st.notesSvg = st.viz.querySelector("svg.waterfall-notes");
        if (!ns || !ns.notes || !st.notesSvg) {
            st.ready = false;
            return false;
        }
        st.scroller = st.viz.querySelector(".waterfall-notes-container");
        st.svgHeight = parseFloat(st.notesSvg.style.height) || st.notesSvg.getBoundingClientRect().height;
        st.rects = {};
        st.notesSvg.querySelectorAll("rect.note").forEach((r) => { st.rects[r.dataset.index] = r; });
        st.keys = {};
        st.viz.querySelectorAll("svg.waterfall-piano rect[data-pitch]").forEach((k) => { st.keys[k.dataset.pitch] = k; });
        st.notes = ns.notes
            .map((n, i) => ({ i: i, start: n.startTime || 0, end: n.endTime || 0, pitch: n.pitch, left: n.instrument === 1 }))
            .sort((a, b) => a.start - b.start);
        st.maxDur = st.notes.reduce((m, n) => Math.max(m, n.end - n.start), 0);
        st.on = new Set();
        st.keysOn = new Map();
        st.lastValue = NaN; // replacer le défilement sur la nouvelle copie
        st.ready = true;
        return true;
    },

    _frame: function (st, now) {
        if (!st.ready || !st.notesSvg.isConnected) {
            if (!this._index(st)) {
                return;
            }
        }
        const p = st.player;
        const playing = !!p.playing && !p.seeking;
        const value = p.currentTime;

        // Le lecteur ne met sa position à jour qu'au début de chaque note : entre deux
        // notes, on avance à la vitesse réelle à partir de la dernière position connue.
        if (value !== st.lastValue) {
            const estimate = st.anchorT + (now - st.anchorNow) / 1000;
            const jump = !playing || isNaN(st.lastValue) || Math.abs(value - estimate) > 0.3;
            st.lastValue = value;
            st.anchorT = value;
            st.anchorNow = now;
            if (jump) {
                st.shown = value;
            }
        } else if (!playing) {
            st.lastNow = now;
            if (st.on.size > 0) {
                this._paint(st, -1); // arrêt : éteindre les touches
            }
            return; // rien ne bouge : on laisse le défilement manuel tranquille
        }

        // Les recalages se font en douceur : on avance toujours, un peu plus ou un peu moins
        // vite selon l'écart, au lieu de sauter ou de s'arrêter.
        const frameDt = Math.min(0.1, Math.max(0, (now - (st.lastNow || now)) / 1000));
        st.lastNow = now;
        let t = value;
        if (playing) {
            const target = st.anchorT + (now - st.anchorNow) / 1000;
            const predicted = st.shown + frameDt;
            t = Math.max(predicted + (target - predicted) * 0.15, st.shown + frameDt * 0.5);
        }
        st.shown = t;

        // Instant t posé pile sur le haut du clavier.
        if (st.scroller) {
            st.scroller.scrollTop = st.svgHeight - t * this._pps;
        }
        this._paint(st, playing ? t : -1);
    },

    // Allume les notes qui sonnent à l'instant t (t < 0 : tout éteindre) et les touches,
    // colorées selon la main. Seuls les changements touchent au DOM.
    _paint: function (st, t) {
        const on = new Set();
        const keysOn = new Map();
        if (t >= 0) {
            const notes = st.notes;
            let lo = 0, hi = notes.length;
            while (lo < hi) {
                const mid = (lo + hi) >> 1;
                if (notes[mid].start <= t) { lo = mid + 1; } else { hi = mid; }
            }
            for (let j = lo - 1; j >= 0 && notes[j].start >= t - st.maxDur; j--) {
                const n = notes[j];
                if (n.end > t) {
                    on.add(n.i);
                    if (!keysOn.has(n.pitch) || n.left) {
                        keysOn.set(n.pitch, n.left ? "is-left" : "is-right");
                    }
                }
            }
        }
        st.on.forEach((i) => { if (!on.has(i) && st.rects[i]) { st.rects[i].classList.remove("on"); } });
        on.forEach((i) => { if (!st.on.has(i) && st.rects[i]) { st.rects[i].classList.add("on"); } });
        st.keysOn.forEach((hand, pitch) => {
            const k = st.keys[pitch];
            if (k && keysOn.get(pitch) !== hand) {
                k.classList.remove("on", "is-left", "is-right");
            }
        });
        keysOn.forEach((hand, pitch) => {
            const k = st.keys[pitch];
            if (k && st.keysOn.get(pitch) !== hand) {
                k.classList.add("on", hand);
            }
        });
        st.on = on;
        st.keysOn = keysOn;
    },

    // La partition démarre : couper la visualisation.
    stopAll: function () {
        Object.values(this._states).forEach((st) => {
            try {
                if (st.player.playing) {
                    st.player.stop();
                }
            } catch (e) { }
        });
    },

    // Quitter la page ou masquer la visualisation : couper le son et vider le conteneur.
    dispose: function (containerId) {
        const st = this._states[containerId];
        if (st) {
            delete this._states[containerId];
            cancelAnimationFrame(st.raf);
            try {
                if (st.player.playing) {
                    st.player.stop();
                }
            } catch (e) { }
        }
        const box = document.getElementById(containerId);
        if (box) {
            box.innerHTML = "";
        }
    },
};
