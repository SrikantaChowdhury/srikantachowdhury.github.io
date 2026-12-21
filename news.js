// Keep the full news line and links available without JavaScript.
const narrowNews = window.matchMedia('(max-width: 899px)');
const newsItems = document.querySelectorAll('.news-item[data-headline]');
function layoutNews() {
  for (const item of newsItems) {
    if (!item.dataset.headline) continue;
    const story = item.querySelector('div');
    if (narrowNews.matches) {
      const details = document.createElement('details');
      const summary = document.createElement('summary');
      const label = document.createElement('span');
      for (const [i, text] of item.dataset.headline.split(/\*([^*]+)\*/).entries()) {
        if (i % 2) {
          const journal = document.createElement('cite');
          journal.textContent = text;
          label.append(journal);
        } else {
          label.append(text);
        }
      }
      summary.append(label);
      details.append(summary, story);
      item.replaceChildren(details);
    } else {
      item.replaceChildren(story);
    }
  }
}
layoutNews();
narrowNews.addEventListener('change', layoutNews);
