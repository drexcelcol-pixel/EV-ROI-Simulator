import streamlit as st
import pandas as pd
from motor import project,DEFAULT
from excel_report import excel_report
st.set_page_config(page_title='EV Charging ROI Simulator',layout='wide')
st.markdown("""<style>
.stApp {background:#f4f7fb;color:#172b42}
.block-container {padding-top:2.5rem;max-width:1500px}
[data-testid="stSidebar"] {background:#eaf0f6;border-right:1px solid #d7e1eb}
[data-testid="stMetric"] {background:white;border:1px solid #dce5ee;border-radius:12px;padding:18px 20px;box-shadow:0 3px 12px #17324d09}
[data-testid="stMetricValue"] {color:#123653;font-weight:700;font-size:clamp(1.3rem,2.1vw,2rem)}
[data-testid="stMetricLabel"] {color:#52667b}
.stTabs [data-baseweb="tab-list"] {gap:18px;border-bottom:1px solid #dce5ee}
.stTabs [data-baseweb="tab"] {font-weight:600;padding:12px 8px}
.hero {background:linear-gradient(115deg,#102c46,#174b59);border-radius:16px;padding:28px 32px;color:white;margin-bottom:22px}
.hero h1 {color:white;font-size:2rem;margin:4px 0;padding:0}
.hero p {color:#d5e9ed;margin:0}
.hero .eyebrow {color:#79e0c2;font-size:12px;letter-spacing:2px;font-weight:700}
.hero {position:relative;overflow:hidden}
.hero::after {content:"DrExcelBI";position:absolute;right:28px;bottom:14px;font-size:clamp(1rem,3vw,2.6rem);font-weight:800;letter-spacing:1px;color:rgba(255,255,255,.16);pointer-events:none}
[data-testid="stSidebar"] [data-testid="stExpander"] {background:#f7f9fc;border-radius:9px}
[data-testid="stMetric"] {padding:14px 18px}
.hero {margin-bottom:4px;padding:22px 28px}
@media(max-width:700px){.hero::after{position:static;display:block;text-align:right;font-size:1rem}}
</style>
<div class="hero"><div class="eyebrow">EV INFRASTRUCTURE / INVESTMENT ANALYTICS</div><h1>EV Charging ROI Simulator</h1><p>Investment feasibility · Financial projections · Scenario analysis</p></div>""",unsafe_allow_html=True)
p=DEFAULT.copy()
st.markdown('### Project assumptions')
with st.container(border=True):
 a,b,c,e=st.columns(4)
 p['chargers']=a.number_input('Chargers',1,10000,8)
 p['start']=b.date_input('Operations start',p['start'])
 p['years']=c.number_input('Operating years',1,30,15)
 p['utilization']=e.number_input('Daily kWh per charger',0.,100000.,450.)
with st.sidebar:
 st.markdown('### Investment settings')
 st.caption('Expand a section to adjust its assumptions.')
 with st.expander('01 · Initial investment',expanded=True):
  method=st.selectbox('Installation method',['Scenario Based','Value Based','Account Based'])
  p['installation_method']=method
  if method=='Scenario Based': p['installation']=st.selectbox('Installation scenario',[25000,40000,50000],index=2,format_func=lambda x:{25000:'Low — $25,000',40000:'Average — $40,000',50000:'High — $50,000'}[x])
  elif method=='Value Based': p['installation']=st.number_input('Installation per charger',0.,value=50000.)
  else:
   for i,v in enumerate([3000,1000,20000,1000,0],1): p[f'component_{i}']=st.number_input(f'Component {i} (USD per charger)',0.,value=float(v))
   p['installation']=sum(p[f'component_{i}'] for i in range(1,6))
  if method=='Scenario Based': p['installation_scenario']={25000:'Low',40000:'Average',50000:'High'}[p['installation']]
  p['equipment']=st.number_input('Equipment per charger',0.,value=float(p['equipment']))
  p['pedestals']=st.checkbox('Pedestals required')
  p['pedestal_cost']=st.number_input('Cost per pedestal',0.,value=float(p['pedestal_cost']),disabled=not p['pedestals'])
 with st.expander('02 · Tax credit & incentives'):
  p['credit']=st.checkbox('Apply federal tax credit (workbook assumption)')
  for k,label in [('incentives','CAPEX incentives'),('additional','Additional incentives')]: p[k]=st.number_input(label,0.,value=float(p[k]))
 with st.expander('03 · Operating costs & pricing'):
  for k,label in [('price','Retail price / kWh'),('electricity','Electricity cost / kWh'),('fee','Service fee / kWh'),('rent','Annual rent')]: p[k]=st.number_input(label,0.,value=float(p[k]),format='%.3f')
 with st.expander('04 · Growth & financial assumptions'):
  for k,label in [('growth','Utilization growth'),('price_growth','Price escalation'),('electricity_growth','Electricity escalation'),('fee_growth','Service fee escalation'),('rent_growth','Rent escalation'),('loss','Energy loss'),('tax','Corporate tax'),('discount','Discount rate')]: p[k]=st.number_input(label,min_value=0. if k in ['loss','tax','discount'] else -99.,max_value=100. if k in ['loss','tax'] else 200.,value=float(p[k]*100))/100
  p['loss_tax']=st.checkbox('Recognize tax benefit on operating losses (Excel logic)',True)
 st.markdown('---')
 st.caption('DrExcelBI · Investment analytics')
