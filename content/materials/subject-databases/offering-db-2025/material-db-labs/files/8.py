# Создает учебную БД с нуля.
# Так-же продублированы все запросы к БД, которые содержатся в отчетах

import psycopg2

def drop():
    """ Очищает БД """
    with psycopg2.connect(dbname = "test", user = "postgres") as conn:
        with conn.cursor() as cur:
            query_delete = """
                drop table if exists optstorage CASCADE;
                drop table if exists plan_optstorage CASCADE;
                drop table if exists car_in_storage CASCADE;
                drop table if exists employee CASCADE;
                drop table if exists plan_employee CASCADE;
                drop table if exists delivery CASCADE;

                DROP FUNCTION IF EXISTS idstr_to_fullname(str_id integer) CASCADE;
                DROP FUNCTION IF EXISTS idstr_to_fullname__type(inp_id_empl integer) CASCADE;
                DROP FUNCTION IF EXISTS idstr_to_fullname__rowtype(inp_id_empl integer) CASCADE;
                DROP FUNCTION IF EXISTS idstr_to_fullname__ifthen(inp_id_empl integer) CASCADE;
                DROP FUNCTION IF EXISTS count_emploee() CASCADE;
                DROP FUNCTION IF EXISTS delivery_trigger_func() CASCADE;


                DROP INDEX IF EXISTS my_index;
                DROP INDEX IF EXISTS my_index;
                DROP INDEX IF EXISTS my_index;
                """
            cur.execute(query_delete)

def create_tables():
    with psycopg2.connect(dbname = "test", user = "postgres") as conn:
        with conn.cursor() as cur:
            query = """
                CREATE TABLE IF NOT EXISTS optstorage (
                    id_optstorage SERIAL PRIMARY KEY,
                    city TEXT,
                    region TEXT
                );
                INSERT INTO optstorage (city, region) VALUES ('Ульяновск', 'Ульяновская область');
                INSERT INTO optstorage (city, region) VALUES ('Москва', 'Московская область');
                INSERT INTO optstorage (city, region) VALUES ('Казахстан', 'Степи');


                CREATE TABLE IF NOT EXISTS plan_optstorage (
                    id_optstorage INT PRIMARY KEY REFERENCES optstorage(id_optstorage) ON UPDATE CASCADE ON DELETE NO ACTION,
                    date TIMESTAMPTZ DEFAULT NOW(),
                    plan_delivery INT,
                    fact_delivery INT
                );
                INSERT INTO plan_optstorage (id_optstorage, plan_delivery, fact_delivery) VALUES (1, 10, 2);
                INSERT INTO plan_optstorage (id_optstorage, plan_delivery, fact_delivery) VALUES (2, 20, 20);

                CREATE TABLE IF NOT EXISTS car_in_storage (
                    id SERIAL PRIMARY KEY,
                    id_optstorage INT REFERENCES optstorage(id_optstorage) ON UPDATE CASCADE ON DELETE NO ACTION,
                    id_car SERIAL,
                    name TEXT,
                    price int,
                    count int
                );
                INSERT INTO car_in_storage (id_optstorage, name, price, count) VALUES (1, 'Тесла', 20000, 10);
                INSERT INTO car_in_storage (id_optstorage, name, price, count) VALUES (2, 'Волга', 10000, 2);

                CREATE TABLE IF NOT EXISTS employee (
                    id_empl SERIAL PRIMARY KEY,
                    hired BOOL DEFAULT TRUE,
                    id_optstorage INT REFERENCES optstorage(id_optstorage) ON UPDATE CASCADE ON DELETE NO ACTION,
                    last_name TEXT,
                    first_name TEXT,
                    job_title TEXT,
                    age SMALLINT
                );
                INSERT INTO employee (id_optstorage, first_name, last_name, job_title, age) VALUES (1, 'Игорь', 'Ивановичь', 'Продажник', 25);
                INSERT INTO employee (id_optstorage, first_name, last_name, job_title, age) VALUES (1, 'Иван', 'Игоревич', 'Менеджер', 30);
                INSERT INTO employee (id_optstorage, first_name, last_name, job_title, age) VALUES (2, 'Никита', 'Григорьев', 'Продажник', 30);
                INSERT INTO employee (id_optstorage, first_name, last_name, job_title, age) VALUES (2, 'Стас', 'Викторович', 'Менеджер', 33);
                INSERT INTO employee (id_optstorage, first_name, last_name, job_title, age, hired) VALUES (NULL, 'Вовва', 'Бубликович', 'стажер', 12, FALSE);

                CREATE TABLE IF NOT EXISTS plan_employee (
                    id_plan SERIAL PRIMARY KEY,
                    id_empl INT REFERENCES employee(id_empl) ON UPDATE CASCADE ON DELETE NO ACTION,
                    id_optstorage INT REFERENCES optstorage(id_optstorage) ON UPDATE CASCADE ON DELETE NO ACTION,
                    plan_empl INT,
                    fact_plan INT,
                    date TIMESTAMPTZ DEFAULT NOW()
                );
                INSERT INTO plan_employee (id_empl, plan_empl, fact_plan, id_optstorage) VALUES (1, 5, 4, 1);
                INSERT INTO plan_employee (id_empl, plan_empl, fact_plan, id_optstorage) VALUES (3, 5, 8, 2);

                CREATE TABLE IF NOT EXISTS delivery (
                    id_delivery SERIAL PRIMARY KEY,
                    id_empl INT REFERENCES employee(id_empl) ON UPDATE CASCADE ON DELETE NO ACTION,
                    id_car INT REFERENCES car_in_storage(id) ON UPDATE CASCADE ON DELETE NO ACTION,
                    id_optstorage INT REFERENCES optstorage(id_optstorage) ON UPDATE CASCADE ON DELETE NO ACTION,
                    date TIMESTAMPTZ DEFAULT NOW(),
                    count_car INT
                );
                INSERT INTO delivery (id_empl, id_car, count_car, id_optstorage) VALUES (1, 1, 10, 1);
                INSERT INTO delivery (id_empl, id_car, count_car, id_optstorage) VALUES (1, 1, 25, 1);
                INSERT INTO delivery (id_empl, id_car, count_car, id_optstorage) VALUES (3, 1, 10, 2);
                """
            cur.execute(query)

            query = """
                    CREATE INDEX ON employee (last_name, first_name);
                    CREATE INDEX ON car_in_storage (name);
                    CREATE INDEX ON delivery (date);
                    """
            cur.execute(query)

