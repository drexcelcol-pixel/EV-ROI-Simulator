from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

def excel_report(p,d,m):
    w=Workbook()
    s=w.active; s.title="Executive Summary"
    a=w.create_sheet("Assumptions"); i=w.create_sheet("Initial Investment")
    c=w.create_sheet("Cash Flow"); q=w.create_sheet("Audit")
    a.append(["Parameter","Value"])
    refs={}
    for k,v in p.items():
        a.append([k,v]); refs[k]=f"Assumptions!$B${a.max_row}"
        if k in ("growth","loss","price_growth","electricity_growth","fee_growth","rent_growth","tax","discount"): a.cell(a.max_row,2).number_format="0.00%"
        if k=="start": a.cell(a.max_row,2).number_format="yyyy-mm-dd"
    R=lambda k:refs[k]
    i.append(["Investment component","USD"])
    for label,f in [
        ("Equipment",f"={R('chargers')}*{R('equipment')}"),
        ("Pedestals",f"=IF({R('pedestals')},{R('chargers')}*0.5*{R('pedestal_cost')},0)"),
        ("Installation",f"={R('chargers')}*{R('installation')}"),
        ("Gross CAPEX","=SUM(B2:B4)"),
        ("Federal credit",f"=IF({R('credit')},SUM(B2:B3)*0.3,0)"),
        ("CAPEX incentives",f"={R('incentives')}"),
        ("Additional incentives",f"={R('additional')}"),
        ("Total benefits","=SUM(B6:B8)"),
        ("Net CAPEX","=MAX(B5-B9,0)"),
        ("Initial cash flow","=B9-B5")]: i.append([label,f])
    c.append(["Year","Date","Energy (kWh)","Revenue","Electricity","Service","Rent","Tax","Operating profit","Cash flow","Cumulative","Payback candidate"])
    c.append([0,f"={R('start')}-1",0,0,0,0,0,0,0,"='Initial Investment'!B11","=J2",""])
    for y in range(1,p["years"]+1):
        n=y+2; prev=n-1; exp=f"(A{n}-1)"
        c.append([f"=A{prev}+1",f"=DATE(YEAR({R('start')})+A{n}-1,12,31)",f"={R('chargers')}*{R('utilization')}*365*(1+{R('growth')})^{exp}",f"=C{n}*(1-{R('loss')})*{R('price')}*(1+{R('price_growth')})^{exp}",f"=C{n}*{R('electricity')}*(1+{R('electricity_growth')})^{exp}",f"=C{n}*{R('fee')}*(1+{R('fee_growth')})^{exp}",f"={R('rent')}*(1+{R('rent_growth')})^{exp}",f"=IF({R('loss_tax')},I{n},MAX(I{n},0))*{R('tax')}",f"=D{n}-SUM(E{n}:G{n})",f"=I{n}-H{n}",f"=K{prev}+J{n}",f'=IF(AND($J$2<0,K{prev}<0,K{n}>=0,J{n}>0),A{n}-1-K{prev}/J{n},"")'])
    end=c.max_row; flows=f"'Cash Flow'!J2:J{end}"; dates=f"'Cash Flow'!B2:B{end}"; pay=f"'Cash Flow'!L3:L{end}"
    s.append(["DrExcelBI | Investment report","Excel result","Python snapshot"])
    metrics=[
      ("Gross CAPEX","='Initial Investment'!B5",m["gross"]),
      ("Net CAPEX","='Initial Investment'!B10",m["net"]),
      ("NPV",f"=XNPV({R('discount')},{flows},{dates})",m["npv"]),
      ("IRR",f'=IF(AND(\'Cash Flow\'!J2<0,MIN(\'Cash Flow\'!J3:J{end})>=0,MAX(\'Cash Flow\'!J3:J{end})>0),IFERROR(XIRR({flows},{dates}),"N/A"),"N/A")',m["irr"]),
      ("Payback",f'=IF(COUNT({pay})=0,"N/A",MIN({pay}))',m["payback"]),
      ("Lifetime ROI",f'=IF(B3>0,SUM({flows})/B3,"N/A")',m["roi"]),
      ("Year 1 revenue","='Cash Flow'!D3",float(d.Revenue.iloc[1])),
      ("Year 1 operating profit","='Cash Flow'!I3",float(d.Operating_profit.iloc[1]))]
    q.append(["Metric","Excel","Python snapshot","Difference","Check"])
    for n,(label,f,v) in enumerate(metrics,2):
        s.append([label,f,v if v is not None else "N/A"])
        q.append([label,f"='Executive Summary'!B{n}",f"='Executive Summary'!C{n}",f'=IF(AND(ISNUMBER(B{n}),ISNUMBER(C{n})),B{n}-C{n},"")',f'=IF(AND(ISNUMBER(B{n}),ISNUMBER(C{n})),IF(ABS(D{n})<0.0001,"OK","REVIEW"),IF(B{n}=C{n},"OK","REVIEW"))'])
        for sh in (s,q):
            for col in range(2, min(sh.max_column,4)+1): sh.cell(n,col).number_format="0.00%" if label in ("IRR","Lifetime ROI") else "#,##0.00"
    q.append(["Annual cash flow checks","Excel","Python snapshot","Difference","Check"])
    for idx,v in enumerate(d.Cash_flow,2):
        n=q.max_row+1
        q.append([f"Year {idx-2}",f"='Cash Flow'!J{idx}",float(v),f"=B{n}-C{n}",f'=IF(ABS(D{n})<0.0001,"OK","REVIEW")'])
    s.append(["Notes","USD; annual model; dates as in Python."])
    s.append(["Audit","Open in Excel to recalculate; Python values are frozen."])
    s.append(["Horizon","Exported years fixed; change horizon in app and export again."])
    for sh in w:
        sh.freeze_panes="B2"; sh.sheet_view.showGridLines=False
        for cell in sh[1]:
            cell.fill=PatternFill("solid",fgColor="123653");cell.font=Font(color="FFFFFF",bold=True);cell.alignment=Alignment(wrap_text=True)
        sh.row_dimensions[1].height=30
        for col in range(1,sh.max_column+1):
            sh.column_dimensions[get_column_letter(col)].width=34 if col==1 else (24 if sh!=c else 19)
        for row in sh.iter_rows(min_row=2):
            for cell in row:
                if cell.row%2==0: cell.fill=PatternFill("solid",fgColor="EDF4F8")
                if cell.data_type=="f": cell.font=Font(color="123653")
                elif sh==a and cell.column==2: cell.font=Font(color="1763B0")
    for row in c.iter_rows(min_row=2):
        row[1].number_format="yyyy-mm-dd"
        for cell in row[2:]: cell.number_format="#,##0.00"
    for cell in i["B"][1:]: cell.number_format="#,##0.00"
    a.column_dimensions["A"].width=32
    s.column_dimensions["B"].width=48
    out=BytesIO();w.save(out);return out.getvalue()
