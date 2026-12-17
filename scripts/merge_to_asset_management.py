#!/usr/bin/env python3
"""Legt ActiveManagement_Literatur und AssetPricing_Literatur unter
AssetManagement_Literatur in einer gemeinsamen thematischen Clusterstruktur zusammen.

- Die 107 Assetklassen-Volltexte (Asset_Pricing_Volltexte) werden einzeln
  thematisch einsortiert (Zuordnung unten, validiert gegen den Bestand).
- Die bestehenden Cluster werden als Bloecke in die neuen Kategorien verschoben.
- Recherche/, Auswahl/, Test_JF/, 00_JournalInventur/, 99_NichtBeschaffbar/
  ziehen mit; die Archiv-Metadaten beider Herkunftsarchive landen getrennt
  unter Archiv_Metadaten/.
- Pfade in Metadaten.csv, Archiv.bib, Download_Protokoll.csv,
  Pruefsummen*.sha256 und allen Berichten werden auf die neue Struktur
  umgeschrieben.

Aufruf:  python3 scripts/merge_to_asset_management.py --dry-run   (Standard)
         python3 scripts/merge_to_asset_management.py --run
"""

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AM = ROOT / "ActiveManagement_Literatur"
AP = ROOT / "AssetPricing_Literatur"
NEW = ROOT / "AssetManagement_Literatur"
VOLL = AM / "Asset_Pricing_Volltexte"

# ---------------------------------------------------------------------------
# Ziellstruktur
KATEGORIEN = [
    "01_Theorie_SDF",
    "02_EquityPremium_Risikopraemien",
    "03_Faktoren_Anomalien",
    "04_Zins_TermStructure_Anleihen",
    "05_Marktfrictions_Heterogen",
    "06_Anlagestrategien_Momentum_Carry",
    "07_Bewertung_Investition_Immobilien",
    "08_Methodik_Oekonometrie",
    "09_Fonds_Skill_Timing_Alpha",
    "10_PerformanceEvaluation_Attribution",
    "11_FundFlows_Anlegerverhalten",
    "12_Behavioral_Biases_Sentiment",
    "13_FixedIncome_Fonds_Liquiditaet",
    "14_HedgeFunds_PrivateEquity_Alternative",
    "15_ESG_ActiveOwnership",
    "16_ML_AI_Portfolio",
]

