import CodeBlock from './CodeBlock';
import VideoPlayer from './VideoPlayer';
import { normalizeModuleTitle, parseStructuredString } from '../utils/contentFormatter';

function renderStructuredContent(value, keyPrefix = 'content') {
	const parsed = parseStructuredString(value);

	if (parsed == null || parsed === '') {
		return <p className="muted">No content available.</p>;
	}

	if (typeof parsed === 'string') {
		return <p>{parsed}</p>;
	}

	if (Array.isArray(parsed)) {
		return (
			<ul>
				{parsed.map((item, idx) => (
					<li key={`${keyPrefix}-${idx}`}>{typeof item === 'string' ? item : JSON.stringify(item)}</li>
				))}
			</ul>
		);
	}

	return (
		<div className="structured-block">
			{Object.entries(parsed).map(([key, item]) => (
				<div key={`${keyPrefix}-${key}`} className="structured-row">
					<p className="structured-key">{key}</p>
					{Array.isArray(item) ? (
						<ul>
							{item.map((entry, idx) => (
								<li key={`${keyPrefix}-${key}-${idx}`}>{String(entry)}</li>
							))}
						</ul>
					) : (
						<p>{item == null ? 'N/A' : String(item)}</p>
					)}
				</div>
			))}
		</div>
	);
}

export default function CourseSection({ section }) {
	if (!section) {
		return (
			<section className="panel">
				<p className="muted">Select a module to view details.</p>
			</section>
		);
	}

	return (
		<section className="panel">
			<h2>{normalizeModuleTitle(section.title)}</h2>
			{renderStructuredContent(section.explanation, 'explanation')}

			<h3>Examples</h3>
			{section.examples?.length ? (
				<div className="stack-list">
					{section.examples.map((example, index) => (
						<div key={`example-${index}`} className="soft-card">
							{renderStructuredContent(example, `example-${index}`)}
						</div>
					))}
				</div>
			) : (
				<p className="muted">No examples generated for this section.</p>
			)}

			<h3>Code Snippets</h3>
			<CodeBlock snippets={section.code_snippets} />

			<h3>Practice Questions</h3>
			{section.practice_questions?.length ? (
				<div className="stack-list">
					{section.practice_questions.map((question, index) => (
						<div key={`practice-${index}`} className="soft-card">
							{renderStructuredContent(question, `practice-${index}`)}
						</div>
					))}
				</div>
			) : (
				<p className="muted">No practice questions available.</p>
			)}

			<h3>YouTube Lectures</h3>
			<VideoPlayer links={section.resources.videos} />

			<h3>Further Reading</h3>
			<div className="resource-group">
				{section.resources.articles.map((link) => (
					<a key={link} href={link} target="_blank" rel="noreferrer" className="resource-link">
						{link}
					</a>
				))}
			</div>
		</section>
	);
}
