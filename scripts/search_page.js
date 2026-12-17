(async () => {
  const u = new URL('/action/doSearch', location.origin);
  u.searchParams.set('SeriesKey', '15406261');
  u.searchParams.set('AllField', QUERY);
  u.searchParams.set('pageSize', '20');
  const r = await fetch(u, {credentials: 'same-origin', signal: AbortSignal.timeout(25000)});
  const d = new DOMParser().parseFromString(await r.text(), 'text/html');
  d.querySelectorAll('script,style,noscript,select').forEach(n => n.remove());
  const text = d.body.textContent.replace(/\s+/g, ' ').trim();
  return {
    url: u.href, status: r.status, title: d.title,
    total: (text.match(/([\d,]+)\s*results for/i) || [])[1],
    text,
    articles: [...d.querySelectorAll('a.publication_title')].map(a => ({
      title: a.textContent.replace(/\s+/g, ' ').trim(),
      doi: a.getAttribute('href').split('/doi/')[1],
      url: new URL(a.getAttribute('href'), location.origin).href,
    })),
  };
})()
