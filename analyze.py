"""Reproduce observed inventory metrics and explicit stock-cover diagnostics."""
# Reads the supplied CSV and writes separate validation summaries; Power BI assets are not modified.
import argparse
import csv
import json
from collections import defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path
from statistics import median

CATEGORY_MAP = {'board games':'Board Games','Puzles':'Puzzles',
                'Dolls & Accessories':'Dolls','Action_Figures':'Action Figures'}


def analyze(input_path, output_dir):
    required={'ProductID','ProductName','Category','StoreID','Date','UnitsSold',
              'UnitsInStock','UnitCost','UnitPrice','Season'}
    with input_path.open(encoding='utf-8-sig',newline='') as handle:
        reader=csv.DictReader(handle)
        if required.difference(reader.fieldnames or []):
            raise ValueError('Missing required columns.')
        rows=list(reader)
    if not rows:
        raise ValueError('No inventory records.')
    keys=set(); known=defaultdict(list); sales=defaultdict(list)
    changed=missing=zeros=0
    for line,row in enumerate(rows,start=2):
        if any(not row[field].strip()for field in required-{'UnitsInStock'}):
            raise ValueError(f'Missing required value at CSV line {line}')
        row['Week']=date.fromisoformat(row['Date'])
        key=(row['ProductID'],row['StoreID'],row['Date'])
        if key in keys:
            raise ValueError(f'Duplicate product/store/week at CSV line {line}')
        keys.add(key)
        row['UnitsSold']=int(row['UnitsSold'])
        for field in ['UnitCost','UnitPrice']:
            row[field]=Decimal(row[field])
            if not row[field].is_finite() or row[field]<0:
                raise ValueError(f'Invalid {field} at CSV line {line}')
        if row['UnitsSold']<0:
            raise ValueError(f'Negative units at CSV line {line}')
        row['CleanCategory']=CATEGORY_MAP.get(row['Category'],row['Category'])
        if row['CleanCategory']not in {'Action Figures','Puzzles','Dolls','Board Games'}:
            raise ValueError(f'Unexpected category at CSV line {line}')
        changed+=row['Category']!=row['CleanCategory']
        stock=Decimal(row['UnitsInStock'])if row['UnitsInStock'].strip()else None
        if stock is not None and(not stock.is_finite()or stock<0):
            raise ValueError(f'Invalid stock at CSV line {line}')
        row['OriginalStock']=stock
        missing+=stock is None;zeros+=stock==0
        group=(row['ProductID'],row['StoreID'],row['Season'])
        if stock is not None:known[group].append(stock)
        sales[group].append(row['UnitsSold'])
    groups=defaultdict(list)
    for row in rows:
        group=(row['ProductID'],row['StoreID'],row['Season'])
        if not known[group]:
            raise ValueError('Cannot impute a product/store/season group with no observed stock.')
        row['CleanStock']=row['OriginalStock']if row['OriginalStock']is not None else median(known[group])
        row['ExpectedWeeklyUnits']=Decimal(sum(sales[group]))/len(sales[group])
        row['BelowOneWeek']=row['CleanStock']<row['ExpectedWeeklyUnits']
        row['Revenue']=row['UnitsSold']*row['UnitPrice']
        row['GrossProfit']=row['UnitsSold']*(row['UnitPrice']-row['UnitCost'])
        for dimension,segment in [('product',row['ProductName']),('category',row['CleanCategory']),
                                  ('season',row['Season']),('store',row['StoreID']),('year',str(row['Week'].year))]:
            groups[(dimension,segment)].append(row)

    def summarize(records):
        revenue=sum((r['Revenue']for r in records),Decimal(0))
        profit=sum((r['GrossProfit']for r in records),Decimal(0))
        units=sum(r['UnitsSold']for r in records)
        stock=sum((r['CleanStock']for r in records),Decimal(0))
        weeks=len({r['Date']for r in records})
        return {'records':len(records),'weeks':weeks,'units_sold':units,
                'revenue':float(revenue),'gross_profit':float(profit),
                'gross_margin_pct':float(100*profit/revenue)if revenue else None,
                'mean_weekly_units_per_product_store':units/len(records),
                'mean_stock_per_product_store_week':float(stock/len(records)),
                'average_weekly_segment_sales':units/weeks,
                'average_weekly_segment_stock':float(stock/weeks),
                'below_one_week_cover_records':sum(r['BelowOneWeek']for r in records),
                'below_one_week_cover_pct':100*sum(r['BelowOneWeek']for r in records)/len(records)}
    total=summarize(rows)
    summaries={dimension:[]for dimension in ['product','category','season','store','year']}
    for(dimension,segment),records in sorted(groups.items()):
        summaries[dimension].append({'segment':segment,**summarize(records)})
    for dimension,records in summaries.items():
        if sum(r['records']for r in records)!=len(rows)or sum(r['units_sold']for r in records)!=total['units_sold']:
            raise ValueError(f'Count reconciliation failed: {dimension}')
        if abs(sum(r['revenue']for r in records)-total['revenue'])>.00001:
            raise ValueError(f'Revenue reconciliation failed: {dimension}')
    seasons={r['segment']:r for r in summaries['season']}
    regular=seasons.get('Regular');holiday=seasons.get('Holiday Season')
    summary={**total,'unique_product_store_week_keys':len(keys),
             'products':len({r['ProductID']for r in rows}),'stores':len({r['StoreID']for r in rows}),
             'date_min':min(r['Date']for r in rows),'date_max':max(r['Date']for r in rows),
             'missing_stock_rows':missing,'category_rows_normalized':changed,'observed_zero_stock_rows':zeros,
             'holiday_sales_lift_vs_regular':holiday['mean_weekly_units_per_product_store']/regular['mean_weekly_units_per_product_store']if holiday and regular and regular['mean_weekly_units_per_product_store']else None,
             'holiday_stock_lift_vs_regular':holiday['mean_stock_per_product_store_week']/regular['mean_stock_per_product_store_week']if holiday and regular and regular['mean_stock_per_product_store_week']else None,
             'reconciliation':'passed',
             'note':'Missing stock uses same-product/store/season median. Below-one-week cover uses in-sample seasonal mean sales; it is not measured unmet demand or a forecast.'}
    output_dir.mkdir(parents=True,exist_ok=True)
    for dimension,records in summaries.items():
        with(output_dir/f'{dimension}-summary.csv').open('w',encoding='utf-8',newline='')as handle:
            writer=csv.DictWriter(handle,fieldnames=list(records[0]));writer.writeheader();writer.writerows(records)
    (output_dir/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    return summary,summaries


if __name__=='__main__':
    base=Path(__file__).resolve().parent
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',type=Path,default=base/'inventory.csv')
    parser.add_argument('--output',type=Path,default=base/'analysis'/'output')
    args=parser.parse_args()
    summary,_=analyze(args.input,args.output)
    print(json.dumps(summary,indent=2))
