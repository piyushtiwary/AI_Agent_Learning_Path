export default function Quiz({ questions }) {
	if (!questions?.length) {
		return <p className="muted">Quiz will appear after course generation.</p>;
	}

	return (
		<section className="panel">
			<h3>Module Quiz</h3>
			{questions.map((item, index) => (
				<article key={`${item.question}-${index}`} className="quiz-item">
					<p className="quiz-question">
						{index + 1}. [{item.question_type}] {item.question}
					</p>
					{!!item.options?.length && (
						<ul>
							{item.options.map((option) => (
								<li key={option}>{option}</li>
							))}
						</ul>
					)}
					<p><strong>Answer:</strong> {item.answer}</p>
					{item.explanation && <p className="muted">{item.explanation}</p>}
				</article>
			))}
		</section>
	);
}
