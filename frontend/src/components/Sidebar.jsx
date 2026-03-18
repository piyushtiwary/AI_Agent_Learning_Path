export default function Sidebar({ sections, activeSectionId, onSelectSection }) {
	return (
		<aside className="sidebar">
			<h2 className="sidebar-title">Modules</h2>
			<nav>
				{sections.map((section) => (
					<button
						key={section.id}
						className={section.id === activeSectionId ? 'sidebar-item active' : 'sidebar-item'}
						onClick={() => onSelectSection(section.id)}
					>
						{section.title}
					</button>
				))}
			</nav>
		</aside>
	);
}
