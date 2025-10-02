import pymysql
from rich.console import Console
from rich.markup import escape

console = Console()

class SQLIB:
    """
    SQLIB: Lightweight wrapper for MySQL with Pydantic-like validation.

    Provides easy access to database, table operations, and DDL manipulations.
    """

    def __init__(self, host='localhost', user='root', password='1234yahihai', port=3307, database=None, table=None):
        """
        Initialize SQLIB instance.

        Args:
            host (str): Database host. Default 'localhost'.
            user (str): Database user. Default 'root'.
            password (str): Database password. Default '1234yahihai'.
            port (int): Database port. Default 3307.
            database (str): Database name. Must provide.
            table (str): Table name. Must provide.
        
        Raises:
            ValueError: If database or table not provided.
        """
        if database is None or table is None:
            raise ValueError("Parameters can't be empty")

        self.host = host
        self.user = user
        self.password = password
        self.port = port
        self.database = database
        self.table = table

        self.conn = pymysql.connect(
            host=self.host,
            user=self.user,
            password=self.password,
            database=self.database,
            port=self.port
        )
        self.cursor = self.conn.cursor()

    def _resolve_table(self, table):
        """
        Resolve table name: provided or default.

        Args:
            table (str, optional): Table name to resolve. Defaults to None.

        Returns:
            str: Resolved table name.
        """
        return table or self.table

    def set_database(self, database=None):
        """
        Set or change the active database.

        Args:
            database (str): Database name to set.
        
        Raises:
            ValueError: If database is not provided.
        """
        if database is None:
            raise ValueError("Database need to be filled")
        self.database = database
    
    def set_table(self, table=None):
        """
        Set or change the active table.

        Args:
            table (str): Table name to set.
        
        Raises:
            ValueError: If table is not provided.
        """
        if table is None:
            raise ValueError("Table name can't be empty")
        self.table = table
    
    def get_config(self):
        """
        Get current connection and configuration details.

        Returns:
            dict: Host, user, password, port, database, table.
        """
        return {
            'host': self.host,
            'user': self.user,
            'password': self.password,
            'port': self.port,
            'database': self.database,
            'table': self.table
        }
    
    def get_table_info(self, table=None):
        """
        Get column info and data of a table.

        Args:
            table (str, optional): Table name to inspect. Defaults to None.
        
        Returns:
            list[dict]: List of rows as dictionaries with column names as keys.
        
        Raises:
            ValueError: If table not found.
        """
        try:
            table = self._resolve_table(table)
            self.cursor.execute("SHOW TABLES;")
            tables = {row[0] for row in self.cursor.fetchall()}

            if table not in tables:
                raise ValueError(f"{table} is not found in database")

            self.cursor.execute(f"DESC `{table}`;")
            cols = [col[0] for col in self.cursor.description]
            rows = self.cursor.fetchall()
            return [dict(zip(cols, row)) for row in rows]

        except pymysql.MySQLError:
            table = self._resolve_table(table)
            raise ValueError(f"{table} is not found in {self.database}")

    def close_sql(self):
        """
        Close cursor and connection.
        """
        if hasattr(self, 'cursor') and self.cursor:
            self.cursor.close()
        if hasattr(self, 'conn') and self.conn:
            self.conn.close()

    class DDL:
        """
        SQLIB DDL helper class for database and table schema operations.
        """
        def __init__(self, parent):
            """
            Initialize DDL helper.

            Args:
                parent (SQLIB): Parent SQLIB instance.
            """
            self.parent = parent
            self.conn = parent.conn
            self.cursor = parent.cursor

        def _resolve_db(self, database):
            """
            Resolve database name: provided or parent default.

            Args:
                database (str, optional): Database name to resolve.
            
            Returns:
                str: Resolved database name.
            """
            return database or self.parent.database

        def _resolve_table(self, table):
            """
            Resolve table name: provided or parent default.

            Args:
                table (str, optional): Table name to resolve.
            
            Returns:
                str: Resolved table name.
            """
            return table or self.parent.table

        def create_table(self, table=None, column_sql=None):
            """
            Create a table if not exists.

            Args:
                table (str, optional): Table name. Defaults to None.
                column_sql (dict): Dictionary of columns and types, e.g. {"id":"INT"}.
            
            Raises:
                ValueError: If table or column_sql not valid.
            """
            table = self._resolve_table(table)
            if not table:
                raise ValueError("[red]Table name required[/red]")
            if not column_sql or not isinstance(column_sql, dict):
                raise ValueError("[red]column_sql must be dict type[/red]")

            cols = ", ".join([f"`{col}` {dtype}" for col, dtype in column_sql.items()])
            query = f"CREATE TABLE IF NOT EXISTS `{table}` ({cols});"
            self.cursor.execute(query)
            self.conn.commit()
            console.print(f"[bold green]Table `{table}` created ✅[/bold green]")

        def drop_table(self, table=None):
            """
            Drop table if exists.

            Args:
                table (str, optional): Table name. Defaults to None.
            """
            table = self._resolve_table(table)
            if not table:
                raise ValueError("[red]Table name required[/red]")
            query = f"DROP TABLE IF EXISTS `{table}`;"
            self.cursor.execute(query)
            self.conn.commit()
            console.print(f"[bold red]Table `{table}` dropped 🗑️[/bold red]")

        def truncate_table(self, table=None):
            """
            Truncate all data from table.

            Args:
                table (str, optional): Table name. Defaults to None.
            """
            table = self._resolve_table(table)
            if not table:
                raise ValueError("[red]Table name required[/red]")
            query = f"TRUNCATE TABLE `{table}`;"
            self.cursor.execute(query)
            self.conn.commit()
            console.print(f"[yellow]Table `{table}` truncated ✨[/yellow]")

        def rename_table(self, name, table=None):
            """
            Rename a table.

            Args:
                name (str): New table name.
                table (str, optional): Current table name. Defaults to None.
            
            Raises:
                ValueError: If current or new table name not provided.
            """
            table = self._resolve_table(table)
            if not table or not name:
                raise ValueError("[red]Current and new table names required[/red]")
            query = f"RENAME TABLE `{table}` TO `{name}`;"
            self.cursor.execute(query)
            self.conn.commit()
            console.print(f"[cyan]Table `{table}` renamed to `{name}` 🔄[/cyan]")

        def add_column(self, column_sql, table=None):
            """
            Add columns to table.

            Args:
                column_sql (dict): Dictionary of columns and types to add.
                table (str, optional): Table name. Defaults to None.
            
            Raises:
                ValueError: If table or column_sql invalid.
            """
            table = self._resolve_table(table)
            if not table:
                raise ValueError("[red]Table name required[/red]")
            if not column_sql or not isinstance(column_sql, dict):
                raise ValueError("[red]column_sql must be dict like {'col':'TYPE'}[/red]")
            for col, dtype in column_sql.items():
                query = f"ALTER TABLE `{table}` ADD COLUMN `{col}` {dtype};"
                self.cursor.execute(query)
            self.conn.commit()
            console.print(f"[bold green]Columns added to `{table}` ✅[/bold green]")

        def drop_column(self, columns, table=None):
            """
            Drop columns from table.

            Args:
                columns (list[str]): List of column names to drop.
                table (str, optional): Table name. Defaults to None.
            """
            table = self._resolve_table(table)
            if not table:
                raise ValueError("[red]Table name required[/red]")
            for col in columns:
                query = f"ALTER TABLE `{table}` DROP COLUMN `{col}`;"
                self.cursor.execute(query)
            self.conn.commit()
            console.print(f"[bold red]Columns {columns} dropped from `{table}` 🗑️[/bold red]")

        def modify_column(self, column_sql, table=None):
            """
            Modify existing columns' data types.

            Args:
                column_sql (dict): Dictionary of columns and new types.
                table (str, optional): Table name. Defaults to None.
            """
            table = self._resolve_table(table)
            if not table:
                raise ValueError("[red]Table name required[/red]")
            for col, dtype in column_sql.items():
                query = f"ALTER TABLE `{table}` MODIFY COLUMN `{col}` {dtype};"
                self.cursor.execute(query)
            self.conn.commit()
            console.print(f"[bold yellow]Columns modified in `{table}` 🔧[/bold yellow]")

        def create_database(self, database=None):
            """
            Create a database if not exists.

            Args:
                database (str, optional): Database name. Defaults to parent database.
            """
            database = self._resolve_db(database)
            if not database:
                raise ValueError("[red]Database name required[/red]")
            query = f"CREATE DATABASE IF NOT EXISTS `{database}`;"
            self.cursor.execute(query)
            self.conn.commit()
            console.print(f"[bold green]Database `{database}` created ✅[/bold green]")

        def drop_database(self, database=None):
            """
            Drop database if exists.

            Args:
                database (str, optional): Database name. Defaults to parent database.
            """
            database = self._resolve_db(database)
            if not database:
                raise ValueError("[red]Database name required[/red]")
            query = f"DROP DATABASE IF EXISTS `{database}`;"
            self.cursor.execute(query)
            self.conn.commit()
            console.print(f"[bold red]Database `{database}` dropped 🗑️[/bold red]")

        def create_index(self, index_name, columns, table=None, unique=False):
            """
            Create an index on a table.

            Args:
                index_name (str): Name of the index.
                columns (list[str]): Columns to include in index.
                table (str, optional): Table name. Defaults to parent table.
                unique (bool): Whether index is unique.
            """
            table = self._resolve_table(table)
            if not table or not index_name or not columns:
                raise ValueError("[red]table, index_name, and columns required[/red]")
            uniq = "UNIQUE" if unique else ""
            cols = ", ".join([f"`{col}`" for col in columns])
            query = f"CREATE {uniq} INDEX `{index_name}` ON `{table}` ({cols});"
            self.cursor.execute(query)
            self.conn.commit()
            console.print(f"[bold green]Index `{index_name}` created on `{table}` ✅[/bold green]")

        def drop_index(self, index_name, table=None):
            """
            Drop index from a table.

            Args:
                index_name (str): Name of the index to drop.
                table (str, optional): Table name. Defaults to parent table.
            """
            table = self._resolve_table(table)
            if not table or not index_name:
                raise ValueError("[red]table and index_name required[/red]")
            query = f"DROP INDEX `{index_name}` ON `{table}`;"
            self.cursor.execute(query)
            self.conn.commit()
            console.print(f"[bold red]Index `{index_name}` dropped from `{table}` 🗑️[/bold red]")

        def available_methods(self):
            """
            List all available DDL methods.
            """
            methods = [func for func in dir(self) if callable(getattr(self, func)) and not func.startswith("_")]
            console.print(f"[blue]Available DDL methods:[/blue] {methods}")