# ---------------------------------------------------------------------------
# 1) Per-Datei-Zuordnung der 107 Assetklassen-Volltexte.
#    Form: Kategorie -> {Assetklasse: [Dateien]}
VOLLTEXTE_ZUORDNUNG = {
    "01_Theorie_SDF": {
        "Aktien": [
            "2000_Campbell_Asset_Pricing_at_the_Millennium.pdf",
            "2016_ALBUQUERQUE_Valuation_Risk_and_Asset_Pricing.pdf",
            "2017_CONSTANTINIDES_Asset_Pricing_with_Countercyclical_H.pdf",
            "2021_Nagel_Asset_Pricing_with_Fading_Memory.pdf",
        ],
        "Allgemein": [
            "2000_MacKinlay_Asset_Pricing_Models_Implications_for_Exp.pdf",
            "2015_Barberis_X_CAPM_An_extrapolative_capital_asset_pric.pdf",
            "2016_Berk_Assessing_asset_pricing_models_using_revealed.pdf",
            "2016_DewBecker_Asset_Pricing_in_the_Frequency_Domain_The.pdf",
            "2018_BARILLAS_Comparing_Asset_Pricing_Models.pdf",
            "2021_Ai_Asset_Pricing_With_Endogenously_Uninsurable_Tail.pdf",
            "2024_CHEN_Measuring_Dark_Matter_in_Asset_Pricing_Models.pdf",
            "2025_AitSahalia_When_uncertainty_and_volatility_are_disc.pdf",
            "2025_Hirshleifer_Index_Investing_and_Asset_Pricing_Under.pdf",
        ],
        "Krypto": [
            "2019_Schilling_Some_simple_bitcoin_economics.pdf",
            "2020_Cong_Tokenomics_Dynamic_Adoption_and_Valuation.pdf",
            "2023_Sockin_A_Model_of_Cryptocurrencies.pdf",
        ],
        "Immobilien": [
            "2007_Piazzesi_Housing_consumption_and_asset_pricing.pdf",
        ],
    },
    "03_Faktoren_Anomalien": {
        "Aktien": [
            "1973_Fama_Risk_Return_and_Equilibrium_Empirical_Tests.pdf",
            "1993_JEGADEESH_Returns_to_Buying_Winners_and_Selling_Los.pdf",
            "2006_ANG_The_CrossSection_of_Volatility_and_Expected_Ret.pdf",
            "2006_LO_Trading_Volume_Implications_of_an_Intertemporal.pdf",
            "2007_BOUDOUKH_On_the_Importance_of_Measuring_Payout_Yiel.pdf",
            "2011_Bali_Maxing_out_Stocks_as_lotteries_and_the_cross_s.pdf",
            "2013_NovyMarx_The_other_side_of_value_The_gross_profitab.pdf",
            "2014_Asness_Fact_Fiction_and_Momentum_Investing.pdf",
            "2015_Fama_A_five_factor_asset_pricing_model.pdf",
            "2016_Daniel_Momentum_crashes.pdf",
            "2018_ENGELBERG_Anomalies_and_News.pdf",
            "2018_Hou_Replicating_Anomalies.pdf",
            "2019_LETTAU_Capital_Share_Risk_in_U_S_Asset_Pricing.pdf",
            "2020_Engle_Hedging_Climate_Change_News.pdf",
            "2022_Chen_Open_Source_Cross_Sectional_Asset_Pricing.pdf",
            "2022_EHSANI_Factor_Momentum_and_the_Momentum_Factor.pdf",
            "2023_JENSEN_Is_There_a_Replication_Crisis_in_Finance.pdf",
            "2024_Bartram_Book_to_Market_Mispricing_and_the_Cross_Sec.pdf",
        ],
        "Allgemein": [
            "2016_Herskovic_The_common_factor_in_idiosyncratic_volati.pdf",
        ],
        "Krypto": [
            "2020_Liu_Risks_and_Returns_of_Cryptocurrency.pdf",
            "2022_LIU_Common_Risk_Factors_in_Cryptocurrency.pdf",
        ],
    },
    "04_Zins_TermStructure_Anleihen": {
        "Anleihen_Kredit": [
            "2004_BRANDT_Price_Discovery_in_the_U_S_Treasury_Market_T.pdf",
            "2005_Cochrane_Bond_Risk_Premia.pdf",
            "2009_Ludvigson_Macro_Factors_in_Bond_Risk_Premia.pdf",
            "2010_Goyenko_The_Term_Structure_of_Bond_Market_Liquidity.pdf",
            "2011_BAO_The_Illiquidity_of_Corporate_Bonds.pdf",
            "2012_Burger_Emerging_Local_Currency_Bond_Markets.pdf",
            "2013_Guibaud_Bond_Market_Clienteles_the_Yield_Curve_and.pdf",
            "2015_Ireland_Monetary_policy_bond_risk_premia_and_the_ec.pdf",
            "2017_Bauer_Robust_Bond_Risk_Premia.pdf",
            "2018_Feunou_Bond_Risk_Premia_and_Gaussian_Term_Structure.pdf",
            "2020_HADDAD_The_Banking_View_of_Bond_Risk_Premia.pdf",
            "2023_CHEN_Pledgeability_and_Asset_Prices_Evidence_from_t.pdf",
            "2023_Du_Intermediary_balance_sheets_and_the_treasury_yie.pdf",
            "2025_Acharya_Exorbitant_privilege_Quantitative_easing_an.pdf",
            "2025_Fleckenstein_Do_Municipal_Bond_Investors_Pay_a_Conv.pdf",
        ],
        "Allgemein": [
            "2008_Campello_Expected_returns_yield_spreads_and_asset_p.pdf",
        ],
    },
    "05_Marktfrictions_Heterogen": {
        "Aktien": [
            "1997_Shleifer_The_Limits_of_Arbitrage.pdf",
            "2007_Bekaert_Liquidity_and_Expected_Returns_Lessons_from.pdf",
            "2011_Baker_Benchmarks_as_Limits_to_Arbitrage_Understandi.pdf",
            "2013_Ang_Asset_Pricing_in_the_Dark_The_Cross_Section_of.pdf",
            "2013_He_Intermediary_Asset_Pricing.pdf",
            "2020_CHU_The_Causal_Effect_of_Limits_to_Arbitrage_on_Ass.pdf",
        ],
        "Allgemein": [
            "2005_ACHARYA_Asset_pricing_with_liquidity_risk.pdf",
            "2017_He_Intermediary_asset_pricing_New_evidence_from_man.pdf",
        ],
        "Assetklassenuebergreifend": [
            "2008_Brunnermeier_Market_Liquidity_and_Funding_Liquidity.pdf",
        ],
        "Rohstoffe": [
            "2013_Acharya_Limits_to_arbitrage_and_hedging_Evidence_fr.pdf",
            "2014_Cheng_Convective_Risk_Flows_in_Commodity_Futures_Ma.pdf",
            "2015_SOCKIN_Informational_Frictions_and_Commodity_Market.pdf",
        ],
        "Waehrungen": [
            "2022_Du_Are_Intermediary_Constraints_Priced.pdf",
            "2023_Davis_Sudden_stops_and_optimal_foreign_exchange_int.pdf",
            "2025_Burnside_Foreign_Exchange_Order_Flow_as_a_Risk_Fact.pdf",
            "2026_MOSKOWITZ_Risk_Specialization_and_CoveredInterest_P.pdf",
        ],
        "Immobilien": [
            "2007_GABAIX_Limits_of_Arbitrage_Theory_and_Evidence_from.pdf",
        ],
        "Derivate": [
            "2012_Rose_Dollar_illiquidity_and_central_bank_swap_arran.pdf",
        ],
    },
    "06_Anlagestrategien_Momentum_Carry": {
        "Assetklassenuebergreifend": [
            "1952_Markowitz_PORTFOLIO_SELECTION.pdf",
            "2012_Moskowitz_Time_series_momentum.pdf",
            "2013_ASNESS_Value_and_Momentum_Everywhere.pdf",
            "2014_Frazzini_Betting_against_beta.pdf",
            "2017_Hurst_A_Century_of_Evidence_on_Trend_Following_Inve.pdf",
            "2017_MOREIRA_VolatilityManaged_Portfolios.pdf",
            "2018_Koijen_Carry.pdf",
            "2019_Jorda_The_Rate_of_Return_on_Everything_18702015.pdf",
            "2024_DeMIGUEL_A_Multifactor_Perspective_on_VolatilityMan.pdf",
        ],
        "Waehrungen": [
            "2011_Lustig_Common_Risk_Factors_in_Currency_Markets.pdf",
            "2012_Menkhoff_Currency_momentum_strategies.pdf",
            "2014_Lettau_Conditional_risk_premia_in_currency_markets.pdf",
            "2014_Lustig_Countercyclical_currency_risk_premia.pdf",
            "2017_READY_Commodity_Trade_and_the_Carry_Trade_A_Tale_of.pdf",
            "2018_Berg_Global_macro_risks_in_currency_excess_returns.pdf",
            "2018_Chernov_Crash_Risk_in_Currency_Returns.pdf",
            "2020_Colacito_Business_cycles_and_currency_returns.pdf",
            "2022_Aloosh_Currency_Factors.pdf",
        ],
        "Anleihen_Kredit": [
            "2019_Lustig_The_Term_Structure_of_Currency_Carry_Trade_R.pdf",
        ],
        "Rohstoffe": [
            "2006_Gorton_Facts_and_Fantasies_about_Commodity_Futures.pdf",
            "2012_Gorton_The_Fundamentals_of_Commodity_Futures_Return.pdf",
            "2013_GARLEANU_Dynamic_Trading_with_Predictable_Returns_a.pdf",
            "2014_Hamilton_Risk_premia_in_crude_oil_futures_prices.pdf",
            "2019_KANG_A_Tale_of_Two_Premiums_The_Role_of_Hedgers_and.pdf",
        ],
    },
    "07_Bewertung_Investition_Immobilien": {
        "Immobilien": [
            "2018_Chin_Estimating_the_Gains_from_New_Rail_Transit_Inv.pdf",
            "2021_Giglio_Climate_Change_and_Long_Run_Discount_Rates_E.pdf",
            "2023_GOLDSMITHPINKHAM_The_Gender_Gap_in_Housing_Returns.pdf",
            "2026_Kermani_Racial_Disparities_in_Housing_Returns.pdf",
        ],
        "Krypto": [
            "2019_Howell_Initial_Coin_Offerings_Financing_Growth_with.pdf",
        ],
    },
    "08_Methodik_Oekonometrie": {
        "Aktien": [
            "2011_NAGEL_Estimation_and_Evaluation_of_Conditional_Asse.pdf",
        ],
        "Allgemein": [
            "2024_Freyberger_Missing_Data_in_Asset_Pricing_Panels.pdf",
        ],
        "Waehrungen": [
            "2004_Canjels_Measuring_Market_Integration_Foreign_Exchan.pdf",
        ],
    },
    "12_Behavioral_Biases_Sentiment": {
        "Aktien": [
            "2006_BAKER_Investor_Sentiment_and_the_CrossSection_of_St.pdf",
        ],
    },
    "14_HedgeFunds_PrivateEquity_Alternative": {
        "Aktien": [
            "2026_Korteweg_Private_equity_for_pension_plans_Evaluatin.pdf",
        ],
    },
    "16_ML_AI_Portfolio": {
        "Aktien": [
            "2020_Gu_Empirical_Asset_Pricing_via_Machine_Learning.pdf",
        ],
        "Anleihen_Kredit": [
            "2026_Bell_Glass_box_machine_learning_and_corporate_bond.pdf",
        ],
    },
}