d,m=project(p)
fmt=lambda x:f'${x:,.0f}'
pct=lambda x:'N/A' if x is None else f'{x:.2%}'
st.markdown('### Investment overview')
a,b,c,e=st.columns(4)
for col,label,val in zip([a,b,c,e],['Gross CAPEX','Net CAPEX','NPV (dated)','IRR (dated)'],[fmt(m['gross']),fmt(m['net']),fmt(m['npv']),pct(m['irr'])]): col.metric(label,val)
a,b,c,e=st.columns(4)
for col,label,val in zip([a,b,c,e],['Payback (years)','Lifetime ROI (Undiscounted)','First period revenue','First period operating profit'],['N/A' if m['payback'] is None else f"{m['payback']:.2f}",pct(m['roi']),fmt(d.Revenue.iloc[1]),fmt(d.Operating_profit.iloc[1])]): col.metric(label,val,help='Cumulative net cash flow divided by net initial investment. Not annualized or discounted.' if label=='Lifetime ROI (Undiscounted)' else None)
st.download_button('Download Excel Report (.xlsx)',excel_report(p,d,m),'DrExcelBI_EV_Investment_Report.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',type='primary')
t1,t2,t3=st.tabs(['Cash flow','Scenarios & sensitivity','Assumptions & export'])
with t1:
 st.subheader('Cash flow & capital recovery')
 st.caption('Calendar-year and cumulative post-tax cash flows · USD; first and last periods may be partial.')
 st.line_chart(d.set_index('Year')[['Cash_flow','Cumulative']],color=['#2463a0','#07977d'])
 st.subheader('Operating performance')
 st.bar_chart(d.set_index('Year')[['Revenue','Operating_profit']],color=['#2463a0','#07977d'])
 with st.expander('Detailed financial projection',expanded=True):
  st.dataframe(d,hide_index=True)
with t2:
 st.subheader('Utilization scenarios')
 rows=[]
 for label,u in [('Low',150),('Medium',325),('High',450)]:
  _,v=project(dict(p,utilization=u));rows.append(dict(Scenario=label,Daily_kWh=u,NPV=v['npv'],IRR=v['irr'],Payback=v['payback']))
 st.dataframe(pd.DataFrame(rows),hide_index=True);st.caption('Scenarios vary utilization only.')
 matrix=pd.DataFrame({f'{a:+.0%} price':[project(dict(p,price=p['price']*(1+a),utilization=p['utilization']*(1+b)))[1]['npv'] for b in [-.2,-.1,0,.1,.2]] for a in [-.2,-.1,0,.1,.2]},index=['-20% utilization','-10% utilization','Base utilization','+10% utilization','+20% utilization']);st.subheader('NPV sensitivity (USD)');st.dataframe(matrix.style.format('${:,.0f}'))
with t3:
 st.subheader('Model assumptions & downloads')
 with st.expander('Financial methodology & model assumptions',expanded=False):
  st.markdown("""
**Projection timing**
- Actual calendar days, including leap years; partial first and final periods.
- Annual escalation applies each January. Annual rent is prorated by operating days.
- Cash flows are recognized at period end.

**Financial indicators**
- NPV and IRR use actual cash-flow dates. IRR is shown only for conventional cash flows.
- Payback uses dated interpolation on a 365-day basis.
- Lifetime ROI is cumulative and undiscounted, not an annual return.

**Model scope**
- No depreciation or debt financing is modeled.
- Federal credit follows a workbook assumption; it is not tax advice.
- Electricity tariffs by state must be entered manually.
""")
 st.caption('Current project inputs · USD unless otherwise indicated')
 labels={
 'chargers':'Number of chargers','start':'Operations start date','years':'Operating duration (years)',
 'utilization':'Daily energy per charger (kWh)','equipment':'Equipment per charger (USD)',
 'pedestals':'Pedestals required','pedestal_cost':'Pedestal unit cost (USD)',
 'installation':'Installation per charger (USD)','installation_method':'Installation method',
 'installation_scenario':'Installation scenario','credit':'Federal tax credit enabled',
 'incentives':'CAPEX incentives (USD)','additional':'Additional incentives (USD)',
 'price':'Retail tariff (USD/kWh)','electricity':'Electricity cost (USD/kWh)',
 'fee':'Service fee (USD/kWh)','rent':'Annual rent (USD)',
 'growth':'Annual utilization growth','price_growth':'Annual retail tariff escalation',
 'electricity_growth':'Annual electricity cost escalation','fee_growth':'Annual service fee escalation',
 'rent_growth':'Annual rent escalation','loss':'Energy loss rate','tax':'Corporate tax rate',
 'discount':'Discount rate','loss_tax':'Recognize tax benefit on losses'}
 rates={'growth','price_growth','electricity_growth','fee_growth','rent_growth','loss','tax','discount'}
 money={'equipment','pedestal_cost','installation','incentives','additional','rent'}
 def display_value(k,v):
  if isinstance(v,bool): return 'Yes' if v else 'No'
  if k in rates: return f'{v:.2%}'
  if k in money or k.startswith('component_'): return f'${v:,.2f}'
  if k in {'price','electricity','fee'}: return f'${v:,.3f}'
  if k=='utilization': return f'{v:,.2f}'
  if k=='start': return v.strftime('%Y-%m-%d')
  return str(v)
 st.dataframe(pd.DataFrame([{'Assumption':labels.get(k,'Installation component '+k.split('_')[-1]+' (USD per charger)' if k.startswith('component_') else k.replace('_',' ').title()),'Value':display_value(k,v)} for k,v in p.items()]),hide_index=True)
 st.download_button('Download cash flow CSV',d.to_csv(index=False),'cash_flow.csv','text/csv')
 st.download_button('Download assumptions CSV',pd.DataFrame([p]).to_csv(index=False),'assumptions.csv','text/csv')

st.markdown('<div style="text-align:right;color:#74879b;font-size:12px;letter-spacing:1px;padding:20px 0">DrExcelBI · Financial analytics</div>',unsafe_allow_html=True)
