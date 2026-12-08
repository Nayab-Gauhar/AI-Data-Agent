import psycopg2
import os
from dotenv import load_dotenv
load_dotenv()

class DatabaseUtils:

    def __init__(self,db_config):
        self.db_config = db_config
        try:
            self.connection = psycopg2.connect(**db_config)
        except Exception as e:
            print(f"Error connecting to the Database :{e}")
            self.connection = None
        
    def schema_detail(self,schema_name):

        schema_info_context = ""

        connection = self.connection
        cursor = connection.cursor()

        schema_info_context = f"Database Schema: {schema_name}\n"
        #all things under iske
        try:
            cursor.execute("select table_name from information_schema.tables where table_schema = %s",(schema_name,))
            
            table_list = cursor.fetchall()

            for table in table_list:
                table_name = table[0]
                schema_info_context += f"\nTable: {table_name}\n"

                #Adding Column and Data Types
                cursor.execute("select column_name,data_type from information_schema.columns where table_name = %s",(table_name,))

                column_list = cursor.fetchall()
                
                for column in column_list:
                    column_name = column[0]
                    data_type = column[1]
                    schema_info_context = f"{schema_info_context} Column: {column_name}, Data Type: {data_type}\n"
                
                #Adding Sample Data
                cursor.execute(f"SELECT * FROM {schema_name}.{table_name} LIMIT 5;")
                sample_data = cursor.fetchall()

                schema_info_context = f"{schema_info_context} Sample Data:\n"
                for row in sample_data:
                    schema_info_context = f"{schema_info_context}   {row}\n"

        
        except Exception as e:
            print(f"Error fetching the shcema details: {e}")
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

        return schema_info_context

    def execute_sql(self,query):
        connection = self.connection

        try:
            if connection is None:
                raise Exception("Database connection is not established.")    
            connection.set_session(readonly=True)

            cursor = connection.cursor()

            cursor.execute("SET LOCAL statement_timeout = 10000") #local current transaction timeout to 10 seconds ke liye hai
            cursor.execute(query)
            
            result = cursor.fetchall()
            
            return str(result)

        except Exception as e:
            print(f"Error Executing query: {e}")
            return None
        #ab yahan band krenge
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()


# obj = DatabaseUtils({
#     "host": os.environ['host'],
#     "port": int(os.environ['port']),
#     "database": os.environ['database'],
#     "user": os.environ['user'],
#     "password": os.environ['password'],
# })

# result = obj.schema_detail("public")


# with open('schema_details.csv','w') as f:
#     f.write(result)

