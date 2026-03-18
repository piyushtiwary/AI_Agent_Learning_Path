function toJsonLike(input) {
	if (typeof input !== 'string') {
		return null;
	}

	const trimmed = input.trim();
	if (!(trimmed.startsWith('{') || trimmed.startsWith('['))) {
		return null;
	}

	const jsonCandidate = trimmed
		.replace(/\bNone\b/g, 'null')
		.replace(/\bTrue\b/g, 'true')
		.replace(/\bFalse\b/g, 'false')
		.replace(/'/g, '"');

	return jsonCandidate;
}

export function parseStructuredString(value) {
	if (typeof value !== 'string') {
		return value;
	}

	const trimmed = value.trim();
	if (!trimmed) {
		return '';
	}

	try {
		return JSON.parse(trimmed);
	} catch {
		const candidate = toJsonLike(trimmed);
		if (!candidate) {
			return trimmed;
		}
		try {
			return JSON.parse(candidate);
		} catch {
			return trimmed;
		}
	}
}

export function normalizeModuleTitle(title) {
	if (!title) {
		return title;
	}

	return title.replace(
		/^Module\s+(\d+)\s*:\s*Module\s+\1\s*:\s*/i,
		(_, moduleNum) => `Module ${moduleNum}: `
	);
}

export function getYoutubeEmbedUrl(link) {
	if (!link || typeof link !== 'string') {
		return '';
	}

	try {
		const url = new URL(link);
		const host = url.hostname.replace('www.', '');

		if (host === 'youtube.com' || host === 'm.youtube.com') {
			const watchId = url.searchParams.get('v');
			if (watchId) {
				return `https://www.youtube.com/embed/${watchId}`;
			}

			const shortPath = url.pathname.match(/^\/shorts\/([^/?#]+)/);
			if (shortPath?.[1]) {
				return `https://www.youtube.com/embed/${shortPath[1]}`;
			}
		}

		if (host === 'youtu.be') {
			const id = url.pathname.replace('/', '').trim();
			if (id) {
				return `https://www.youtube.com/embed/${id}`;
			}
		}
	} catch {
		return '';
	}

	return '';
}