# ---------------------------------------------------------------------------
# 2) Block-Moves der bestehenden Cluster (Quellordner relativ zum Archiv-Root).
BLOCK_MOVES = [
    # (Archiv-Root, alter Ordner, neue Kategorie)
    (AM, "01_Alpha_ExcessReturn", "09_Fonds_Skill_Timing_Alpha"),
    (AM, "02_Skill_Timing", "09_Fonds_Skill_Timing_Alpha"),
    (AM, "03_FundFlows_Anlegerverhalten", "11_FundFlows_Anlegerverhalten"),
    (AM, "04_PerformanceEvaluation_Attribution", "10_PerformanceEvaluation_Attribution"),
    (AM, "05_FixedIncome_Liquiditaet", "13_FixedIncome_Fonds_Liquiditaet"),
    (AM, "06_HedgeFunds_Alternatives", "14_HedgeFunds_PrivateEquity_Alternative"),
    (AM, "07_Behavioral_Biases", "12_Behavioral_Biases_Sentiment"),
    (AM, "08_ESG_ActiveOwnership", "15_ESG_ActiveOwnership"),
    (AM, "09_ML_AI_Fondsmanagement", "16_ML_AI_Portfolio"),
    (AM, "10_Foundational", "10_PerformanceEvaluation_Attribution"),
    (AP, "01_AssetPricing_Theorie_SDF", "01_Theorie_SDF"),
    (AP, "02_EquityPremium_Risikoprendienste", "02_EquityPremium_Risikopraemien"),
    (AP, "03_Zins_TermStructure", "04_Zins_TermStructure_Anleihen"),
    (AP, "04_Marktfrictions_Heterogen", "05_Marktfrictions_Heterogen"),
    (AP, "05_Empirie_Faktoren_Anomalien", "03_Faktoren_Anomalien"),
    (AP, "06_Bewertung_Investition", "07_Bewertung_Investition_Immobilien"),
    (AP, "07_Methodik_Oekonometrie", "08_Methodik_Oekonometrie"),
]

