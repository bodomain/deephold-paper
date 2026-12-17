from pathlib import Path

import requests,concurrent.futures,json,time,difflib,re,os
queries={
'bond':[
'Investor flows and fragility in corporate bond funds',
'Payoff complementarities and financial fragility Evidence from mutual fund outflows',
'Liquidity Transformation in Asset Management Evidence from the Cash Holdings of Mutual Funds',
'Reaching for Yield in Corporate Bond Mutual Funds',
'Customer Liquidity Provision Corporate Bond Mutual Funds',
'Dynamic Liquidity Management by Corporate Bond Mutual Funds',
'The role of institutional investors in propagating the crisis of 2007 2008',
'Do buy-side institutions supply liquidity in bond markets Evidence from mutual funds',
'Asset Fire Sales and Purchases and the International Transmission of Funding Shocks',
'When Selling Becomes Viral Disruptions in Debt Markets in the COVID 19 Crisis and the Feds Response',
'Mutual Fund Liquidity Transformation and Reverse Flight to Liquidity',
'A Dynamic Theory of Mutual Fund Runs and Liquidity Management',
'Swing Pricing and Fragility in Open end Mutual Funds',
'Missing the marks Dispersion in corporate bond valuations across mutual funds',
'Measuring bond mutual fund performance with portfolio characteristics',
'Bond Mutual Fund Performance and Flows',
'Bond Mutual Funds and the Cross Section of Corporate Bond Returns',
'Regulatory pressure and fire sales in the corporate bond market',
'Liquidity Provision and the Cross Section of Hedge Fund Returns',
'Bond Funds and Credit Risk',
],
'hedge':[
'Empirical Characteristics of Dynamic Trading Strategies The Case of Hedge Funds',
'Risks and Portfolio Decisions Involving Hedge Funds',
'Hedge Fund Benchmarks A Risk Based Approach',
'Do hedge funds deliver alpha A Bayesian and bootstrap analysis',
'Hedge Funds Performance Risk and Capital Formation',
'Role of Managerial Incentives and Discretion in Hedge Fund Performance',
'Share restrictions and asset pricing Evidence from the hedge fund industry',
'Hedge funds as liquidity providers Evidence from the Lehman bankruptcy',
'Tournament Behavior in Hedge Funds High Water Marks Fund Liquidation and Managerial Stake',
'An econometric model of serial correlation and illiquidity in hedge fund returns',
'Do Hedge Fund Managers Misreport Returns Evidence from the Pooled Distribution',
'Hedge Fund Risk Dynamics Implications for Performance Appraisal',
'Are Market Neutral Hedge Funds Really Market Neutral',
'On the High Frequency Dynamics of Hedge Fund Risk Exposures',
'Liquidity risk and the cross section of hedge fund returns',
'Do hedge funds exposures to risk factors predict their future returns',
'The Geography of Hedge Funds',
'The liquidity of hedge funds',
'Higher risk lower returns What hedge fund investors really earn',
'Tail risk in hedge funds A unique view from portfolio holdings',
'Why is hedge fund reporting behavior related to fund performance',
],
'flows':[
'The Selection and Termination of Investment Management Firms by Plan Sponsors',
'Performance and Persistence in Institutional Investment Management',
'Picking Winners Investment Consultants Recommendations of Fund Managers',
'Smart Money The Effect of Education Cognitive Ability and Financial Literacy on Financial Market Participation',
'Dumb money Mutual fund flows and the cross section of stock returns',
'Which Factors Matter to Investors Evidence from Mutual Fund Flows',
'Assessing asset pricing models using revealed preference',
'Participation Costs and the Sensitivity of Fund Flows to Past Performance',
'The Persistence of Fee Dispersion among Mutual Funds',
'Mutual Fund Flows and Performance in Rational Markets',
'Flow Driven Trading and Predictability of Mutual Fund Returns',
'Asset fire sales and purchases in equity markets',
'Does Fund Size Erode Mutual Fund Performance The Role of Liquidity and Organization',
'Outsourcing Mutual Fund Management Firm Boundaries Incentives and Performance',
'Institutional investors and mutual fund governance Evidence from retail institutional dual class funds',
'Institutional Investors and the Limits of Arbitrage',
'The Flow of Funds into the Mutual Fund Industry',
'The Disposition Effect and Mutual Fund Flows',
'Are Investors Sensitive to Sentiment Evidence from Mutual Fund Flows',
'Chasing the Winners The Impact of Common Ownership on Mutual Fund Performance',
]}
path=str(Path(__file__).resolve().parents[0] / "research_fixed_crossref_raw.json")
cache=json.load(open(path)) if os.path.exists(path) else {}
def go(kq):
 k,q=kq
 if q in cache:return q,cache[q]
 for t in range(3):
  try:
   r=requests.get('https://api.crossref.org/works',params={'query.title':q,'filter':'type:journal-article','rows':5},timeout=40);r.raise_for_status()
   items=r.json()['message']['items']
   for it in items:
    title=it.get('title',[''])[0]
    it['_similarity']=difflib.SequenceMatcher(None,re.sub('[^a-z0-9]','',q.lower()),re.sub('[^a-z0-9]','',title.lower())).ratio()
   return q,{'query_group':k,'items':sorted(items,key=lambda z:z['_similarity'],reverse=True)}
  except Exception as e:
   if t==2:return q,{'error':str(e),'query_group':k}
   time.sleep(1)
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
 for q,ans in ex.map(go,[(k,q) for k,v in queries.items() for q in v]):
  cache[q]=ans
  json.dump(cache,open(path,'w'),ensure_ascii=False,indent=2)
  its=ans.get('items',[])
  if its:
   i=its[0];print(k if False else ans['query_group'],round(i['_similarity'],2),i.get('DOI'),i.get('title'),i.get('container-title'),bool(i.get('abstract')),flush=True)
  else: print('ERROR',q,ans,flush=True)
