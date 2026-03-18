import { getYoutubeEmbedUrl } from '../utils/contentFormatter';

export default function VideoPlayer({ links }) {
	if (!links?.length) {
		return <p className="muted">No videos available for this section yet.</p>;
	}

	const embedded = links
		.map((link) => ({ link, embedUrl: getYoutubeEmbedUrl(link) }))
		.filter((item) => item.embedUrl);

	const fallbackLinks = links.filter((link) => !getYoutubeEmbedUrl(link));

	return (
		<div className="video-stack">
			{!!embedded.length && (
				<div className="video-grid">
					{embedded.map((item) => (
						<div key={item.link} className="video-card">
							<iframe
								src={item.embedUrl}
								title={item.link}
								loading="lazy"
								allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
								allowFullScreen
							/>
						</div>
					))}
				</div>
			)}

			{!!fallbackLinks.length && (
				<div className="resource-group">
					{fallbackLinks.map((link) => (
						<a key={link} href={link} target="_blank" rel="noreferrer" className="resource-link">
							{link}
						</a>
					))}
				</div>
			)}
		</div>
	);
}