# 3) Sonstige Moves (Nicht-PDF).
SONST_MOVES = [
    (AM / "Recherche", NEW / "Recherche"),
    (AM / "Auswahl", NEW / "Auswahl"),
    (AM / "Test_JF", NEW / "Test_JF"),
    (AM / "00_JournalInventur", NEW / "00_JournalInventur"),
    (AM / "99_NichtBeschaffbar", NEW / "99_NichtBeschaffbar"),
    (AP / "99_NichtBeschaffbar" / "Manuell_nachzuladen.csv",
     NEW / "99_NichtBeschaffbar" / "Manuell_nachzuladen_AssetPricing.csv"),
    (AP / "00_Inventur" / "README.md",
     NEW / "Archiv_Metadaten" / "AssetPricing" / "00_Inventur_README.md"),
]
for _f in ["Archiv.bib", "Metadaten.csv", "Download_Protokoll.csv",
           "Pruefsummen.sha256", "Archivstatus.json", "Archiv_Bericht.md"]:
    SONST_MOVES.append((AM / _f, NEW / "Archiv_Metadaten" / "ActiveManagement" / _f))
for _f in ["Archiv.bib", "Metadaten.csv", "Download_Protokoll.csv",
           "Pruefsummen.sha256", "Beschaffungsbericht_2026-12.md"]:
    SONST_MOVES.append((AP / _f, NEW / "Archiv_Metadaten" / "AssetPricing" / _f))

