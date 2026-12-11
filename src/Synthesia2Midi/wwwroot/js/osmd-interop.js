// Interop JS pour OpenSheetMusicDisplay, + lecture audio via osmd-audio-player
// (https://github.com/jimutt/osmd-audio-player) — synthétise le son directement à partir
// de la partition rendue et anime le curseur pendant la lecture.
window.osmdInterop = {
    _instances: {},
    _players: {},
    _durations: {},
    _baseBpm: {},   // tempo écrit dans la partition
    _wholes: {},    // durée totale en rondes
    _speed: {},     // facteur de vitesse de lecture (1 = tempo écrit)
    _steps: {},     // instant (en rondes) de chaque pas du curseur de lecture
    _resuming: {},  // vrai pendant un saut en cours de lecture (pause → reprise)
    _dotnet: {},    // composant Blazor prévenu après un clic sur la partition
    _measures: {},  // [{ start, end }] en rondes, une entrée par mesure
    _loops: {},     // boucle A–B : { a, b, timer } (indices de mesure, b = null tant que la fin n'est pas choisie)
    _keys: {},      // écouteur clavier de la page
    _ahead: {},     // vrai quand le curseur affiché est un pas devant le lecteur (voir seek)

    // Rend la partition et renvoie { bpm, timeSignature, duration } pour l'en-tête de la
    // feuille et la barre de transport (null si le conteneur n'existe pas).
    // dotnetRef (facultatif) reçoit OnScoreSeek(status) après un clic sur une note.
    render: async function (containerId, musicXmlUrl, dotnetRef) {
        const container = document.getElementById(containerId);
        if (!container) {
            return null;
        }

        if (!this._instances[containerId]) {
            this._instances[containerId] = new opensheetmusicdisplay.OpenSheetMusicDisplay(container, {
                autoResize: true,
                // Notre MusicXML (MusicXmlScoreWriter) ne contient pas de ligatures : OSMD les calcule.
                autoBeam: true,
                backend: "svg",
                // Le titre est déjà posé par la feuille (ScoreSheet) au-dessus de la gravure.
                drawTitle: false,
                drawSubtitle: false,
                drawComposer: false,
                drawLyricist: false,
                drawCredits: false,
                drawPartNames: false,
                // Curseur de lecture en paper-cursor (cuivre fixe, lisible sur le blanc).
                cursorsOptions: [{ type: 0, color: "#a8470a", alpha: 0.35, follow: true }],
            });
        }

        const osmd = this._instances[containerId];
        await osmd.load(musicXmlUrl);
        osmd.render();

        if (!this._players[containerId]) {
            const created = new OsmdAudioPlayer();
            this._players[containerId] = created;
            // Chaque nouvelle note jouée : vérifier s'il faut revenir au début de la boucle.
            created.on("iteration", () => this._onIteration(containerId));
        }
        const player = this._players[containerId];
        await player.loadScore(osmd);

        this._steps[containerId] = this._stepTimes(osmd);
        this._measures[containerId] = this._measureTimes(osmd);
        this._dotnet[containerId] = dotnetRef || null;
        if (!container.dataset.s2mSeek) {
            container.dataset.s2mSeek = "1";
            container.classList.add("s2m-seekable");
            container.title = "Clic : lire à partir de cette note · Maj+clic : boucle (mesure de début, puis de fin)";
            container.addEventListener("click", (ev) => this._onScoreClick(containerId, ev));
            // Maj+clic étendrait la sélection de texte de la page : on l'empêche.
            container.addEventListener("mousedown", (ev) => { if (ev.shiftKey) { ev.preventDefault(); } });
        }
        this._bindKeys(containerId);

        return this._describe(containerId, osmd, player);
    },

    _describe: function (containerId, osmd, player) {
        try {
            const sheet = osmd.Sheet;
            const measures = (sheet && sheet.SourceMeasures) || [];
            const first = measures[0];
            const bpm = (player && player.playbackSettings && player.playbackSettings.bpm)
                || (first && first.TempoInBPM)
                || (sheet && sheet.DefaultStartTempoInBpm)
                || 0;
            const sig = first && first.ActiveTimeSignature
                ? first.ActiveTimeSignature.Numerator + "/" + first.ActiveTimeSignature.Denominator
                : null;

            // Durée en rondes de chaque mesure → secondes au tempo de lecture.
            let wholes = 0;
            for (const m of measures) {
                if (m && m.Duration && m.Duration.RealValue) {
                    wholes += m.Duration.RealValue;
                }
            }
            this._baseBpm[containerId] = bpm;
            this._wholes[containerId] = wholes;
            this._speed[containerId] = this._speed[containerId] || 1;
            if (this._speed[containerId] !== 1) {
                this._applyBpm(player, bpm * this._speed[containerId]);
            }
            const duration = bpm > 0 ? wholes * 4 * 60 / (bpm * this._speed[containerId]) : 0;
            this._durations[containerId] = duration;

            return { bpm: bpm > 0 ? Math.round(bpm) : null, timeSignature: sig, duration: duration };
        } catch (e) {
            return { bpm: null, timeSignature: null, duration: 0 };
        }
    },

    // Instant de chaque pas du curseur, parcouru comme le fait le lecteur (un pas = un
    // cursor.next()). Sert à retrouver le pas qui correspond à la note cliquée.
    _stepTimes: function (osmd) {
        const times = [];
        const cursor = osmd.cursor;
        if (!cursor) {
            return times;
        }
        cursor.reset();
        while (!cursor.Iterator.EndReached) {
            const ts = cursor.Iterator.CurrentSourceTimestamp || cursor.Iterator.currentTimeStamp;
            times.push(ts ? ts.RealValue : 0);
            cursor.next();
        }
        cursor.reset();
        return times;
    },

    _measureTimes: function (osmd) {
        const measures = (osmd.Sheet && osmd.Sheet.SourceMeasures) || [];
        return measures.map((m) => {
            const start = m.AbsoluteTimestamp ? m.AbsoluteTimestamp.RealValue : 0;
            return { start: start, end: start + (m.Duration ? m.Duration.RealValue : 0) };
        });
    },

    // Mesure (indice) qui contient l'instant donné (en rondes).
    _measureAt: function (containerId, time) {
        const measures = this._measures[containerId] || [];
        let found = 0;
        for (let i = 0; i < measures.length; i++) {
            if (measures[i].start <= time + 1e-6) {
                found = i;
            } else {
                break;
            }
        }
        return found;
    },

    _measureStartStep: function (containerId, measure) {
        const measures = this._measures[containerId] || [];
        const m = measures[Math.max(0, Math.min(measure, measures.length - 1))];
        return this._stepAt(containerId, m ? m.start : 0);
    },

    // Instant de la note sous le curseur affiché (0 à l'arrêt).
    _cursorTime: function (player) {
        if (player.state !== "PLAYING" && player.state !== "PAUSED") {
            return 0;
        }
        const it = player.cursor && player.cursor.Iterator;
        const ts = it && (it.CurrentSourceTimestamp || it.currentTimeStamp);
        return ts ? ts.RealValue : 0;
    },

    // Premier pas qui tombe à l'instant cliqué (ou juste après).
    _stepAt: function (containerId, time) {
        const times = this._steps[containerId] || [];
        for (let i = 0; i < times.length; i++) {
            if (times[i] >= time - 1e-6) {
                return i;
            }
        }
        return Math.max(0, times.length - 1);
    },

    // Clic sur la partition : on cherche la note la plus proche (OSMD), son instant, puis le pas.
    _onScoreClick: function (containerId, ev) {
        const osmd = this._instances[containerId];
        const player = this._players[containerId];
        const sheet = osmd && osmd.GraphicSheet;
        if (!sheet || !player || !player.ready) {
            return;
        }
        try {
            const svgPoint = sheet.domToSvg({ x: ev.clientX, y: ev.clientY });
            const entry = sheet.GetNearestStaffEntry(sheet.svgToOsmd(svgPoint));
            if (!entry) {
                return;
            }
            if (ev.shiftKey) {
                const source = entry.parentMeasure && entry.parentMeasure.parentSourceMeasure;
                const index = source ? osmd.Sheet.SourceMeasures.indexOf(source) : -1;
                if (index >= 0) {
                    this._loopClick(containerId, index);
                }
                return;
            }
            this.seek(containerId, this._stepAt(containerId, entry.getAbsoluteTimestamp().RealValue));
        } catch (e) {
            console.warn("Clic sur la partition ignoré :", e);
        }
    },

    // Saut à un pas. Pendant la lecture, la musique repart de là ; à l'arrêt ou en pause,
    // le curseur se place seulement (le lecteur passe en pause, Lecture reprend à cet endroit).
    // silent : ne pas prévenir Blazor (appel depuis play(), qui met déjà le transport à jour).
    seek: async function (containerId, step, silent) {
        const player = this._players[containerId];
        if (!player || !player.ready) {
            return;
        }
        this._clearLoopTimer(containerId);
        this._unAhead(containerId, player);
        const wasPlaying = player.state === "PLAYING";
        const target = Math.max(0, Math.min(step, (player.iterationSteps || 1) - 1));
        this._resuming[containerId] = wasPlaying;
        try {
            // jumpToStep(n) considère la note du pas n comme déjà jouée : le son repart au pas
            // n + 1. Pour entendre la note choisie, on saute donc au pas d'avant.
            player.jumpToStep(Math.max(0, target - 1));
            player.cursor.show();
            if (wasPlaying) {
                await player.play();
            } else if (target > 0) {
                // À l'arrêt, le curseur affiché va sur la note choisie ; play() le recule d'un pas.
                player.cursor.next();
                this._ahead[containerId] = true;
            }
        } finally {
            this._resuming[containerId] = false;
        }
        const dotnet = this._dotnet[containerId];
        if (dotnet && !silent) {
            dotnet.invokeMethodAsync("OnScoreSeek", this.status(containerId)).catch(() => { });
        }
    },

    // ← / → : début de la mesure courante (ou précédente si l'on y est déjà) / mesure suivante.
    stepMeasure: function (containerId, direction) {
        const player = this._players[containerId];
        const measures = this._measures[containerId] || [];
        if (!player || !player.ready || measures.length === 0) {
            return;
        }
        const time = this._cursorTime(player);
        const measure = this._measureAt(containerId, time);
        let target;
        if (direction < 0) {
            target = time > measures[measure].start + 1e-6 ? measure : measure - 1;
        } else {
            target = measure + 1;
            if (target >= measures.length) {
                return;
            }
        }
        this.seek(containerId, this._measureStartStep(containerId, Math.max(0, target)));
    },

    // ---- Boucle A–B (par mesures) ----

    // Maj+clic : 1er = mesure de début, 2e = mesure de fin (dans n'importe quel ordre).
    // Un Maj+clic sur une boucle déjà complète en recommence une nouvelle.
    _loopClick: function (containerId, measure) {
        let loop = this._loops[containerId];
        if (!loop || loop.b !== null) {
            this._clearLoopTimer(containerId);
            loop = { a: measure, b: null, timer: null };
            this._loops[containerId] = loop;
        } else {
            loop.b = Math.max(loop.a, measure);
            loop.a = Math.min(loop.a, measure);
            const player = this._players[containerId];
            if (player && player.state !== "PLAYING") {
                // À l'arrêt : le curseur se place au début de la boucle, prêt pour Lecture.
                this.seek(containerId, this._measureStartStep(containerId, loop.a));
            }
        }
        this._notifyLoop(containerId);
    },

    _unAhead: function (containerId, player) {
        if (this._ahead[containerId]) {
            this._ahead[containerId] = false;
            if (player && player.cursor && typeof player.cursor.previous === "function") {
                player.cursor.previous();
            }
        }
    },

    clearLoop: function (containerId) {
        this._clearLoopTimer(containerId);
        delete this._loops[containerId];
    },

    _clearLoopTimer: function (containerId) {
        const loop = this._loops[containerId];
        if (loop && loop.timer) {
            clearTimeout(loop.timer);
            loop.timer = null;
        }
    },

    _notifyLoop: function (containerId) {
        const loop = this._loops[containerId];
        const dotnet = this._dotnet[containerId];
        if (dotnet) {
            const info = loop ? { startMeasure: loop.a + 1, endMeasure: loop.b === null ? null : loop.b + 1 } : null;
            dotnet.invokeMethodAsync("OnLoopChanged", info).catch(() => { });
        }
    },

    // À chaque note jouée : si c'est la dernière de la boucle, programmer le retour au début
    // pile à la fin de la dernière mesure (durée restante au tempo de lecture actuel).
    _onIteration: function (containerId) {
        const loop = this._loops[containerId];
        const player = this._players[containerId];
        const measures = this._measures[containerId] || [];
        if (!loop || loop.b === null || !player || player.state !== "PLAYING" || !measures[loop.b]) {
            return;
        }
        const times = this._steps[containerId] || [];
        const now = this._cursorTime(player);
        const start = measures[loop.a].start;
        const end = measures[loop.b].end;
        // Lecture hors de la boucle (clic ailleurs) : on la laisse continuer normalement.
        if (now < start - 1e-6 || now >= end - 1e-6) {
            return;
        }
        const next = times.find((t) => t > now + 1e-6);
        if (next !== undefined && next < end - 1e-6) {
            return;
        }
        this._clearLoopTimer(containerId);
        const delay = Math.max(0, (end - now) * player.wholeNoteLength - 30);
        loop.timer = setTimeout(() => {
            loop.timer = null;
            const p = this._players[containerId];
            if (this._loops[containerId] === loop && loop.b !== null && p && p.state === "PLAYING") {
                this.seek(containerId, this._measureStartStep(containerId, loop.a));
            }
        }, delay);
    },

    // ---- Clavier ----

    _bindKeys: function (containerId) {
        if (this._keys[containerId]) {
            return;
        }
        const handler = (ev) => this._onKey(containerId, ev);
        this._keys[containerId] = handler;
        document.addEventListener("keydown", handler);
    },

    // Espace : lecture/pause · Échap : stop · ← → : mesure précédente/suivante.
    // Ignoré dans les champs de saisie (et Espace sur un bouton garde son rôle normal).
    _onKey: function (containerId, ev) {
        const player = this._players[containerId];
        if (!player || !player.ready || ev.defaultPrevented || ev.ctrlKey || ev.metaKey || ev.altKey) {
            return;
        }
        const target = ev.target;
        // Lecteur de la visualisation MIDI : ses propres touches (Espace, flèches de la
        // barre de position) ne doivent pas piloter la partition.
        if (target && target.closest && target.closest("midi-player, midi-visualizer")) {
            return;
        }
        const inField = target && target.closest
            && target.closest("input, textarea, select, [contenteditable=''], [contenteditable='true']");
        if (inField) {
            return;
        }
        const onControl = target && target.closest && target.closest("button, a, summary");
        const dotnet = this._dotnet[containerId];
        switch (ev.key) {
            case " ":
            case "Spacebar":
                if (onControl) {
                    return;
                }
                ev.preventDefault();
                if (!ev.repeat && dotnet) {
                    dotnet.invokeMethodAsync("OnScoreKey", "toggle").catch(() => { });
                }
                break;
            case "Escape":
                if (!ev.repeat && dotnet) {
                    dotnet.invokeMethodAsync("OnScoreKey", "stop").catch(() => { });
                }
                break;
            case "ArrowLeft":
                ev.preventDefault();
                this.stepMeasure(containerId, -1);
                break;
            case "ArrowRight":
                ev.preventDefault();
                this.stepMeasure(containerId, 1);
                break;
        }
    },

    status: function (containerId) {
        const player = this._players[containerId];
        if (!player) {
            return null;
        }
        const total = player.iterationSteps || 0;
        const current = player.currentIterationStep || 0;
        const duration = this._durations[containerId] || 0;
        return {
            state: this._resuming[containerId] ? "PLAYING" : String(player.state || "STOPPED"),
            position: total > 0 ? duration * Math.min(1, current / total) : 0,
            duration: duration,
        };
    },

    // Vitesse de lecture (facteur, ex. 1.25 = 25 % plus vite). Pendant la lecture, on met en
    // pause, on change le tempo puis on reprend au même endroit : le lecteur ne recalcule pas
    // toujours les notes déjà programmées. Renvoie { bpm, duration } pour la barre de transport.
    setSpeed: function (containerId, factor) {
        const player = this._players[containerId];
        const base = this._baseBpm[containerId] || 0;
        if (!player || !(base > 0) || !(factor > 0)) {
            return null;
        }
        this._speed[containerId] = factor;
        const bpm = base * factor;
        const wasPlaying = player.state === "PLAYING";
        if (wasPlaying) {
            player.pause();
        }
        this._applyBpm(player, bpm);
        if (wasPlaying) {
            player.play();
        }
        const duration = (this._wholes[containerId] || 0) * 4 * 60 / bpm;
        this._durations[containerId] = duration;
        return { bpm: Math.round(bpm), duration: duration };
    },

    _applyBpm: function (player, bpm) {
        if (typeof player.setBpm === "function") {
            player.setBpm(bpm);
        } else if (player.playbackSettings) {
            player.playbackSettings.bpm = bpm;
        }
    },

    play: function (containerId) {
        const player = this._players[containerId];
        if (!player || !(player.state === "STOPPED" || player.state === "PAUSED")) {
            return;
        }
        // Boucle active et curseur en dehors : on démarre au début de la boucle.
        const loop = this._loops[containerId];
        const measures = this._measures[containerId] || [];
        if (loop && loop.b !== null && measures[loop.b]) {
            const time = this._cursorTime(player);
            if (player.state === "STOPPED" || time < measures[loop.a].start - 1e-6 || time >= measures[loop.b].end - 1e-6) {
                this.seek(containerId, this._measureStartStep(containerId, loop.a), true);
            }
        }
        this._unAhead(containerId, player);
        // Un seul lecteur à la fois : couper la visualisation MIDI (s2m-viz.js).
        if (window.s2mViz) {
            window.s2mViz.stopAll();
        }
        player.play();
    },

    // Un autre lecteur de la page démarre (visualisation MIDI) : mettre la partition en
    // pause et prévenir Blazor pour que le transport l'affiche.
    pauseAll: function () {
        Object.keys(this._players).forEach((containerId) => {
            const player = this._players[containerId];
            if (!player || player.state !== "PLAYING") {
                return;
            }
            this.pause(containerId);
            const dotnet = this._dotnet[containerId];
            if (dotnet) {
                dotnet.invokeMethodAsync("OnScoreSeek", this.status(containerId)).catch(() => { });
            }
        });
    },

    pause: function (containerId) {
        const player = this._players[containerId];
        this._clearLoopTimer(containerId);
        if (player && player.state === "PLAYING") {
            player.pause();
        }
    },

    stop: function (containerId) {
        this._clearLoopTimer(containerId);
        this._ahead[containerId] = false;
        const player = this._players[containerId];
        if (player && (player.state === "PLAYING" || player.state === "PAUSED")) {
            player.stop();
        }
    },

    // Appelé quand on quitte la page : couper le son et oublier l'instance.
    dispose: function (containerId) {
        this.stop(containerId);
        delete this._players[containerId];
        delete this._instances[containerId];
        delete this._durations[containerId];
        delete this._baseBpm[containerId];
        delete this._wholes[containerId];
        delete this._speed[containerId];
        delete this._steps[containerId];
        delete this._resuming[containerId];
        delete this._dotnet[containerId];
        delete this._measures[containerId];
        delete this._ahead[containerId];
        delete this._loops[containerId];
        if (this._keys[containerId]) {
            document.removeEventListener("keydown", this._keys[containerId]);
            delete this._keys[containerId];
        }
    },
};
