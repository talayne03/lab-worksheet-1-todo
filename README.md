# Lab Worksheet I - Todo Application

Tashiera Layne

A Todo application built with Django and PostgreSQL. Tasks can be added, viewed, edited, marked complete or incomplete, and deleted after confirmation.

## Setup

Requires Python 3.10 or newer and PostgreSQL 14 or newer. Run the commands from this folder, the one that contains `manage.py`.

1. Create and activate a virtual environment.

   Windows:

   ```
   python -m venv venv
   venv\Scripts\activate
   ```

   macOS or Linux:

   ```
   python3 -m venv venv
   source venv/bin/activate
   ```

2. Install Django and the PostgreSQL adapter.

   ```
   pip install -r requirements.txt
   ```

3. Create the database and its user. Open `psql` as the `postgres` user, or the Query Tool in pgAdmin, and run these two statements one at a time.

   ```sql
   CREATE USER todo_user WITH PASSWORD 'todo_password' CREATEDB;
   CREATE DATABASE todo_db OWNER todo_user;
   ```

   `CREATEDB` is only needed so that the tests can create a temporary database. To use other values, change `DATABASES` in `todo_project/settings.py`.

4. Create the tables and start the server.

   ```
   python manage.py migrate
   python manage.py runserver
   ```

5. Open http://127.0.0.1:8000/tasks/

## Pages

| Page | URL | URL name |
| --- | --- | --- |
| Task list | `/tasks/` | `tasks:list` |
| Task detail | `/tasks/<pk>/` | `tasks:detail` |
| Create task | `/tasks/new/` | `tasks:create` |
| Update task | `/tasks/<pk>/edit/` | `tasks:update` |
| Delete task | `/tasks/<pk>/delete/` | `tasks:delete` |

Tasks are listed newest first. The order is set once, in `Todo.Meta.ordering`.

## Tests

```
python manage.py test
```

To look at the table directly, run `python manage.py dbshell` (this needs `psql` on the PATH), then `SELECT * FROM tasks_todo;`.
