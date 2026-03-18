const API_BASE = 'http://127.0.0.1:8000/api';

export async function generateCourse(payload) {
	const response = await fetch(`${API_BASE}/generate-course`, {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify(payload),
	});

	if (!response.ok) {
		throw new Error(`Failed to generate course: ${response.status}`);
	}

	return response.json();
}
