from datetime import datetime, date, timedelta
import logging
import os

import psycopg2
from psycopg2 import sql
from psycopg2.extras import RealDictCursor


logger = logging.getLogger(__name__)
TIMEOUT = 10
from dotenv import load_dotenv
load_dotenv()

class DBClient:
    def __init__(self):
        self.conns = self.connection()
        self.cursor = self.conns.cursor()
        print("DB Init")

    def connection(self):
        passwd=os.environ.get('password')
        passwd=passwd.strip()
        if passwd is None:
            raise ValueError("Environment variable 'password' is not set")
        passwd = passwd.strip()
        print("Password ", passwd)

        # Update host, port, dbname, and user for your Aiven PostgreSQL instance
        connection = psycopg2.connect(
            connect_timeout=TIMEOUT,
            cursor_factory=RealDictCursor,
            dbname="defaultdb",
            host="pg-14e7b0eb-tonyjacobk-250a.i.aivencloud.com",
            password=passwd,
            port=19398,
            user="avnadmin",
        )
        return connection

    def broker_company_reports_in_last_few_days(self, days, nsecode, broker, date1):
        start_date = date1 - timedelta(days=days)
        end_date = date1 + timedelta(days=days)
        print("NseCode: " + nsecode + " Broker: " + broker)
        print(date1)
        query = """
            SELECT company, NSEKEY, broker, URL, recommendation, target, report_date, site
            FROM reports
            WHERE NSEKEY = %s
              AND broker = %s
              AND report_date BETWEEN %s AND %s
        """
        self.cursor.execute(query, (nsecode, broker, start_date, end_date))
        return self.cursor.fetchall()

    def get_last_n_day_data(self, days, date1):
        print("getting N days data", days)
        start_date = date1 - timedelta(days=days)
        end_date = date1 + timedelta(days=days)
        query = """
            SELECT NSEKEY, broker, URL, company
            FROM reports
            WHERE report_date BETWEEN %s AND %s
        """
        self.cursor.execute(query, (start_date, end_date))
        return self.cursor.fetchall()

    def get_last_ndays_sector_data(self, days, date1):
        start_date = date1 - timedelta(days=days)
        end_date = date1 + timedelta(days=days)
        query = """
            SELECT company
            FROM gen_reports
            WHERE report_date BETWEEN %s AND %s
        """
        self.cursor.execute(query, (start_date, end_date))
        return self.cursor.fetchall()

    def row_exists(self, broker, company, report_date, table_name="reports"):
        query = sql.SQL(
            """
            SELECT EXISTS (
                SELECT 1
                FROM {table}
                WHERE broker = %s AND company = %s AND report_date = %s
            ) AS row_exists
            """
        ).format(table=sql.Identifier(table_name))

        self.cursor.execute(query, (broker, company, report_date))
        result = self.cursor.fetchone()
        return bool(result["row_exists"]) if result else False

    def row_exists_no_comp(self, broker, recom, target):
        found = []
        query = """
            SELECT *
            FROM reports
            WHERE recommendation = %s AND broker = %s AND target = %s
        """
        self.cursor.execute(query, (recom, broker, target))
        for row in self.cursor:
            found.append(row)
        return found

    def update_name_and_code(self, old_name, new_name, code):
        print("In inside aiven", old_name, new_name, code)
        try:
            query = """
                UPDATE reports
                SET company = %s, NSEKEY = %s
                WHERE company = %s
            """
            print(old_name)
            self.cursor.execute(query, (new_name, code, old_name))
            print("Reached")
            self.conns.commit()
        except psycopg2.Error as err:
            self.conns.rollback()
            print(str(err))
            logger.error("Could not update company %s -> %s", old_name, new_name)
            logger.error("Something went wrong: %s", str(err))

    def find_no_code(self):
        try:
            query = """
                SELECT * FROM reports WHERE NSEKEY IS NULL OR NSEKEY = ''
            """
            self.cursor.execute(query)
            clist = ""
            for i in self.cursor:
                clist = clist + i["company"] + ","
            return clist
        except psycopg2.Error as err:
            self.conns.rollback()
            print(str(err))
            logger.error("Something went wrong while finding No code list: %s", str(err))
            return ""

    def insert_into_database(self, data_list, site):
        """
        Inserts data into a PostgreSQL database.

        Parameters:
        - data_list: A list of dictionaries containing data.
        - site: The site to insert into the database.

        Returns:
        - None
        """
        logger.info("Adding reports from %s into DB", site)
        print("Data list", data_list)
        print(data_list, "From aiven")
        insert_data = None
        try:
            for data in data_list:
                if isinstance(data["report-date"], date):
                    pg_date_str = data["report-date"].strftime("%Y-%m-%d")
                else:
                    report_date_str = data["report-date"].rstrip(".")
                    pg_date_str = datetime.strptime(report_date_str, "%B %d, %Y").strftime("%Y-%m-%d")

                if "RR" in data.keys() and not data["RR"]:
                    realname = data["Company"]
                    code = "SECTOR"
                else:
                    realname = data["Company"]
                    code = data["code"]

                insert_data = (
                    realname,
                    code,
                    data["broker"],
                    data["link"],
                    data["recommendation"],
                    data["target"],
                    pg_date_str,
                    site,
                )

                query = """
                    INSERT INTO reports
                        (company, NSEKEY, broker, URL, recommendation, target, report_date, site)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT DO NOTHING
                """
                self.cursor.execute(query, insert_data)

            self.conns.commit()
            print("Data inserted successfully.")

        except psycopg2.Error as err:
            self.conns.rollback()
            logger.error("Could not add this report %s", insert_data)
            logger.error("Something went wrong: %s", str(err))

    def insert_into_sector(self, datalist):
        insert_data = None
        try:
            for data in datalist:
                insert_data = (
                    data["company"],
                    data["broker"],
                    data["link"],
                    data["report-date"],
                    data["site"],
                )
                query = """
                    INSERT INTO gen_reports
                    (company, broker, URL, report_date, site)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT DO NOTHING
                """
                self.cursor.execute(query, insert_data)

            self.conns.commit()
            print("Data inserted successfully.")
        except psycopg2.Error as err:
            self.conns.rollback()
            logger.error("Could not add sector report %s", insert_data)
            logger.error("Something went wrong: %s", str(err))
    def get_connection(self):
        return self.conns
    def insert_into_codedb(self, comp_name, code):
        logger.info("Adding reports from %s into DB %s  %s", comp_name, code)
        insert_data = (comp_name, code)
        try:
            query = """
                INSERT INTO codes (company, code)
                VALUES (%s, %s)
            """
            self.cursor.execute(query, insert_data)
            self.conns.commit()
        except psycopg2.Error as err:
            self.conns.rollback()
            logger.error("Could not add this company  %s", insert_data)
            logger.error("Something went wrong: %s", str(err))


db = DBClient()
