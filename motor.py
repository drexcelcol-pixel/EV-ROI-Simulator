from datetime import date,timedelta
import numpy as np
import pandas as pd
from scipy.optimize import brentq

def project(p):
 n=p['chargers']; equip=n*(p['equipment']+(.5*p['pedestal_cost'] if p['pedestals'] else 0)); gross=equip+n*p['installation']; credit=equip*.3 if p['credit'] else 0; benefits=credit+p['incentives']+p['additional']; initial=benefits-gross
 rows=[dict(Year=0,Date=p['start']-timedelta(days=1),Energy=0,Revenue=0,Electricity=0,Service=0,Rent=0,Tax=0,Operating_profit=0,Cash_flow=initial)]
 for y in range(p['years']):
  e=n*p['utilization']*365*(1+p['growth'])**y; rev=e*(1-p['loss'])*p['price']*(1+p['price_growth'])**y; el=e*p['electricity']*(1+p['electricity_growth'])**y; fee=e*p['fee']*(1+p['fee_growth'])**y; rent=p['rent']*(1+p['rent_growth'])**y; profit=rev-el-fee-rent; tax=profit*p['tax'] if p['loss_tax'] else max(profit,0)*p['tax']; rows.append(dict(Year=y+1,Date=date(p['start'].year+y,12,31),Energy=e,Revenue=rev,Electricity=el,Service=fee,Rent=rent,Tax=tax,Operating_profit=profit,Cash_flow=profit-tax))
 df=pd.DataFrame(rows); df['Cumulative']=df.Cash_flow.cumsum(); t=np.array([(d-rows[0]['Date']).days/365 for d in df.Date]); f=df.Cash_flow.to_numpy(); npv=lambda r: float(np.sum(f/(1+r)**t)); irr=None
 if f[0]<0 and np.all(f[1:]>=0) and np.any(f[1:]>0):
  try: irr=brentq(npv,-.999,1000)
  except ValueError: pass
 pay=None
 if initial<0:
  for i in range(1,len(f)):
   if df.Cumulative.iloc[i]>=0 and f[i]>0: pay=i-1-df.Cumulative.iloc[i-1]/f[i];break
 net=max(-initial,0); return df,dict(gross=gross,benefits=benefits,net=net,npv=npv(p['discount']),irr=irr,payback=pay,roi=float(f.sum()/net) if net else None)

DEFAULT=dict(chargers=8,equipment=62500,pedestals=False,pedestal_cost=425,installation=50000,credit=False,incentives=0,additional=0,start=date(2026,1,25),years=15,utilization=450,growth=.07,loss=0,price=.51,price_growth=0,electricity=.166,electricity_growth=0,fee=.1,fee_growth=.03,rent=0,rent_growth=0,tax=.25,loss_tax=True,discount=.1)
