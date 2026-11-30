import csv
import json
from stockutils import get_rows,get_broker,get_stock,get_stock_partial
csv_file="price.csv"
csv_bse="bse.csv"
def get_price(data,row_dict):
    for row in data:
        row['price']=row_dict.get(row['NSEKEY'],"")


def load_price(filename="dictprice.json"):
  with open(filename, "r", encoding="utf-8") as f:
   return json.load(f)

def get_date(rows):
    for i in rows:
        if len(i) != 0:
            return (i[1])