# ---------------------------------------------------------------------------
# Ersetzungs-Paare fuer Textdateien (Reihenfolge wichtig):
#   a) Volltexte-Gesamtpfade (spezifisch zuerst)
#   b) Cluster-Namen (fixt Pfade UND Themencluster-Spalten)
#   c) Archiv-Ordnerpraefixe (zuletzt)
CLUSTER_PAARE = [
    ("01_Alpha_ExcessReturn", "09_Fonds_Skill_Timing_Alpha"),
    ("02_Skill_Timing", "09_Fonds_Skill_Timing_Alpha"),
    ("03_FundFlows_Anlegerverhalten", "11_FundFlows_Anlegerverhalten"),
    ("04_PerformanceEvaluation_Attribution", "10_PerformanceEvaluation_Attribution"),
    ("05_FixedIncome_Liquiditaet", "13_FixedIncome_Fonds_Liquiditaet"),
    ("06_HedgeFunds_Alternatives", "14_HedgeFunds_PrivateEquity_Alternative"),
    ("07_Behavioral_Biases", "12_Behavioral_Biases_Sentiment"),
    ("08_ESG_ActiveOwnership", "15_ESG_ActiveOwnership"),
    ("09_ML_AI_Fondsmanagement", "16_ML_AI_Portfolio"),
    ("10_Foundational", "10_PerformanceEvaluation_Attribution"),
    ("01_AssetPricing_Theorie_SDF", "01_Theorie_SDF"),
    ("02_EquityPremium_Risikoprendienste", "02_EquityPremium_Risikopraemien"),
    ("03_Zins_TermStructure", "04_Zins_TermStructure_Anleihen"),
    ("04_Marktfrictions_Heterogen", "05_Marktfrictions_Heterogen"),
    ("05_Empirie_Faktoren_Anomalien", "03_Faktoren_Anomalien"),
    ("06_Bewertung_Investition", "07_Bewertung_Investition_Immobilien"),
    ("07_Methodik_Oekonometrie", "08_Methodik_Oekonometrie"),
]
PRAEFIX_PAARE = [
    ("ActiveManagement_Literatur/", "AssetManagement_Literatur/"),
    ("AssetPricing_Literatur/", "AssetManagement_Literatur/"),
]

TEXT_EXT = {".md", ".csv", ".json", ".bib", ".tsv", ".sha256"}


def sammle_moves():
    """liefert (moves, paare) — moves: Liste (src_abs, dst_abs, kategorie)"""
    moves = []
    paare = []

    # Validierung: Zuordnung gegen Bestand
    bestand = {}
    for klasse_dir in VOLL.iterdir():
        if not klasse_dir.is_dir():
            continue
        bestand[klasse_dir.name] = {p.name for p in klasse_dir.iterdir() if p.is_file()}
    zugeordnet = {}
    for kat, klassen in VOLLTEXTE_ZUORDNUNG.items():
        assert kat in KATEGORIEN, f"Unbekannte Kategorie {kat}"
        for klasse, dateien in klassen.items():
            assert klasse in bestand, f"Unbekannte Assetklasse {klasse}"
            for d in dateien:
                assert d in bestand[klasse], f"Datei fehlt: {klasse}/{d}"
                assert d not in zugeordnet, f"Doppelt zugeordnet: {d}"
                zugeordnet[d] = kat
    alle_dateien = {d for s in bestand.values() for d in s}
    fehlen = alle_dateien - set(zugeordnet)
    assert not fehlen, f"Nicht zugeordnete Volltexte: {sorted(fehlen)}"
    assert len(zugeordnet) == 108, f"Erwartet 108 Volltexte, gefunden {len(zugeordnet)}"

    # Volltexte-Moves + Pfadpaare
    for kat, klassen in VOLLTEXTE_ZUORDNUNG.items():
        for klasse, dateien in klassen.items():
            for d in dateien:
                src = VOLL / klasse / d
                dst = NEW / kat / d
                moves.append((src, dst, kat))
                paare.append((f"Asset_Pricing_Volltexte/{klasse}/{d}", f"{kat}/{d}"))

    # Block-Moves + Cluster-Paare
    for archiv, alt, neu in BLOCK_MOVES:
        src_dir = archiv / alt
        dateien = sorted(p for p in src_dir.iterdir() if p.is_file())
        assert dateien, f"Leerer Quellordner: {src_dir}"
        for f in dateien:
            moves.append((f, NEW / neu / f.name, neu))
        paare.append((alt, neu))

    # Sonst-Moves
    for src, dst in SONST_MOVES:
        assert src.exists(), f"Quelle fehlt: {src}"
        moves.append((src, dst, ""))

    # Kollisionspruefung: Zielnamen je Kategorie eindeutig
    seen = {}
    for src, dst, kat in moves:
        key = (kat or dst.parent.name, dst.name)
        assert key not in seen, f"Kollision: {dst} auch {seen[key]}"
        seen[key] = src

    paare.extend(CLUSTER_PAARE)
    paare.extend(PRAEFIX_PAARE)
    # Längere Schluessel zuerst (Sicherheitsmassnahme gegen Praefix-Overlaps)
    paare.sort(key=lambda p: len(p[0]), reverse=True)
    return moves, paare


