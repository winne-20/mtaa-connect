# Service Platform API

A simple Django REST API connecting **customers** with **service providers**
(food delivery, gas delivery, laundry, cleaning...). There are three roles:
`customer`, `provider` and `admin`.

## How to run it on your computer

### 1. Install Python
You need **Python 3.12 or newer**. Check your version:

```bash
python3 --version      # Mac / Linux
python --version       # Windows
```

If it's missing or too old, download it from https://www.python.org/downloads/.
On Windows, tick **"Add Python to PATH"** in the installer.

### 2. Unzip and open a terminal in the folder
Unzip `service_platform.zip`, then open a terminal (Command Prompt or PowerShell
on Windows) inside the `service_platform` folder, the one that has `manage.py` in it:

```bash
cd path/to/service_platform
```

### 3. Create a virtual environment and install the packages
You only have to do this once.

**Mac / Linux**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Windows**
```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

When the environment is active, `(venv)` appears at the start of the terminal line.

> PowerShell error *"running scripts is disabled"*? Run
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, answer `Y`, and try again.

### 4. Set up the database
```bash
python manage.py migrate
```
This creates a local `db.sqlite3` file and adds the default categories
(Food Delivery, Gas Delivery, Laundry, etc.).

### 5. Create an admin account
```bash
python manage.py createsuperuser
```
Choose a username and password. The email address is optional, so you can press
Enter to skip it. Nothing appears on screen while you type the password; that's normal.

### 6. Start the server
```bash
python manage.py runserver
```
Leave this terminal open while you use the API. Press `Ctrl + C` to stop it.

Then open:
- API: http://127.0.0.1:8000/api/
- Admin panel: http://127.0.0.1:8000/admin/ (log in with the account from step 5)

### Next time
Open a terminal in the folder, activate the environment (step 3's `activate` line),
and run `python manage.py runserver`. You don't need to repeat the other steps.

### Try it out in the browser
1. Go to http://127.0.0.1:8000/api/auth/register/. Register a **provider**
   (`role` = `provider`), then register a **customer** the same way.
2. Use **Log in** (top right) to log in as the provider. Go to
   http://127.0.0.1:8000/api/services/ and use the form at the bottom of the page
   to create a service.
3. Log out, log in as the customer, and go to http://127.0.0.1:8000/api/orders/
   to place an order. `service` is the id of the service you created.
4. Log back in as the provider and open `/api/orders/<id>/accept/`, then
   `/arrive/`, then `/complete/`, clicking **POST** on each page. Then log in as the
   customer and POST to `/complete/` as well. The order is now `completed`.

### Run the tests
```bash
python manage.py test
```

### Common problems
| Problem | Fix |
|---------|-----|
| `python3: command not found` (Windows) | Use `python` instead of `python3` |
| `No module named django` | The virtual environment isn't active. Run the `activate` line from step 3 |
| `That port is already in use` | Another server is running. Stop it, or run `python manage.py runserver 8001` |
| `403` when creating a service | You must be logged in as a **provider**. An admin can't create services |

## Project layout

| App        | What it does                                            |
|------------|---------------------------------------------------------|
| `accounts` | Custom `User` with a `role`, register/login, permissions |
| `services` | `Category` and `Service` (what providers offer)         |
| `orders`   | `Order` and its status flow                             |

## Authentication

Register or log in to get a token, then send it with every request:

```
Authorization: Token <your token>
```

## Endpoints

### Auth
| Method | URL                    | Who     | Notes |
|--------|------------------------|---------|-------|
| POST   | `/api/auth/register/`  | anyone  | `username, password, role (customer/provider), email, phone, address` → returns token |
| POST   | `/api/auth/login/`     | anyone  | `username, password` → returns token |
| POST   | `/api/auth/logout/`    | logged in | deletes token |
| GET/PATCH | `/api/auth/me/`     | logged in | your profile |

### Categories & services
| Method | URL                      | Who |
|--------|--------------------------|-----|
| GET    | `/api/categories/`       | anyone |
| POST/PATCH/DELETE | `/api/categories/` | admin |
| GET    | `/api/services/`         | anyone (customers only see available ones) |
| POST   | `/api/services/`         | provider |
| GET    | `/api/services/<id>/`    | anyone |
| PATCH/DELETE | `/api/services/<id>/` | owner provider or admin |
| GET    | `/api/services/mine/`    | provider |

**Searching & filtering services** (combine as you like):

```
/api/services/?search=laundry
/api/services/?category=3
/api/services/?category_name=Gas Delivery
/api/services/?min_price=100&max_price=500
/api/services/?location=westlands
/api/services/?ordering=price          (or -price, -created_at)
```

### Orders
| Method | URL                          | Who |
|--------|------------------------------|-----|
| GET    | `/api/orders/`               | customer: own orders · provider: orders sent to them · admin: all (`?status=pending`) |
| POST   | `/api/orders/`               | customer: `service, quantity, address, notes` |
| GET    | `/api/orders/<id>/`          | people on the order, or admin |
| POST   | `/api/orders/<id>/accept/`   | provider |
| POST   | `/api/orders/<id>/reject/`   | provider |
| POST   | `/api/orders/<id>/arrive/`   | provider |
| POST   | `/api/orders/<id>/complete/` | customer **and** provider |
| POST   | `/api/orders/<id>/cancel/`   | customer |

### Users (admin only)
`/api/users/`: list, view, edit and delete users (`?role=provider`, `?search=jane`)

## Order status flow

```
pending ──accept──> accepted (provider on the way) ──arrive──> on_site ──complete (both)──> completed
   │
   ├──reject (provider)──> rejected
   └──cancel (customer)──> cancelled
```

An order only becomes `completed` after **both** the customer and the provider
call `/complete/`. The `customer_confirmed` and `provider_confirmed` fields show
who has confirmed so far.