def update():
    with psycopg2.connect(dbname = "test", user = "postgres") as conn:
        with conn.cursor() as cur:
            query = """
            UPDATE employee 
                SET age = 31
                WHERE first_name = 'Иван' and last_name = 'Игоревич';
            """
            cur.execute(query)

            query = """
            UPDATE employee 
                SET job_title = 'Старший Менеджер'
                WHERE first_name = 'Стас' and last_name = 'Викторович';
            """
            cur.execute(query)


def delete():
    with psycopg2.connect(dbname = "test", user = "postgres") as conn:
        with conn.cursor() as cur:
            query = """
                WITH employees_to_delete AS (
                SELECT id_empl 
                FROM employee 
                WHERE (first_name = 'Стас' AND last_name = 'Викторович') 
                   OR (first_name = 'Иван' AND last_name = 'Игоревич')
                )
                -- Сначала удаляем из plan_employee
                DELETE FROM plan_employee 
                WHERE id_empl IN (SELECT id_empl FROM employees_to_delete);

                -- Затем удаляем из employee
                DELETE FROM employee 
                WHERE (first_name = 'Стас' AND last_name = 'Викторович') 
                   OR (first_name = 'Иван' AND last_name = 'Игоревич');
            """
            cur.execute(query)


def create_view():
    with psycopg2.connect(dbname = "test", user = "postgres") as conn:
        with conn.cursor() as cur:
            query = """
            CREATE OR REPLACE TEMP VIEW employee_planemployee AS 
                SELECT 
                    empl.id_empl,
                    empl.first_name,
                    empl.last_name,
                    empl.job_title,
                    fact_plan.fact_plan
                FROM employee empl,
                    plan_employee fact_plan
                WHERE empl.id_empl = fact_plan.id_empl;
            """
            # SELECT * FROM employee_planemployee

            query = """
            CREATE OR REPLACE TEMP VIEW employee_planemployee AS 
                SELECT 
                    empl.id_empl,
                    empl.first_name,
                    empl.last_name,
                    empl.job_title,
                    fact_plan.fact_plan,
                    stor.city
                FROM employee empl,
                    plan_employee fact_plan,
                    optstorage stor
                WHERE empl.id_empl = fact_plan.id_empl 
                AND empl.id_optstorage = stor.id_optstorage;
            """


