import { useMemo, useState } from 'react';

import CourseSection from '../components/CourseSection';
import Quiz from '../components/Quiz';
import Sidebar from '../components/Sidebar';
import { generateCourse } from '../services/api';

const initialForm = {
	topic: 'Gradient Descent',
	level: 'Beginner',
	goal: 'Machine Learning',
};

export default function CoursePage() {
	const [formState, setFormState] = useState(initialForm);
	const [course, setCourse] = useState(null);
	const [activeSectionId, setActiveSectionId] = useState('');
	const [loading, setLoading] = useState(false);
	const [error, setError] = useState('');

	const activeSection = useMemo(() => {
		if (!course?.sections?.length) {
			return null;
		}
		return course.sections.find((section) => section.id === activeSectionId) || course.sections[0];
	}, [course, activeSectionId]);

	async function handleSubmit(event) {
		event.preventDefault();
		setLoading(true);
		setError('');

		try {
			const result = await generateCourse(formState);
			setCourse(result);
			setActiveSectionId(result.sections?.[0]?.id || '');
		} catch (submitError) {
			setError(submitError.message || 'Failed to generate course.');
		} finally {
			setLoading(false);
		}
	}

	return (
		<main className="app-shell">
			<header className="hero">
				<h1>AI Learning Path Generator</h1>
				<p>Build structured courses from any technical topic using a multi-agent pipeline.</p>
			</header>

			<section className="input-panel panel">
				<form className="course-form" onSubmit={handleSubmit}>
					<label>
						Topic
						<input
							value={formState.topic}
							onChange={(event) => setFormState((prev) => ({ ...prev, topic: event.target.value }))}
							required
						/>
					</label>

					<label>
						Level
						<select
							value={formState.level}
							onChange={(event) => setFormState((prev) => ({ ...prev, level: event.target.value }))}
						>
							<option>Beginner</option>
							<option>Intermediate</option>
							<option>Advanced</option>
						</select>
					</label>

					<label>
						Goal
						<input
							value={formState.goal}
							onChange={(event) => setFormState((prev) => ({ ...prev, goal: event.target.value }))}
							required
						/>
					</label>

					<button type="submit" disabled={loading}>
						{loading ? 'Generating...' : 'Generate Course'}
					</button>
				</form>
				{error && <p className="error-text">{error}</p>}
			</section>

			<section className="layout-grid">
				<Sidebar
					sections={course?.sections || []}
					activeSectionId={activeSectionId}
					onSelectSection={setActiveSectionId}
				/>
				<div className="content-column">
					<CourseSection section={activeSection} />
					<Quiz questions={course?.quiz || []} />
				</div>
			</section>
		</main>
	);
}
