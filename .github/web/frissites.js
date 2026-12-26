// Gondoskodik róla, hogy mindig a legfrissebb változat induljon, ne egy korábban
// eltárolt régi. A build.sh teszi az oldal elejére, a FAJLOK helyére a fájlok
// ujjlenyomata kerül: ha egy fájl változik, új címet kap, és újra letöltődik.
(function () {
	const FAJLOK = __FAJLOK__;
	const VERZIO = FAJLOK.verzio;

	const eredetiFetch = window.fetch.bind(window);
	window.fetch = function (cim, beallitas) {
		if (typeof cim === 'string' && FAJLOK[cim]) {
			cim += '?v=' + FAJLOK[cim];
		}
		return eredetiFetch(cim, beallitas);
	};

	function legfrissebb() {
		return eredetiFetch('verzio.json', { cache: 'no-store' })
			.then((valasz) => (valasz.ok ? valasz.json() : null))
			.then((adat) => (adat && adat.verzio) || VERZIO)
			.catch(() => VERZIO); // nincs net: marad, ami van
	}

	function betolt(verzio) {
		const cim = new URL(window.location.href);
		cim.searchParams.set('v', verzio);
		window.location.replace(cim.href);
	}

	// Induláskor: ha a böngésző régi oldalt vett elő, rögtön az újat tölti be.
	// Ha már ezt a változatot kértük, nem próbálja újra (ne ragadjon körbe).
	legfrissebb().then((verzio) => {
		const kert = new URL(window.location.href).searchParams.get('v');
		if (verzio !== VERZIO && verzio !== kert) {
			betolt(verzio);
		}
	});

	// Nyitva hagyott lapnál nem szakítja meg a játékot, csak egy gombot mutat.
	document.addEventListener('visibilitychange', () => {
		if (document.visibilityState !== 'visible' || document.getElementById('uj-valtozat')) {
			return;
		}
		legfrissebb().then((verzio) => {
			if (verzio === VERZIO || document.getElementById('uj-valtozat')) {
				return;
			}
			const gomb = document.createElement('button');
			gomb.id = 'uj-valtozat';
			gomb.textContent = 'Új változat érhető el. Frissítés';
			gomb.style.cssText = 'position:fixed;left:50%;top:72px;transform:translateX(-50%);z-index:10;'
				+ 'padding:12px 16px;border:3px solid #3a2430;border-radius:4px;background:#f0a040;'
				+ 'color:#2a1820;font:bold 15px sans-serif;white-space:nowrap';
			gomb.addEventListener('click', () => betolt(verzio));
			document.body.appendChild(gomb);
		});
	});
}());