def selects():
    with psycopg2.connect(dbname = "test", user = "postgres") as conn:
        with conn.cursor() as cur:
            query = """
                SELECT * FROM employee
            """

            query = """
                SELECT empl.first_name, empl.last_name, stor.city
                FROM employee empl,
                optstorage stor
                WHERE (empl.id_optstorage = stor.id_optstorage) AND
                (empl.age >= 27);
            """

            # select_between
            query = """
                SELECT id_empl, first_name, last_name, age
                FROM employee
                WHERE age BETWEEN 29 AND 39;
            """

            # select_in
            query = """
                SELECT first_name, last_name, age
                FROM employee
                WHERE first_name IN ('Игорь', 'Иван')
            """

            # *  _
            query = """
            SELECT last_name
            FROM employee
            WHERE last_name LIKE '%ич';
            """

            # IS NULL
            query = """
            SELECT first_name
            FROM employee
            WHERE first_name IS NOT NULL;
            """

            # GROUP BY
            query = """
            SELECT deliv.id_optstorage, SUM(deliv.count_car)
            FROM delivery deliv
            GROUP BY deliv.id_optstorage;
            """

            # HAVING
            query = """
            SELECT deliv.id_optstorage, SUM(deliv.count_car)
            FROM delivery deliv
            GROUP BY deliv.id_optstorage
            HAVING SUM(deliv.count_car) > 11;
            """

            # ORDER BY
            query = """
            SELECT * FROM employee
            ORDER BY first_name, last_name
            """

            # сравнение с другим SELECT
            query = """
            SELECT id_empl, fact_plan
            FROM plan_employee
            WHERE fact_plan >= (SELECT fact_delivery
                FROM plan_optstorage
                    WHERE id_optstorage = 1);
            """

            # IN
            query = """
            SELECT first_name, last_name
            FROM employee
            WHERE id_optstorage IN (SELECT id_optstorage
                FROM plan_optstorage
                    WHERE fact_delivery < plan_delivery);
            """

            # EXIST
            query = """
            SELECT id_empl, first_name, last_name
            FROM employee empl
            WHERE EXISTS (SELECT id_empl
                FROM plan_employee plan_empl
                WHERE empl.id_empl = plan_empl.id_empl);
            """

            # ANY
            query = """
            SELECT pln_empl.id_empl, pln_empl.fact_plan
            FROM plan_employee pln_empl
            WHERE (pln_empl.fact_plan > ANY
                (SELECT pln_stor.fact_delivery
                FROM plan_optstorage pln_stor));
            """

            # Объединение по равенству
            query = """
            SELECT empl.first_name, empl.last_name, stor.city
            FROM employee empl,
            optstorage stor
            WHERE empl.id_optstorage = stor.id_optstorage;
            """

            # LEFT JOIN
            query = """
            SELECT *
            FROM optstorage stor
            LEFT JOIN employee empl
            ON stor.id_optstorage = empl.id_optstorage;
            """

            # RIGHT JOIN
            query = """
            SELECT *
            FROM optstorage stor
            RIGHT JOIN employee empl
            ON stor.id_optstorage = empl.id_optstorage;
            """

            # FULL JOIN
            query = """
            SELECT *
            FROM optstorage stor
            FULL JOIN employee empl
            ON stor.id_optstorage = empl.id_optstorage;
            """