def text_umbreiben(paare, nur_bericht=False):
    """schreibt Pfade in allen Textdateien unter NEW um"""
    geaendert = []
    for p in NEW.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in TEXT_EXT:
            continue
        if p.name == "Zuordnung_Migration.csv":
            continue  # enthaelt absichtlich die ALTEN Pfade
        raw = p.read_bytes()
        bom = raw.startswith(b"\xef\xbb\xbf")
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            geaendert.append((str(p), "SKIP (nicht UTF-8)"))
            continue
        neu = text
        for alt, neu_str in paare:
            neu = neu.replace(alt, neu_str)
        if neu != text:
            if nur_bericht:
                geaendert.append((str(p), "wuerde geaendert"))
            else:
                p.write_bytes((b"\xef\xbb\xbf" if bom else b"") + neu.encode("utf-8"))
                geaendert.append((str(p), "geaendert"))
    return geaendert


def leere_quellen_loeschen():
    for archiv in (AM, AP):
        if not archiv.exists():
            continue
        # von unten nach oben leere Verzeichnisse entfernen
        for d in sorted(archiv.rglob("*"), key=lambda x: len(x.parts), reverse=True):
            if d.is_dir() and not any(d.iterdir()):
                d.rmdir()
        if archiv.is_dir() and not any(archiv.iterdir()):
            archiv.rmdir()


def main():
    run = "--run" in sys.argv
    moves, paare = sammle_moves()

    pdfs = [(s, d, k) for s, d, k in moves if s.suffix.lower() == ".pdf"]
    sonst = [(s, d, k) for s, d, k in moves if s.suffix.lower() != ".pdf"]
    print(f"Geplante Moves: {len(moves)} insgesamt ({len(pdfs)} PDFs, {len(sonst)} Sonstiges)")

    kat_count = {}
    for _, d, k in pdfs:
        kat_count[k or d.parent.name] = kat_count.get(k or d.parent.name, 0) + 1
    print("\nPDFs je Zielkategorie:")
    for kat in sorted(kat_count):
        print(f"  {kat_count[kat]:4d}  {kat}")

    if not run:
        print("\nDRY RUN — nichts verschoben. Mit --run ausfuehren.")
        return

    # Zielordner anlegen
    for kat in KATEGORIEN:
        (NEW / kat).mkdir(parents=True, exist_ok=True)
    for sub in ["Archiv_Metadaten/ActiveManagement", "Archiv_Metadaten/AssetPricing"]:
        (NEW / sub).mkdir(parents=True, exist_ok=True)

    # Zuordnungs-CSV zuerst schreiben (vor den Moves, Quellexistenz verifiziert)
    with open(NEW / "Zuordnung_Migration.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["Alte_Dateipfad", "Neue_Dateipfad", "Kategorie"])
        for src, dst, kat in moves:
            alt = str(src.relative_to(ROOT))
            w.writerow([alt, str(dst.relative_to(ROOT)), kat or dst.parent.name])

    for src, dst, _ in moves:
        assert src.exists(), f"Quelle verschwunden: {src}"
        dst.parent.mkdir(parents=True, exist_ok=True)
        assert not dst.exists(), f"Ziel existiert schon: {dst}"
        src.rename(dst)

    geaendert = text_umbreiben(paare)
    print(f"\n{len(geaendert)} Textdateien mit Pfadreferenzen aktualisiert.")

    leere_quellen_loeschen()
    for archiv in (AM, AP):
        if archiv.exists():
            übrig = [str(p) for p in archiv.rglob("*") if p.is_file()]
            if übrig:
                print(f"WARNUNG: {archiv} noch nicht leer ({len(uebrig)} Dateien)")
            else:
                print(f"Quellordner entfernt: {archiv}")

    # Abschlusskontrolle
    n_pdf_neu = len(list(NEW.rglob("*.pdf")))
    print(f"\nPDFs im neuen Archiv: {n_pdf_neu}")


if __name__ == "__main__":
    main()
