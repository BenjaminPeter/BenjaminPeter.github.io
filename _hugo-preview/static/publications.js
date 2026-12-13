const filter = document.querySelector('#publication-filter');
const search = document.querySelector('#paper-search');
const count = document.querySelector('#paper-count');
const papers = Array.from(document.querySelectorAll('#paper-list li'));

function updateResults() {
  const query = search.value.toLocaleLowerCase().trim();
  let visible = 0;

  for (const paper of papers) {
    const citation = paper.textContent.toLocaleLowerCase().replace(/\s+/g, ' ');
    paper.hidden = !citation.includes(query);
    visible += Number(!paper.hidden);
  }

  count.textContent = visible === papers.length
    ? `${visible} publications`
    : `${visible} of ${papers.length} publications`;
}

search.addEventListener('input', updateResults);
filter.hidden = false;
updateResults();