def sql_func():
    with psycopg2.connect(dbname = "test", user = "postgres") as conn:
        with conn.cursor() as cur:
            # SELECT INTO; %TYPE
            query = """
            CREATE FUNCTION idstr_to_fullname__type(inp_id_empl integer)
            RETURNS text AS $$
            DECLARE
                return_first_name employee.first_name %TYPE;
                return_last_name employee.last_name %TYPE;
                BEGIN
                    -- Получение имени и фамилии клиента
                    SELECT INTO return_first_name, return_last_name first_name, last_name
                    FROM employee
                    WHERE id_empl = inp_id_empl;

                    RETURN return_first_name || ' ' || return_last_name;
            END;
            $$ LANGUAGE 'plpgsql';
            """
            cur.execute(query)

            # %ROWTYPE
            query = """
            CREATE FUNCTION idstr_to_fullname__rowtype(inp_id_empl integer)
            RETURNS text AS $$
            DECLARE
                empl_tab employee%ROWTYPE;
                BEGIN
                    -- Получение имени и фамилии клиента
                    SELECT INTO empl_tab *
                    FROM employee
                    WHERE id_empl = inp_id_empl;

                    RETURN empl_tab.first_name || ' ' || empl_tab.last_name;
            END;
            $$ LANGUAGE 'plpgsql';
            """
            cur.execute(query)

            # Условия
            query = """
            CREATE FUNCTION idstr_to_fullname__ifthen(inp_id_empl integer)
            RETURNS text AS $$
            DECLARE
                func_first_name TEXT;
                func_last_name TEXT;
                func_id_empl INT;
                func_hired BOOL;

                BEGIN
                SELECT INTO func_id_empl, func_hired, func_first_name, func_last_name   id_empl, hired, first_name, last_name
                FROM employee
                WHERE id_empl = inp_id_empl;

                    If func_id_empl = inp_id_empl AND func_hired = TRUE THEN
                        RETURN func_first_name || ' ' || func_last_name;

                    ELSE IF func_id_empl = inp_id_empl AND func_hired = FALSE THEN
                        RETURN 'Сейчас здесь не работает' || ' ' || func_first_name || ' ' || func_last_name;

                    ELSE
                        RETURN 'Такого id работника не существует';
                    END IF;
                    END IF;

            END;
            $$ LANGUAGE 'plpgsql';
            """
            cur.execute(query)

            # Цикл
            query = """
            CREATE FUNCTION count_emploee()
            RETURNS INT AS $$
            DECLARE
                flag BOOL;
                func_id_empl INT;
                count INT;
                select_id_empl INT;

                BEGIN
                flag := TRUE;
                count := 0;
                func_id_empl := 1;

                WHILE flag = TRUE LOOP
                    SELECT INTO select_id_empl  id_empl
                    FROM employee
                    WHERE id_empl = func_id_empl;

                    If select_id_empl IS NULL THEN
                        flag := FALSE;
                    ELSE
                        count := count + 1;
                        func_id_empl := func_id_empl + 1;
                    END IF;
                END LOOP;
                RETURN count;

            END;
            $$ LANGUAGE 'plpgsql';
            """
            cur.execute(query)

def trigger():
    with psycopg2.connect(dbname = "test", user = "postgres") as conn:
        with conn.cursor() as cur:

            query = """
            CREATE OR REPLACE FUNCTION delivery_trigger_func()
            RETURNS TRIGGER AS $$
            BEGIN

                UPDATE plan_employee SET
                fact_plan = fact_plan + NEW.count_car
                WHERE NEW.id_empl = id_empl;

                UPDATE plan_optstorage SET
                fact_delivery = fact_delivery + NEW.count_car
                WHERE NEW.id_optstorage = id_optstorage;

                IF (SELECT 1 FROM car_in_storage
                   WHERE NEW.id_car = id
                ) THEN
                    UPDATE car_in_storage SET
                    count = count + NEW.count_car
                    WHERE NEW.id_car = id;
                ELSE
                    INSERT INTO car_in_storage 
                    (id_optstorage, count) VALUES (NEW.id_optstorage, NEW.count_car);

                END IF;
                RETURN NEW;
            END;
            $$ LANGUAGE plpgsql;

            DO $$ 
            BEGIN
                -- Проверка существует ли триггер
                IF NOT EXISTS (
                    SELECT 1 FROM pg_trigger 
                    WHERE tgname = 'delivery_trigger' 
                    AND tgrelid = 'delivery'::regclass
                ) THEN
                    CREATE TRIGGER delivery_trigger
                        AFTER INSERT ON delivery
                        FOR EACH ROW EXECUTE PROCEDURE delivery_trigger_func();
                END IF;
            END $$;
            """
            cur.execute(query)


def INSERT_INTO(table, where:list, what:list):
    with psycopg2.connect(dbname = "test", user = "postgres") as conn:
        with conn.cursor() as cur:
            query = "INSERT INTO {} ({}) VALUES ({})".format(
                table,
                ', '.join(where),
                ', '.join(what))

            cur.execute(query)
            return 


if __name__ == "__main__":
    drop()
    create_tables()
    # update()
    # delete()
    # create_view()
    sql_func()
    trigger()


    action = int(input("Впишите номер операции\n1 - Вставить новую записть в таб.\n"))
    if action == 1:
        table = input("Введите название таблицы:")
        columns = input("перечислите через пробьелы название колонок:").split(' ')
        values = input("Введите содержание этих колонок:").split(' ')
        INSERT_INTO(table, columns, values)
