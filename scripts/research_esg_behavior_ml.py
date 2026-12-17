from pathlib import Path

import requests,json,time,concurrent.futures,difflib,re,os
BASE=str(Path(__file__).resolve().parents[1])
QUERIES=[
('ESG','Active Ownership'),
('ESG','Do Investors Value Sustainability? A Natural Experiment Examining Ranking and Fund Flows'),
('ESG','What Do Mutual Fund Investors Really Care About?'),
('ESG','Sustainable investing with ESG rating uncertainty'),
('ESG','Socially responsible mutual funds'),
('ESG','Is Ethical Money Financially Smart? Nonfinancial Attributes and Money Flows of Socially Responsible Investment Funds'),
('ESG','The Price of Ethics and Stakeholder Governance: The Performance of Socially Responsible Mutual Funds'),
('ESG','Ethical mutual fund performance: New evidence from Switzerland'),
('ESG','On the performance of socially responsible mutual funds: Further evidence'),
('ESG','The stocks at stake: Return and risk in socially responsible investment'),
('ESG','Responsible investing: The ESG-efficient frontier'),
('ESG','When Can Carbon Abatement Become Good News for Shareholders?'),
('ESG','Why Do Investors Hold Socially Responsible Mutual Funds?'),
('ESG','Socially responsible mutual funds and investor flows'),
('ESG','Do Responsible Investors Invest Responsibly?'),
('ESG','The Sustainability Footprint of Institutional Investors: ESG Driven Price Pressure and Performance'),
('ESG','Exit vs. Voice'),
('ESG','Coordinated Engagements'),
('BEH','Does Fund Size Erode Mutual Fund Performance? The Role of Liquidity and Organization'),
('BEH','The disposition effect and momentum in mutual fund performance'),
('BEH','Herding by Mutual Fund Managers'),
('BEH','Institutional Trade Persistence and Long-Term Equity Returns'),
('BEH','Investor Sentiment and Mutual Fund Strategies'),
('BEH','Smart money: The effect of relative performance and investor behavior on mutual fund performance'),
('BEH','Dumb money: Mutual fund flows and the cross-section of stock returns'),
('BEH','Judging Fund Managers by the Company They Keep'),
('BEH','Herding among pension fund managers'),
('BEH','Investor sentiment and mutual fund flows'),
('BEH','Overconfidence and trading: Evidence from the mutual fund industry'),
('BEH','The disposition effect in the performance of professional investors'),
('BEH','Herding and feedback trading by institutional and individual investors'),
('BEH','Mutual Fund Flows and Performance in Rational Markets'),
('BEH','Who Loses from Trade? Evidence from Taiwan'),
('ML','Machine-learning the skill of mutual fund managers'),
('ML','Machine learning and fund characteristics help to select mutual funds with positive alpha'),
('ML','Selecting Mutual Funds from the Stocks They Hold: A Machine Learning Approach'),
('ML','Empirical Asset Pricing via Machine Learning'),
('ML','Deep Learning in Asset Pricing'),
('ML','Can Machines Learn to Time the Market?'),
('ML','Deep learning with long short-term memory networks for financial market predictions'),
('ML','Deep learning for financial applications : A survey'),
('ML','Machine Learning for Asset Management'),
('ML','Building Diversified Portfolios That Outperform Out of Sample'),
('ML','Optimal Versus Naive Diversification: How Inefficient is the 1/N Portfolio Strategy?'),
('ML','Parametric Portfolio Policies: Exploiting Characteristics in the Cross-Section of Equity Returns'),
('ML','A Portfolio Perspective on the Multitude of Firm Characteristics'),
('ML','A Machine Learning Approach to Systematic Investing in Emerging Markets'),
('ML','Text-based network industries and endogenous product differentiation'),
('ML','News versus Sentiment: Predicting Stock Returns from News Stories'),
('ML','Reversal and Momentum Strategies with Data-Driven Portfolio Selection'),
('ML','The Virtue of Complexity in Return Prediction'),
('ML','Internet Chatter and Investment Decisions: Evidence from Fund Managers'),
('ML','Does the Internet Make Information More Valuable? Evidence from Mutual Fund Managers'),
('ML','Artificial Intelligence and Human Fund Managers'),
]
def one(t):
 cluster,title=t
 p=os.path.join(BASE,'crossref_esg_behavior_ml_cache',re.sub('[^A-Za-z0-9]+','_',title)[:140]+'.json')
 os.makedirs(os.path.dirname(p),exist_ok=True)
 if os.path.exists(p): its=json.load(open(p))
 else:
  for attempt in range(4):
   try:
    r=requests.get('https://api.crossref.org/works',params={'query.title':title,'rows':7},timeout=45);r.raise_for_status();its=r.json()['message']['items'];json.dump(its,open(p,'w'),ensure_ascii=False);break
   except Exception as e:
    if attempt==3:return {'cluster':cluster,'query':title,'error':str(e)}
    time.sleep(2)
 def score(x):
  tt=x.get('title',[''])[0].lower();q=title.lower()
  return difflib.SequenceMatcher(None,re.sub('[^a-z0-9]','',q),re.sub('[^a-z0-9]','',tt)).ratio()-(.5 if 'ssrn' in x.get('DOI','').lower() else 0)-(.4 if not x.get('container-title') else 0)
 its=sorted(its,key=score,reverse=True)
 x=its[0]
 return {'cluster':cluster,'query':title,'score':round(score(x),3),'item':x,'alternatives':[{'doi':i.get('DOI'),'title':i.get('title'),'journal':i.get('container-title'),'score':round(score(i),3)} for i in its[1:4]]}
def run():
 out=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
  for row in ex.map(one,QUERIES):
   out.append(row)
   json.dump(out,open(BASE+'/research_esg_behavior_ml_raw.json','w'),ensure_ascii=False,indent=2)
   print(row['cluster'],row.get('score'),row['query'],'=>',row.get('item',{}).get('DOI'),row.get('item',{}).get('container-title'),flush=True)
if __name__=='__main__':run()
