from datetime import datetime, timedelta
import logging
from math import ceil

import psycopg2
from psycopg2 import sql
from psycopg2.extras import RealDictCursor
from stockutils import db 
logger = logging.getLogger(__name__)

TIMEOUT = 10
PER_PAGE = 20
cursor=db.cursor



def row_exists(broker, company, date, table_name="reports"):
    query = sql.SQL(
        """
        SELECT EXISTS (
            SELECT 1
            FROM {table}
            WHERE broker = %s AND company = %s AND report_date = %s
        ) AS row_exists
        """
    ).format(table=sql.Identifier(table_name))

    try:
        cursor.execute(query, (broker, company, date))
        result = cursor.fetchone()
        return bool(result["row_exists"]) if result else False
    finally:
        pass

def row_exists_no_comp(broker, recom, target):
    query = """
        SELECT nsekey AS "NSEKEY", broker, url AS "URL",company,recommendation,target,report_date,site
        FROM reports
        WHERE recommendation = %s AND broker = %s AND target = %s
    """
    try:
        cursor.execute(query, (recom, broker, target))
        return cursor.fetchall()
    finally:
       pass

def get_rows(pageNo, per_page=PER_PAGE):
    per_page = per_page or PER_PAGE
    try:
        cursor.execute("SELECT COUNT(*) AS count FROM reports")
        total_rows = cursor.fetchone()["count"]
        total_pages = ceil(total_rows / per_page) if total_rows else 0
        offset = (pageNo - 1) * per_page

        cursor.execute(
            """
            SELECT nsekey AS "NSEKEY", broker, url AS "URL",company,recommendation,target,report_date,site
            FROM reports
            ORDER BY report_date DESC, broker
            LIMIT %s OFFSET %s
            """,
            (per_page, offset),
        )
        data = cursor.fetchall()
        return data, total_pages
    finally:
        pass

def get_broker(pageNo, per_page, broker):
    per_page = per_page or PER_PAGE
    ibrk = f"%{broker}%"
    try:
        cursor.execute(
            "SELECT COUNT(*) AS count FROM reports WHERE broker ILIKE %s",
            (ibrk,),
        )
        total_rows = cursor.fetchone()["count"]
        total_pages = ceil(total_rows / per_page) if total_rows else 0
        offset = (pageNo - 1) * per_page

        cursor.execute(
            """
            SELECT nsekey AS "NSEKEY", broker, url AS "URL",company,recommendation,target,report_date,site
            FROM reports
            WHERE broker ILIKE %s
            ORDER BY report_date DESC
            LIMIT %s OFFSET %s
            """,
            (ibrk, per_page, offset),
        )
        data = cursor.fetchall()
        return data, total_pages
    finally:
        pass


def get_stock(pageNo, per_page, stock):
    per_page = per_page or PER_PAGE
    try:
        cursor.execute(
            "SELECT COUNT(*) AS count FROM reports WHERE company ILIKE  %s",
            (stock,),
        )
        total_rows = cursor.fetchone()["count"]
        total_pages = ceil(total_rows / per_page) if total_rows else 0
        offset = (pageNo - 1) * per_page

        cursor.execute(
            """
            SELECT nsekey AS "NSEKEY", broker, url AS "URL",company,recommendation,target,report_date,site
            FROM reports
            WHERE company ILIKE  %s
            ORDER BY report_date DESC
            LIMIT %s OFFSET %s
            """,
            (stock, per_page, offset),
        )
        data = cursor.fetchall()
        return data, total_pages
    finally:
        pass


def get_stock_partial(pageNo, per_page, stock):
    print("In get stock partial")
    per_page = per_page or PER_PAGE
    istock = f"%{stock}%"
    try:
        cursor.execute(
            "SELECT COUNT(*) AS count FROM reports WHERE company ILIKE %s",
            (istock,),
        )
        total_rows = cursor.fetchone()["count"]
        print(total_rows)
        total_pages = ceil(total_rows / per_page) if total_rows else 0
        offset = (pageNo - 1) * per_page
        print(offset)
        cursor.execute(
            """
            SELECT nsekey AS "NSEKEY", broker, url AS "URL",company,recommendation,target,report_date,site
            FROM reports
            WHERE company ILIKE %s
            ORDER BY report_date DESC
            LIMIT %s OFFSET %s
            """,
            (istock, per_page, offset),
        )
        data = cursor.fetchall()
        return data, total_pages
    finally:
        pass


def is_present(cur, comp, brok, date_str):
    base_date = datetime.strptime(date_str, "%Y-%m-%d")
    start_date = (base_date - timedelta(days=10)).date()
    end_date = (base_date + timedelta(days=10)).date()
    query = """
        SELECT nsekey AS "NSEKEY", broker, url AS "URL",company,recommendation,target,report_date,site
        FROM reports
        WHERE company = %s
          AND broker = %s
          AND report_date BETWEEN %s AND %s
    """

    try:
        cur.execute(query, (comp, brok, start_date, end_date))
        rows = cur.fetchall()
        if rows:
            return True, rows
        return False, []
    finally:
      pass

def add_company(company, broker, URL, report_date, recomm, target, site, nsekey):
    try:
        cursor.execute(
            """
            INSERT INTO reports
                (company, broker, url, report_date, recommendation, target, site, nsekey)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (company, broker, URL, report_date, recomm, target, site, nsekey),
        )
        conn.commit()
    except psycopg2.Error:
        conn.rollback()
        raise
    finally:
      pass
