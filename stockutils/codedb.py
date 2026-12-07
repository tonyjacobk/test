import pymysql
from .file_utils import read_first_line
from .aiven import  db
import logging
import os
logger = logging.getLogger(__name__)
timeout = 10
class CodeClient:
 def __init__(self):
  self.conn=db.get_connection()
  self.cursor=self.conn.cursor()
  print("CodeDB Init")

 def mconnect(self):
  connection=connect() 
  return connection




 def get_comp(self,code):
      query = f"""
            SELECT company
            FROM codes
            WHERE code  = %s
           """
      self.cursor.execute(query, (code))
      result = self.cursor.fetchone()
      return(result)
      print(code,result)
 def field_exists(self,var,field):

    query = f"""
        SELECT EXISTS (
            SELECT 1
            FROM codes
            WHERE {field}  = %s
        ) AS row_exists
    """
    self.cursor.execute(query, (var,))
    result = self.cursor.fetchone()
    return result 
      

 def insert_into_codedb(self,comp_name, code):
  logger.info("Adding codes to  DB %s  %s",comp_name,code)
  try:
 
    query = ("INSERT  INTO codes  (company, code) "
 "VALUES (%s, %s)")

 # Execute the query
    insert_data=(comp_name,code)
    self.cursor.execute(query, insert_data)
    self.conn.commit()


  except pymysql.connect.Error as err:
    logger.error("Could not add this to database %s %s",comp_name,code)
    logger.error("Something went wrong: %s",str(err))

 def create_dictionary(self):
    data_dict = {}
    self.cursor.execute("SELECT code, company FROM codes")
    rows = self.cursor.fetchall()
    # Populate dictionary
    for row  in rows:
        data_dict[row['code']] = row['company']

    return data_dict


 def check_num(self):
    query = f"SELECT COUNT(*) FROM codes;"
    cursor.execute(query)
    # Fetch the result (which will be a single row containing the count)
    result = cursor.fetchone()
    print(result)
    total_rows = result[0]
    print(total_rows)
 def check_for_comp_partial(self,comp):
    search_term=f"%{comp}%"
    query = f"""
            SELECT *
            FROM codes
            WHERE company LIKE %s
           """
    self.cursor.execute(query, (search_term))
    result = self.cursor.fetchone()
    return(result)


coddb=CodeClient()
