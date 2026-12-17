"""Search Oxford journals with compact combinations of the requested clusters."""
import json
from urllib.parse import urlencode
import archive_search as search

search.BROWSER[2] = 'forms_oup'
QUERIES = [('A AND C','alpha AND "mutual fund"'),
           ('B AND C','("manager skill" OR "stock picking") AND "mutual fund"'),
           ('A AND D','alpha AND ("hedge fund" OR "bond fund")'),
           ('C AND E','"mutual fund" AND (herding OR sentiment)'),
           ('B AND D','"market timing" AND ("equity fund" OR "hedge fund")'),
           ('C AND D','"active management" AND (ESG OR "fixed income")'),
           ('A AND E','alpha AND ("machine learning" OR "text analysis")')]
SCRIPT = r"""
(async () => {
    const response = await fetch(TARGET, {signal: AbortSignal.timeout(16000)});
    const page = new DOMParser().parseFromString(await response.text(),'text/html');
    const section = page.querySelector('#searchResultsPage');
    const text = section?.textContent.replace(/\s+/g,' ') || '';
    const count = text.match(/\b[\d,]+\s*[-–]\s*[\d,]+\s+of\s+([\d,]+)/i);
    const articles = [...page.querySelectorAll('.sr-list')].flatMap(card => {
        const link = card.querySelector('a.at-sr-article-title-link');
        const doi = card.querySelector('a[href*="doi-org"],a[href*="doi.org"]');
        return link ? [{title:link.textContent.trim(),
                       doi:doi?.getAttribute('href').match(/10\.\d{4,9}\/[^?#]+/)?.[0],
                       url:new URL(link.getAttribute('href'), response.url).href}] : [];
    });
    return {url:response.url,http:response.status,title:page.title,
            total:count?.[1] || (/No results found/.test(text) ? '0' : null),articles};
})()
"""
search.switch('academic-oup-com')
for journal, slug in [('Review of Financial Studies','rfs'),('Review of Finance','rof'),
                      ('Review of Asset Pricing Studies','raps')]:
    for clusters, query in QUERIES:
        if (old := search.already(journal, query)) and not old.get('error'):
            continue
        record = dict(journal=journal, provider='Oxford Academic', clusters=clusters,
                      query=query, window='Alle Jahrgänge; Fokus ab 2000', page_limit=20)
        try:
            result = search.browser_eval(SCRIPT.replace('TARGET',json.dumps(
                f'/{slug}/search-results?' + urlencode({'q':query}))))
            result['articles'] = [a for a in result['articles'] if f'/{slug}/article/' in a['url']]
            record.update(result, returned=len(result['articles']))
            if result['http'] != 200 or result.get('total') is None:
                record['error'] = 'Ergebniszahl nicht bestätigt'
        except Exception as exc:
            record.update(error=str(exc))
        search.save_record(record)
