from sqlib import SQLIB
sql = SQLIB(
    database='xyz',
    table='customers'
)


ddl = sql.DDL(sql)

ddl.create_table('harry', column_sql={
    "id":"INT"
})