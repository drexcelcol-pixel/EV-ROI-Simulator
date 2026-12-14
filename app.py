import streamlit as st
import pandas as pd
from motor import project,DEFAULT
st.set_page_config(page_title='EV Charging ROI Simulator',layout='wide')
st.title('EV Charging | Investment simulator')
st.caption('Financial feasibility • USD • Delivery candidate')
p=DEFAULT.copy()
with st.sidebar:
 st.header('Project assumptions')
 p['chargers']=st.number_input('Chargers',1,10000,8)
 p['start']=st.date_input('Operations start',p['start'])
 p['years']=st.number_input('Operating years',1,30,15)
 p['utilization']=st.number_input('Daily kWh per charger',0.,100000.,450.)
 st.header('Initial investment')
 method=st.selectbox('Installation method',['Scenario Based','Value Based','Account Based'])
 if method=='Scenario Based': p['installation']=st.selectbox('Installation scenario',[25000,40000,50000],index=2,format_func=lambda x:{25000:'Low — $25,000',40000:'Average — $40,000',50000:'High — $50,000'}[x])
 elif method=='Value Based': p['installation']=st.number_input('Installation per charger',0.,value=50000.)
 else: p['installation']=sum(st.number_input(f'Component {i+1}',0.,value=float(v)) for i,v in enumerate([3000,1000,20000,1000,0]))
 for k,label in [('equipment','Equipment per charger'),('pedestal_cost','Cost per pedestal'),('incentives','CAPEX incentives'),('additional','Additional incentives')]: p[k]=st.number_input(label,0.,value=float(p[k]))
 p['pedestals']=st.checkbox('Pedestals required');p['credit']=st.checkbox('Apply federal tax credit (workbook assumption)')
 st.header('Operating assumptions')
 for k,label in [('price','Retail price / kWh'),('electricity','Electricity cost / kWh'),('fee','Service fee / kWh'),('rent','Annual rent')]: p[k]=st.number_input(label,0.,value=float(p[k]),format='%.3f')
 st.header('Financial assumptions (%)')
 for k,label in [('growth','Utilization growth'),('price_growth','Price escalation'),('electricity_growth','Electricity escalation'),('fee_growth','Service fee escalation'),('rent_growth','Rent escalation'),('loss','Energy loss'),('tax','Corporate tax'),('discount','Discount rate')]: p[k]=st.number_input(label,min_value=0. if k in ['loss','tax','discount'] else -99.,max_value=100. if k in ['loss','tax'] else 200.,value=float(p[k]*100))/100
 p['loss_tax']=st.checkbox('Recognize tax benefit on operating losses (Excel logic)',True)
d,m=project(p)
fmt=lambda x:f'${x:,.0f}'
pct=lambda x:'N/A' if x is None else f'{x:.2%}'
a,b,c,e=st.columns(4)
for col,label,val in zip([a,b,c,e],['Gross CAPEX','Net CAPEX','NPV (dated)','IRR (dated)'],[fmt(m['gross']),fmt(m['net']),fmt(m['npv']),pct(m['irr'])]): col.metric(label,val)
a,b,c,e=st.columns(4)
for col,label,val in zip([a,b,c,e],['Payback (years)','Lifetime ROI','Year 1 revenue','Year 1 operating profit'],['N/A' if m['payback'] is None else f"{m['payback']:.2f}",pct(m['roi']),fmt(d.Revenue.iloc[1]),fmt(d.Operating_profit.iloc[1])]): col.metric(label,val)
t1,t2,t3=st.tabs(['Cash flow','Scenarios & sensitivity','Assumptions & export'])
with t1:
 st.line_chart(d.set_index('Year')[['Cash_flow','Cumulative']]);st.bar_chart(d.set_index('Year')[['Revenue','Operating_profit']]);st.dataframe(d,hide_index=True)
with t2:
 rows=[]
 for label,u in [('Low',150),('Medium',325),('High',450)]:
  _,v=project(dict(p,utilization=u));rows.append(dict(Scenario=label,Daily_kWh=u,NPV=v['npv'],IRR=v['irr'],Payback=v['payback']))
 st.dataframe(pd.DataFrame(rows),hide_index=True);st.caption('Scenarios vary utilization only.')
 matrix=pd.DataFrame({f'{a:+.0%} price':[project(dict(p,price=p['price']*(1+a),utilization=p['utilization']*(1+b)))[1]['npv'] for b in [-.2,-.1,0,.1,.2]] for a in [-.2,-.1,0,.1,.2]},index=['-20% utilization','-10% utilization','Base utilization','+10% utilization','+20% utilization']);st.subheader('NPV sensitivity (USD)');st.dataframe(matrix.style.format('${:,.0f}'))
with t3:
 st.warning('Workbook-based annual model: full 365-day operating years, year-end cash flows, no depreciation or financing. Federal credit is a modeling assumption, not tax advice. IRR is shown only for conventional cash flows. Payback uses annual interpolation. State tariff lookup is manual.')
 st.dataframe(pd.DataFrame([{'Assumption':k,'Value':str(v)} for k,v in p.items()]),hide_index=True)
 st.download_button('Download cash flow CSV',d.to_csv(index=False),'cash_flow.csv','text/csv')
 st.download_button('Download assumptions CSV',pd.DataFrame([p]).to_csv(index=False),'assumptions.csv','text/csv')
