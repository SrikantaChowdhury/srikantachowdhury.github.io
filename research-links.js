// Preserve bookmarks from the original single research page.
function followResearchBookmark() {
  const hash = window.location.hash;
  if (/^#(theme-[123]|next-questions)$/.test(hash)) {
    window.location.replace('projects.html' + hash);
  } else if (hash === '#approach') {
    window.location.replace('approach.html');
  }
}
followResearchBookmark();
window.addEventListener('hashchange', followResearchBookmark);
