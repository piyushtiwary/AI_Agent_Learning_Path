import { parseStructuredString } from '../utils/contentFormatter';

function normalizeSnippet(snippet) {
	const parsed = parseStructuredString(snippet);

	if (typeof parsed === 'string') {
		return { language: 'Code', code: parsed };
	}

	if (parsed && typeof parsed === 'object' && !Array.isArray(parsed)) {
		const language = parsed.language ? String(parsed.language) : 'Code';
		const code = parsed.code == null ? '' : String(parsed.code);
		return { language, code };
	}

	return { language: 'Code', code: '' };
}

export default function CodeBlock({ snippets }) {
	if (!snippets?.length) {
		return <p className="muted">No code snippets generated for this section.</p>;
	}

	return (
		<div className="code-list">
			{snippets.map((snippet, index) => (
				(() => {
					const normalized = normalizeSnippet(snippet);
					if (!normalized.code.trim()) {
						return (
							<p key={`snippet-empty-${index}`} className="muted">
								No runnable code snippet for this section.
							</p>
						);
					}
					return (
						<div key={`snippet-${index}`}>
							<p className="code-language-label">{normalized.language}</p>
							<pre className="code-block">
								<code>{normalized.code}</code>
							</pre>
						</div>
					);
				})()
			))}
		</div>
	);
}
