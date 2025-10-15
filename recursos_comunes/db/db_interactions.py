import pandas as pd
from sqlalchemy import engine, text
import json
import math


def read_sql_query(query: str, engine: engine) -> pd.DataFrame:
    "Entrega un df con la query entregada, necesita un engine creado por connect_sqlserver"
    try:
        df = pd.read_sql(query, engine)
        return df
    except Exception as e:
        print(f'Error ejecutando la consulta: {e}')
        return pd.DataFrame()
    

def drop_sql_table(table_name: str, engine: engine) -> None:
    "Elimina una tabla en la base de datos, necesita un engine creado por connect_sqlserver"
    try:
        with engine.begin() as conn:
            conn.execute(text(f"IF OBJECT_ID('dbo.{table_name}', 'U') IS NOT NULL DROP TABLE dbo.{table_name};"))

        return  print(f'{table_name} ha sido eliminada correctamente')
    
    except Exception as e:
        print(f'Error eliminando la tabla {table_name}: {e}')


def crear_insert_str(column_list: list, variable_types: list) -> str:
    "Crea el string para el insert de la tabla SQL a partir de un df"

    dict_v_type = {
        0: "NVARCHAR(50)",
        1: "NVARCHAR(MAX)",
    }
    
    insert_str = f"{column_list[0]} {dict_v_type[variable_types[0]]} PRIMARY KEY,\n"
    column_list = column_list[1:]
    variable_types = variable_types[1:]
    for col, var_type in zip(column_list, variable_types):
        insert_str += f"{col} {dict_v_type[var_type]},\n"

    return insert_str.rstrip(',\n')


def create_sql_table(table_name: str, table_variables: str, engine: engine) -> None:
    "Crea una tabla en la base de datos, necesita un engine creado por connect_sqlserver"
    try:
        with engine.begin() as conn:
            conn.execute(text(f"""IF OBJECT_ID('dbo.{table_name}', 'U') IS NULL 
                BEGIN CREATE TABLE dbo.{table_name}(
                {table_variables});
                END;"""))
            
            return print(f'Tabla {table_name} creada exitosamente.')

    except Exception as e:
        print(f'Error creando la tabla: {e}')


def insert_values_sql_table(table_name: str, df: pd.DataFrame, engine: engine, insertion_type: str) -> None:
    """
    Inserta los valores de un DataFrame en una tabla.
    Usa MERGE para hacer upsert (insert/update).
    insertion_type = insert or update.
    insert mete todos los valores, update actualiza viejos he inserta nuevos
    """
    update_set_str = ", ".join([f"{col} = :{col}" for col in df.columns])

    try:
        with engine.begin() as conn:
            for _, row in df.iterrows():
                params = {col: row[col] for col in df.columns}
                # Nos aseguramos de convertir los diccionarios y listas a strings
                for k, v in params.items():
                    if isinstance(v, (dict, list)):
                        params[k] = json.dumps(v)      # dict/list → JSON string
                    elif isinstance(v, float) and math.isnan(v):
                        params[k] = None               # NaN → NULL

                source_select = ", ".join([f":{col} AS {col}" for col in df.columns])
                update_set_str = ", ".join([f"target.{col} = source.{col}" for col in df.columns[1:]])
                
                if insertion_type == 'update':
                    conn.execute(
                        text(f"""
                        MERGE dbo.{table_name} AS target
                        USING (SELECT {source_select}) AS source
                        ON target.{df.columns[0]} = source.{df.columns[0]}
                        WHEN MATCHED THEN 
                            UPDATE SET
                                {update_set_str}
                        WHEN NOT MATCHED THEN
                            INSERT ({', '.join(df.columns)})
                            VALUES ({', '.join([f':{col}' for col in df.columns])});
                        """),
                        params
                    )      
                elif insertion_type == 'insert':
                    conn.execute(
                        text(f"""
                            INSERT INTO dbo.{table_name} ({', '.join(df.columns)})
                            VALUES ({', '.join([f':{col}' for col in df.columns])})
                        """),
                        params
                    )
                else:
                    print('El parámetro insertion_type ingresado no es válido, debe ser uno de los siguientes [insert, update]')
        print(f"Valores insertados/actualizados exitosamente en la tabla {table_name}.")

    except Exception as e:
        print(f"Error al insertar/actualizar en {table_name}: {e}")


    except Exception as e:
        print(f"Error insertando valores en la tabla {table_name}: {e}")


def generar_set_clause(engine: engine, tabla_target: str, tabla_source: str) -> str:
    query_cols = text(f"""
        SELECT COLUMN_NAME
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_NAME = :tabla
        ORDER BY ORDINAL_POSITION
    """)

    try:
        with engine.connect() as conn:
            cols_target = [row[0] for row in conn.execute(query_cols, {'tabla': tabla_target})]
            cols_source = [row[0] for row in conn.execute(query_cols, {'tabla': tabla_source})]

        # tomar solo las columnas en común
        comunes = [c for c in cols_target if c in cols_source]

        set_clause = ', '.join([f"target.[{c}] = source.[{c}]" for c in comunes[1:]])
        return set_clause
    
    except Exception as e:
        return print(f'No se ha podido general la set_caluse: {e}')
    

def obtener_columnas_comunes(engine, tabla_target: str, tabla_source: str):
    """
    Devuelve una lista con los nombres de las columnas que existen en ambas tablas.
    """

    # Consulta para obtener columnas de una tabla
    query_cols = text("""
        SELECT COLUMN_NAME
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_NAME = :tabla
        ORDER BY ORDINAL_POSITION
    """)

    try:
        with engine.connect() as conn:
            cols_target = [row[0] for row in conn.execute(query_cols, {'tabla': tabla_target})]
            cols_source = [row[0] for row in conn.execute(query_cols, {'tabla': tabla_source})]

        # Intersección conservando el orden de la tabla destino
        columnas_comunes = [c for c in cols_target if c in cols_source]

        return columnas_comunes

    except Exception as e:
        return print(f'No se ha logrado obtener las columnas comunes de las tablas {tabla_target} y {tabla_source}: {e}')

def compara_tablas_sql(engine: engine, tabla_target: str, tabla_source: str, primary_key: str, columnas_comunes: list[str] = None) -> None:
    # Compara una stagin table con una transactional table
    set_clause = generar_set_clause(engine, tabla_target, tabla_source)

    if columnas_comunes is None:
        columnas_comunes = obtener_columnas_comunes(engine, tabla_target, tabla_source)
    cols_insert = ', '.join(columnas_comunes)
    vals_insert = ', '.join([f"source.[{c}]" for c in columnas_comunes])

    try:
        with engine.begin() as conn:
            conn.execute(
                text(f"""
                MERGE dbo.{tabla_target} AS target
                USING dbo.{tabla_source} AS source
                ON target.{primary_key} = source.{primary_key}  -- clave primaria
                WHEN MATCHED THEN
                    UPDATE SET 
                        {set_clause}
                WHEN NOT MATCHED BY TARGET THEN
                    INSERT ({cols_insert})
                    VALUES ({vals_insert});
                """))
            return print(f'Tablas comparadas exitosamente: {tabla_target} ha sido actualiza correctamente')

    except Exception as e:
        print(f'No se logró isertar datos en tabla {tabla_target} desde {tabla_source}: {e}')