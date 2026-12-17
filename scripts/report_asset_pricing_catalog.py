"""Build the combined verified-PDF bibliography and summarize catalog coverage."""
from collections import Counter
import re
import unicodedata

from archive_open_access import sha
from build_asset_pricing_catalog import OUT, ARCHIVE, csv_rows, save
from fetch_asset_pricing_metadata import ROOT

def bib_escape(value):
    return re.sub(r'([&%$#_{}])', r'\\\1', value or '')


def citation(row, name):
    parts = dict(title=row['Titel'], author=row['Autoren'].replace(' | ', ' and '), year=row['Jahr'],
                 journal=row['Zeitschrift_laut_DOI'] or row['Journal'], volume=row['Band'],
                 number=row['Heft'], pages=re.sub(r'[-–]+', '--', row['Seiten_Artikelnummer']),
                 doi=row['DOI'], url=row['DOI_Link'], file=row['PDF_Pfad'], note=row['Fassung'])
    return '@article{'+name+',\n'+',\n'.join(
        f'  {k} = {{{v if k in {"file","doi","url"} else bib_escape(v)}}}'
        for k,v in parts.items() if v)+'\n}\n'


def main():
    catalog = csv_rows(OUT/'Paper_Datenbank.csv')
    coverage = csv_rows(OUT/'Journalabdeckung.csv')
    original = csv_rows(ARCHIVE/'Download_Protokoll.csv')
    added = csv_rows(OUT/'Volltext_Protokoll.csv')
    evidence = {r['DOI']:r['SHA256'] for r in [*original,*added] if r['SHA256']}
    old_dois = {r['DOI'] for r in original}
    assert len(catalog) == len({r['DOI'] for r in catalog})
    assert set(old_dois).issubset({r['DOI'] for r in catalog})
    pdfs=[r for r in catalog if r['PDF_Pfad']]
    assert len(pdfs) == len(evidence) <= 200
    assert len(pdfs) == len(set(evidence.values())) == len({r['PDF_Pfad'] for r in pdfs})
    assert all(sha((ARCHIVE/r['PDF_Pfad']).read_bytes()) == evidence[r['DOI']] for r in pdfs)
    citations=[]
    for i,row in enumerate(pdfs,1):
        names=unicodedata.normalize('NFKD', row['Autoren']).encode('ascii','ignore').decode()
        author=names.split(' | ')[0].split()
        surname=re.sub(r'[^A-Za-z0-9]', '',author[-1]) if author else 'Artikel'
        citations.append(citation(row, f'{surname}{row["Jahr"]}_{i}'))
    (OUT/'Volltexte_Gesamt.bib').write_text('\n'.join(citations),encoding='utf-8')
    (OUT/'Pruefsummen_Alle_Volltexte.sha256').write_text(''.join(
        f'{evidence[r["DOI"]]}  {r["PDF_Pfad"]}\n' for r in pdfs),encoding='utf-8')
    exact=[r for r in catalog if r['Asset_Pricing_im_Titel'] or r['Asset_Pricing_im_Abstract']]
    save(OUT/'Asset_Pricing_Wortgruppe.csv',exact)
    references=csv_rows(OUT/'Referenzarbeiten_Metadaten.csv')
    outcomes=Counter(r['Status'] for r in added)
    roh=sum(int(row['Eindeutige_DOIs'])-int(row['DOI_schon_anderer_Reihe_zugeordnet']) for row in coverage)
    crossref_abstracts=sum(int(row['Mit_Abstract']) for row in coverage)
    no_abstract=sum(int(row['Mit_Abstract'])==0 for row in coverage)
    cursor=sum(row['Status']=='Cursor vollständig' for row in coverage)
    asset_counts=Counter(r['Assetklassen'].split(' | ')[0] or 'Allgemein' for r in added if r['Status']=='Erfolg')
    buckets='\n'.join(f'| {k} | {v} |' for k,v in asset_counts.most_common())
    exact_jf=sum(r['Journal']=='Journal of Finance' for r in exact)
    note=f"""# Paper-Datenbank zu Anlagestrategien und Asset Pricing

Der Gesamtkatalog umfasst **{len(catalog):,} bibliografische Einträge**. Darin sind die {len(original)} Titel der bisherigen Fondsmanagement-Auswahl enthalten. Die übrigen {len(catalog)-len(original):,} Einträge wurden mit der erweiterten thematischen Suche oder der gezielten Auswahl von Referenzarbeiten erfasst.

- [Gesamtkatalog als CSV](Paper_Datenbank.csv)
- [Exakte Wortgruppe Asset Pricing](Asset_Pricing_Wortgruppe.csv)
- [Suchmuster für Anlagestrategien, Anomalien und Marktverhalten](Suchmuster.csv)
- [Rechercheabdeckung nach Journal](Journalabdeckung.csv)
- [Ergänzungen der FernUni-Journalinventur](Journal_Ergaenzungen.csv)
- [Gezielt ausgewählte Referenzarbeiten](Referenzarbeiten_Metadaten.csv)
- [Primärquellen und Recherchegrundlagen](Recherchegrundlagen.md)

## Reichweite der Suche

Für {cursor} von {len(coverage)} Journalreihen wurden alle vom Crossref-Cursor gemeldeten Zeitschriftenartikel ab 2000 bis {coverage[0]['Bis']} abgerufen. Das ergibt {roh:,} DOI-Datensätze vor der thematischen Vorauswahl. Bei {crossref_abstracts:,} Datensätzen war ein Abstract in den abgerufenen Metadaten enthalten. Bei {no_abstract} Reihen stand für diese Suche nur der Titel zur Verfügung. OpenAlex und Semantic Scholar antworteten beim Test zur Abstract-Ergänzung mit HTTP 429. Beiträge mit abweichender Terminologie und fehlenden Abstracts können daher fehlen. [Crossref REST API](https://www.crossref.org/documentation/retrieve-metadata/rest-api)

Die thematischen Felder trennen Signale in Titel und Abstract. Die Vorauswahl enthält auch Treffer, deren fachliche Relevanz noch zu sichten ist. Die **{len(references)} Referenzarbeiten** wurden gezielt anhand des Sachbezugs ausgewählt. Darunter sind Grundlagen vor 2000 und eine methodische Referenz mit öffentlich bereitgestelltem Working Paper außerhalb der lizenzierten Journalreihen. Die exakte Wortgruppe „Asset Pricing“ einschließlich „Asset-Pricing“ ist bei {len(exact):,} Katalogeinträgen belegt, davon {exact_jf} im *Journal of Finance*.

## Volltexte

{outcomes['Erfolg']} neu beschaffte öffentliche Fassungen ergänzen die {len(pdfs)-outcomes['Erfolg']} vorhandenen PDFs. Der gemeinsame Bestand umfasst **{len(pdfs)} geprüfte PDFs**. Für {outcomes['Einzelabruf offen']} priorisierte neue Titel wurde über die geprüften Quellen kein verifizierter Volltext gefunden. Ihr Einzelabruf bleibt offen. Für die übrigen Katalogeinträge ist die Einzelprüfung noch offen. Die Obergrenze von 200 bezog sich in diesem Lauf auf den gemeinsamen PDF-Bestand.

- [Download-Protokoll der Erweiterung](Volltext_Protokoll.csv)
- [Offene Einzelbeschaffung aus der erweiterten Auswahl](Volltext_Offen.csv)
- [BibTeX für alle archivierten Volltexte](Volltexte_Gesamt.bib)
- [Prüfsummen für beide PDF-Bestände](Pruefsummen_Alle_Volltexte.sha256)

Jede PDF ist über DOI, Dateipfad, Fassung und Prüfsumme nachgewiesen. Die Pfade in den CSV-Dateien und der BibTeX-Datei beziehen sich auf den Ordner `ActiveManagement_Literatur`. Die PDFs der Erweiterung liegen in `Asset_Pricing_Volltexte`. Die FernUni-EZB liefert die Lizenzangaben auf Journalebene. Die Beschaffung nutzte öffentliche Repositorien, Autorenseiten und Forschungsunterlagen. Die FernUni untersagt automatisierte Downloads lizenzierter digitaler Medien. [Nutzungsbedingungen der FernUni](https://www.fernuni-hagen.de/bibliothek/einrichtung/regeln.shtml#nutzungsbedingungen) · [NBER-Metadatensatz](https://www.nber.org/research/data/nber-working-papers-and-chapters-metadata)

| Primäre Zuordnung neu beschaffter PDFs | Anzahl |
| --- | ---: |
{buckets}
"""
    note=re.sub(r'(?<=\d),(?=\d{3}\b)', '.', note)
    (OUT/'Bericht_Asset_Pricing.md').write_text(note,encoding='utf-8')
    readme=ROOT/'README.md'
    current=readme.read_text()
    section='''

## Anlagestrategien und Asset Pricing

Der Gesamtkatalog führt den bestehenden Bestand und die erweiterte Recherche zu Anlagestrategien, Renditetreibern, Marktverhalten und Anomalien zusammen.

- [Gesamtkatalog als CSV](ActiveManagement_Literatur/Recherche/Asset_Pricing/Paper_Datenbank.csv)
- [Archivbericht mit Ergebnissen, Quellen und Volltextlinks](ActiveManagement_Literatur/Recherche/Asset_Pricing/Bericht_Asset_Pricing.md)
- [Nachvollziehbarer Pilotlauf für das Journal of Finance](ActiveManagement_Literatur/Recherche/Asset_Pricing/JF_Suchlaeufe.csv)
'''
    readme.write_text(current.split('\n\n## Anlagestrategien und Asset Pricing')[0].rstrip()+section,encoding='utf-8')
    print('Katalog',len(catalog),'Geprüfte Journal-DOIs',roh,'Erfasste Journals',cursor,
          'Exakt Asset Pricing',len(exact),'JF',exact_jf,'Abstracts im geprüften Rohbestand',crossref_abstracts,
          'PDF',len(pdfs),'Neue PDF',outcomes['Erfolg'],'Offen in Auswahl',outcomes['Einzelabruf offen'])


if __name__=='__main__':
    main()
